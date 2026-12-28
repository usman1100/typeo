# Write

A write does nothing until `.run()`.

## Insert

```blood
let bolt = Item.insert(.{ sku: "B-10", name: "Bolt", stock: 5 }).run()?
```

The result is the full `Item`, with its new ID and its defaults. A necessary field that you leave out stops the
build:

```blood error="sku"
let wrong = Item.insert(.{ name: "Bolt" })
```

## Update

`update_one` changes one of the selected documents. `update_many` changes all of them.

```blood
Item.update_one(f.sku.eq("B-10")).set(.{ name: .Set("Bolt M6"), note: .Clear }).run()?
Item.update_many(f.stock.eq(0)).add_to_set(f.tags, "empty").run()?
```

| Step | Works on | Effect |
|---|---|---|
| `.set(.{ name: .Set(v) })` | each field, but not the ID | Stores a new value |
| `.set(.{ note: .Clear })` | an optional field | Removes the field |
| `.inc(f.stock, -2)` | a number | Adds. If the field is missing, it starts at 0 |
| `.push(f.tags, "new")` | an array | Adds an element at the end |
| `.add_to_set(f.tags, "new")` | an array | Adds an element if it is not there |
| `.pull(f.tags, "new")` | an array | Removes all equal elements |

Fields that you do not name stay the same. This includes stored fields that your struct does not have. typeo has no
function that replaces a full document, because it would delete those.

One update can change each field one time. `.set(.{ stock: .Set(1) }).inc(f.stock, 1)` gives `Invalid`, and typeo sends
nothing. The same is true for a field and a nested field in it.

The result has two numbers:

```blood
let result = Item.update_one(f.sku.eq("B-10")).set(.{ name: .Set("Bolt") }).run()?
let found = result.matched == 1
let changed = result.modified == 1
```

`matched` is the number of selected documents. `modified` is smaller if a document already had the new value. An
update that selects nothing is not an error, so examine `matched`.

## Change a number safely

Do not read a number, calculate, and store the result. Between the read and the write, a different user can change it.

```blood
// Wrong: two buyers can both read 1 and both buy the last piece.
if Item.find(f.sku.eq("B-10")).first()? is .Some(item) && item.stock >= 2 {
    Item.update_one(f.id.eq(item.id)).set(.{ stock: .Set(item.stock - 2) }).run()?
}
```

Put the condition in the filter and the change in `.inc()`. MongoDB does both as one step.

```blood
let sale = Item.update_one(f.sku.eq("B-10").and(f.stock.gte(2))).inc(f.stock, -2).run()?
let sold = sale.matched == 1
```

This is also the only protection for the rule `min: 0`, because typeo does not know the stored number.

The same pattern works for a status. Only one of two workers gets `matched == 1`:

```blood
let mine = Item.update_one(f.sku.eq("B-10").and(f.grade.eq(.New))).set(.{ grade: .Set(.Used) }).run()?.matched == 1
```

## Nested fields

`.inc()`, `.push()`, `.add_to_set()` and `.pull()` take a nested field. `.set()` changes a full nested struct.

```blood
let known = c.id.eq(1).and(c.address.is_missing().not())
Customer.update_one(known).inc(c.address.at(a.visits), 1).run()?
Customer.update_one(c.id.eq(1)).set(.{ address: .Set(Address { city: "Lahore" }) }).run()?
```

Keep `is_missing().not()` for an optional nested struct. Without it, `.inc()` makes an address that has only `visits`. It has
no `city`, so the next read fails with `BadDocument`.

## Delete

```blood
let deleted = Item.delete_many(f.stock.eq(0)).run()?
```

The result is the number of deleted documents. `delete_one` and `delete_many` always need a filter, so an empty call
stops the build. To delete all documents, write `typeo.every()`.

## Writes and lost connections

typeo never repeats a write. The driver can send a write to one document a second time after a network error, with a
number that lets MongoDB apply it only once. If the result is still not known, you get `OutcomeUnknown`. See
[Errors](errors.md#outcomeunknown).
