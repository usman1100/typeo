# Indexes

`unique` and `index` on a field define an index. `typeo.sync_indexes` makes it.

```blood
let report = typeo.sync_indexes([
    Item.spec(),
    Customer.spec(),
    typeo.index([f.grade.asc(), f.stock.desc()]),
])?
```

Call it in a deployment step, not at each start of the program. Give it all models: typeo cannot find them itself.

## More than one field

`typeo.index([..])` and `typeo.unique_index([..])` take typed fields, in order. A nested field works too.

```blood
let by_city = typeo.index([c.address.at(a.city).asc(), c.name.asc()])
let one_name_per_city = typeo.unique_index([c.address.at(a.city).asc(), c.name.asc()])
```

Fields of two models in one index stop the build.

## Only some documents

A partial index has only the documents that a filter selects. It is smaller, and a unique one compares only these documents:

```blood
let in_stock = typeo.partial_index([f.name.asc()], f.stock.gt(0))
let one_new_per_name = typeo.partial_unique_index([f.name.asc()], f.grade.eq(.New))
```

MongoDB uses `in_stock` only for a read that has the same condition, such as `f.stock.gt(0).and(f.name.eq("Bolt"))`.

In this filter, MongoDB accepts `eq`, `gt`, `gte`, `lt`, `lte`, `one_of`, `.and()` and `.or()`. If it refuses the filter, `sync_indexes`
gives `Store`.

## Search for words

`typeo.text_search` needs a text index. The weights tell which field is more important:

```blood
let search = typeo.text_index([f.name.weight(10), f.note.weight(1)])
```

- A collection can have one text index. Put all fields of the search in it.
- MongoDB knows the forms of a word, such as `bolt` and `bolts`, in English. For another language, write
  `typeo.text_index([..], "french")`. With `"none"`, it finds only the same word.
- The report compares the fields, the weights and the language.

## Delete old documents

`expires_after` on a date field makes an index that deletes documents. MongoDB deletes a document when its date is older than this
number of seconds:

```blood
@derive(typeo.Model)
@typeo.Model(collection: "logins")
pub struct Login {
    @typeo.Model(id)
    pub id: typeo.Id<Login>,
    pub name: str,
    @typeo.Model(created, expires_after: 86_400)
    pub made_at: std.time.Timestamp,
}
```

With `expires_after: 0`, the field has the time at which the document must go. For a nested field, use
`typeo.expiring_index(field, seconds)`.

> **MongoDB starts to delete when `sync_indexes` makes the index.** It then also deletes the old documents that are already there.

- MongoDB looks for old documents each minute, so a document can stay a little longer.
- A document that does not have the field stays.
- If you change the number of seconds, the report has the index in `different`. Replace it: see below.

## The report

`sync_indexes` makes the missing indexes. It never changes or deletes an index.

| Field | Contains | What to do |
|---|---|---|
| `created` | Indexes that it made | Nothing |
| `different` | Indexes on the correct fields, with other options | Replace them. **The rule of your model does not apply**: for example, the index is not unique |
| `unknown` | Indexes that no definition names | Delete them if nothing uses them |

```blood
let report = typeo.sync_indexes([Item.spec()])?
for i in report.different { std.sys.Stdio.write_out("Replace ${i.collection}.${i.name}\n")? }
for i in report.unknown { std.sys.Stdio.write_out("Not in a model: ${i.collection}.${i.name}\n")? }
```

To delete an index, use the driver:

```blood
client.collection("shop", "items").drop_index("stock_1")?
```

The name comes from the fields and their directions, such as `sku_1` or `grade_1_stock_-1`. typeo compares the fields and
the options, not the name.

## Unique and optional

Many documents can have no value in a `unique` optional field, such as `email` in `Customer`. typeo makes this index
sparse, so MongoDB leaves out the documents that do not have the field.

`typeo.unique_index` is not sparse. There, a missing field counts as a value, and two documents without it are equal.

## If documents already break the index

`sync_indexes` fails with `Duplicate { index }`, and MongoDB does not make that index. Indexes that it made before the
error stay. Repair the documents and call it again: it continues with the missing indexes.
