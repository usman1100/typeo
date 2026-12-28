# Change a model

MongoDB does not know your struct. When you change the struct, the stored documents stay as they are. This page
shows what a read does with them, and how to repair them.

## What a read does

| The stored document has | Result |
|---|---|
| a field that the struct does not have | The read ignores it. It stays in the database, also after an update |
| no value for a field with a default | The default |
| no value, or null, for an optional field | `.None` |
| no value for a necessary field | `BadDocument` |
| null, or a wrong type, in a necessary field or in a field with a default | `BadDocument` |

## Add a field

### Add an optional field

Add `pub note: Option<str>`. Old documents read as `.None`. You do not need a repair.

### Add a field with a default

Add `pub stock: i64 = 0`. Old documents read as 0, but [a filter does not select them](read.md#a-filter-sees-the-stored-document).
Store the default one time, after you deploy the new program:

```blood
Item.update_many(f.stock.is_missing()).set(.{ stock: .Set(0) }).run()?
```

You can run this again with no effect.

### Add a necessary field

A read of an old document fails until it has the field. Do it in this order:

1. Add the field as optional, and deploy.
2. Give each old document a value. `f.name.is_missing()` finds the documents.
3. Remove the `Option`, and deploy.

## Remove a field

Remove it from the struct. The stored values stay, and reads ignore them. To delete them, use the driver:

```blood
let remove = bson.doc().with(r"$unset", bson.doc().with("colour", ""))
client.collection("shop", "items").update_many(bson.doc(), remove)?
```

## Rename a field

For typeo, this is a new field. Stop the programs that write the old name, then use the driver:

```blood
let rename = bson.doc().with(r"$rename", bson.doc().with("title", "name"))
client.collection("shop", "items").update_many(bson.doc(), rename)?
```

## Find bad documents

`.all()` stops at the first bad document. `.all_checked()` continues, and reports each one:

```blood
let checked = Item.find(typeo.every()).limit(10_000).all_checked()?
for b in checked.bad { std.sys.Stdio.write_out("${b.id}: ${b.path}: ${b.problem}\n")? }
```

For a collection of any size, `Item.find(typeo.every()).each { _item => }` keeps little in memory, but it stops at the first bad document.

- `id` is the `_id` as text.
- `path` is the field, such as `address.city`, or `lines.0.pieces` for the first element of an array.
- `problem` is a sentence for a log.

It reports the first problem of each document, so call it again after a repair. It is a good check before you deploy a
changed struct: compile the new struct, and run it on a copy of the data.

## Repair a wrong type

A typed filter cannot find a wrong type, because `f.stock` holds only an `i64`. Use a [raw filter](raw.md):

```blood
let text_stock = typeo.raw_filter<Item>(bson.doc().with("stock", bson.doc().with(r"$type", "string")))
Item.update_many(text_stock).set(.{ stock: .Set(0) }).run()?
```

`.is_missing()` does not find a null. This filter finds both:

```blood
let no_note = typeo.raw_filter<Item>(bson.doc().with("note", bson.Value.Null))
```
