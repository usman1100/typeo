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

### Many documents

`insert_many` sends the documents in one command, or in a few if there are very many.

```blood
let made = Item.insert_many([
    .{ sku: "B-10", name: "Bolt", stock: 5 },
    .{ sku: "N-10", name: "Nut" },
]).run()?
```

typeo checks all documents first. If one breaks a rule, it sends nothing, and the field in `Invalid` starts with the position of
the document: `1.stock` is the stock of the second one.

MongoDB stores the documents in order, and stops at the first that it refuses. The documents before it stay:

```blood
fn add_all(new: Vec<Item.New>) -> str needs { typeo.Store } fails { typeo.Error } {
    match (try Item.insert_many(new).run()) {
        .Ok(made) => "Stored ${made.len()}",
        .Err(.InsertStopped { stored, cause: .Duplicate { index } }) => "Stored $stored. The next one is a duplicate in $index",
        .Err(e) => fail e.clone(),
    }
}
```

If all documents or none must be stored, use a [transaction](transactions.md).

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

## Insert or update

`upsert_one` changes the document that matches. If there is none, it inserts the new document that you give:

```blood
let delivery = Item.upsert_one(f.sku.eq("B-10"), .{ sku: "B-10", name: "Bolt" }).inc(f.stock, 5).run()?
let is_new = delivery.inserted == 1
```

The new document is an `Item.New`, as for `insert`, so it always fits the struct. The steps also apply to it: here, a new
item has a stock of 5. Without a step, a document that matches stays the same.

- Give the same values in the filter and in the new document. If they are different, the next call does not find the document,
  and inserts one more.
- Add a [unique index](indexes.md) on the field of the filter. Without it, two calls at the same time can both insert. With
  it, one of them can fail with `Duplicate`: call it again, and it changes the document.

typeo sends nothing and gives `Invalid` if the inserted document could be different from what you wrote:

| In the update | The new document must have |
|---|---|
| `.inc(f.stock, 5)` | `stock: 0`, and 5 must keep the rules of `stock` |
| `.push(f.tags, "new")` or `.add_to_set(f.tags, "new")` | an empty `tags` |
| a step on a nested field | the nested struct |
| `f.note.eq("old")` in the filter | a `note`, or a `.set` of it, because MongoDB copies this value from the filter |
| `.pull(f.tags, "new")` | This step is not possible |

`.run()` gives the numbers. To get the document, use `.run_and_get()`. This is "find it, or make it" as one step:

```blood
let bolt = Item.upsert_one(f.sku.eq("B-10"), .{ sku: "B-10", name: "Bolt" }).run_and_get()?
```

## Update and get the document

`find_and_update` changes one document and returns it. MongoDB does both as one step, so no other user can change the
document between them. `.sort()` selects which one, if more than one matches.

```blood
// Each worker gets a different item: the one with the most pieces first.
let next = Item.find_and_update(f.grade.eq(.New)).sort(f.stock.desc()).set(.{ grade: .Set(.Used) }).run()?
if next is .Some(item) { std.sys.Stdio.write_out("Work on ${item.name}\n")? }
```

`.run()` returns the document after the change. `.run_before()` returns it as it was before. The result is `.None` if no
document matches.

The steps are the same as for `update_one`. If the changed document does not fit the struct, you get `BadDocument`, but the
change is stored.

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

`find_and_delete` deletes one document and returns it, as one step. Two workers never get the same document:

```blood
let job = Item.find_and_delete(f.stock.eq(0)).sort(f.id.asc()).run()?
```

The result is `.None` if no document matches. If the document does not fit the struct, you get `BadDocument`, but it is deleted.

## Writes and lost connections

typeo never repeats a write. The driver can send a write to one document a second time after a network error, with a
number that lets MongoDB apply it only once. If the result is still not known, you get `OutcomeUnknown`. See
[Errors](errors.md#outcomeunknown).
