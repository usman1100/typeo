# Read

A read has three parts: a filter, options, and a call that goes to the network.

```blood
let items = Item.find(f.stock.lt(5)).sort(f.name.asc()).limit(20).all()?
```

`find` always needs a filter. To select all documents, write `typeo.every()`.

| Call | Result |
|---|---|
| `.all()` | All selected documents |
| `.first()` | The first one, or `.None` |
| `.count()` | The number of selected documents |
| `.sum(f.stock)`, `.group([..])` and more | [Totals](totals.md) |
| `.each { item => .. }` | Calls your code for each document. See [Many documents](#many-documents) |
| `.all_checked()` | The good documents, and a report of the bad ones. See [Change a model](change-a-model.md) |

## Compare

| Code | Selects documents where |
|---|---|
| `f.stock.eq(5)` | the value is 5 |
| `f.stock.ne(5)` | the value is not 5, **or the field is missing** |
| `f.stock.lt(5)`, `lte`, `gt`, `gte` | the value is smaller, smaller or equal, larger, larger or equal |
| `f.sku.one_of(["B-10", "N-10"])` | the value is in the list. An empty list selects nothing |
| `f.note.is_missing()` | the field is not in the document |
| `f.sku.starts_with("B-")` | the text starts with `B-`. An index on the field makes this fast |
| `f.name.contains("olt")` | the text contains `olt`. This is slow in a large collection: see [Search for words](#search-for-words) |

`lt`, `lte`, `gt` and `gte` work on numbers, text, dates and IDs. On an enum they stop the build: MongoDB
stores its name, so it would compare letters.

An optional field takes a plain value: `f.note.eq("old")`. To find a document with no value, use
`f.note.is_missing()`.

```blood error="str"
let wrong = f.note.eq(.None)
```

## Combine

```blood
let old = f.note.eq("old").or(f.grade.eq(.Used))
let sell_first = old.and(f.stock.gt(0))
let rest = sell_first.not()
```

Each call puts brackets around the filter before it: `a.or(b).and(c)` is "(a or b) and c".

`.not()` selects all other documents. This includes the documents that do not have the field.

## Nested fields

Join two typed fields with `.at()`:

```blood
let in_lahore = Customer.find(c.address.at(a.city).eq("Lahore")).all()?
```

`c.address.eq(value)` compares the full nested document. It must have the same fields, in the same order. Usually
you want `.at()`.

## Arrays

| Code | Selects documents where |
|---|---|
| `f.tags.has("new")` | one element is `"new"` |
| `c.lines.any(filter)` | one element matches **all** of the filter |

These two filters are different:

```blood
// One line that is a nut and has more than 5 pieces.
let one_line = c.lines.any(l.sku.eq("N-10").and(l.pieces.gt(5)))

// A line that is a nut, and a line that has more than 5 pieces. They can be two lines.
let two_lines = c.lines.any(l.sku.eq("N-10")).and(c.lines.any(l.pieces.gt(5)))
```

## Search for words

`typeo.text_search` finds documents that contain one or more of the words. It needs a [text index](indexes.md#search-for-words):

```blood
let found = Item.find(typeo.text_search("steel bolt")).sort_by_score().limit(20).all()?
```

`.sort_by_score()` puts the best documents first. A search text can have `-word` for documents without this word, and
`"two words"` for exactly this text.

To combine the search with other conditions, start with a typed field, so that the build knows the model:

```blood
let bolts = Item.find(f.stock.gt(0).and(typeo.text_search("bolt"))).all()?
```

## Sort and pages

The first `.sort()` is the most important. The next one applies to documents that are equal in the first.

```blood
let page: u64 = 2
let size: u64 = 20
let items = Item.find(typeo.every()).sort(f.name.asc()).sort(f.id.asc()).skip(page * size).limit(size).all()?
```

Add the ID as the last sort. Without it, items with the same name can change their order between two pages, and
a user can see one twice or not at all.

`.skip()` becomes slow for large numbers, because MongoDB reads and drops the documents. For a long list, continue
after the last item of the page:

```blood
let last = Item.find(typeo.every()).sort(f.id.asc()).limit(20).all()?
if !last.is_empty() {
    let next = Item.find(f.id.gt(last[last.len() - 1].id)).sort(f.id.asc()).limit(20).all()?
}
```

## The limit of `.all()`

Without `.limit(n)`, `.all()` fails with `TooMany` if more than 1,000 documents match. It never cuts the result
without telling you. If you need more, write the number: `.limit(50_000)`.

## Many documents

`.all()` keeps all documents in memory. `.each` keeps only 1,000 of them, so it can read a collection of any size:

```blood
let pieces: i64 = 0
Item.find(f.grade.eq(.New)).each { item => pieces += item.stock }?
```

If your code fails, `.each` stops and fails with your error:

```blood
Item.find(typeo.every()).each { item => std.sys.Stdio.write_out("${item.sku};${item.stock}\n")? }?
```

- Without a `.sort()`, the order is the order of the IDs.
- With a `.sort()`, make an index on the same fields and then the ID: `typeo.index([f.name.asc(), f.id.asc()])`. Without it, MongoDB
  sorts the collection again for each 1,000 documents.
- You can change the documents in your code. No document comes two times, unless your code changes a field of the sort.
- A sort by an array, or by score, gives `Invalid`.
- Your code can be slow: nothing stays open between two commands.
- It does not see one state of the collection. If a different user inserts a document during the read, you possibly do not get it.
- `.skip()` and `.limit()` work. At a `BadDocument`, it stops.

## Some fields

If you need only some fields, define a part of the model. MongoDB then sends only these fields.

```blood
@derive(typeo.Part)
struct ItemStock {
    @typeo.Model(id)
    id: typeo.Id<Item>,
    name: str,
    stock: i64 = 0,
}

fn low_items() -> Vec<ItemStock> from {} needs { typeo.Store } fails { typeo.Error } {
    let f = Item.fields()
    ItemStock.find(f.stock.lt(5).and(f.grade.eq(.New))).sort(f.sku.asc()).limit(20).all()?
}
```

The type of the ID, `typeo.Id<Item>`, names the model. The filter and the sort use the fields of `Item`, also fields that the part
does not have. All calls work: `.all()`, `.first()`, `.count()`, `.all_checked()` and `.each`.

The build compares each field with the model. It must have the same name and the same type, and a default if the model has one:

```blood error="no field"
@derive(typeo.Part)
struct WrongPart {
    @typeo.Model(id)
    id: typeo.Id<Item>,
    nam: str,
}
```

If the ID of the model is not a `typeo.Id`, use `typeo.Key` with the type of the ID. `.raw` has the value. For some fields of a nested
struct, use a smaller struct:

```blood
@derive(typeo.Model)
@typeo.Model(collection: "countries")
pub struct Country {
    @typeo.Model(id)
    pub code: str,
    pub name: str,
    pub capital: Address,
}

@derive(typeo.Nested)
struct OnlyCity { city: str }

@derive(typeo.Part)
struct Capital {
    @typeo.Model(id)
    code: typeo.Key<Country, str>,
    capital: OnlyCity,
}
```

MongoDB then sends `_id` and `capital.city`. The build also compares the smaller struct with the one in the model.

## A filter sees the stored document

A filter runs in MongoDB, which does not know the defaults of your struct. If an old document has no `stock`,
a read gives `stock: 0`, but `f.stock.lt(5)` does not select it.

```blood
let low = f.stock.lt(5).or(f.stock.is_missing())
```

It is better to store the default one time. See [Change a model](change-a-model.md#add-a-field-with-a-default).

## Input from users

typeo always writes an operator: `f.sku.eq(text)` becomes `{ sku: { $eq: text } }`. Text from a user stays text and
cannot become an operator. This is not true for [raw BSON](raw.md).
