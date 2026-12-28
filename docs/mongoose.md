# Coming from Mongoose

Most of typeo has the same ideas as Mongoose, with different names. This page compares it with Mongoose 8. The largest difference:
a wrong query does not build.

## The names

| Mongoose | typeo |
|---|---|
| `new Schema()` and `model()` | A struct with `@derive(typeo.Model)`. See [Models](models.md) |
| `required: true` | A field with no default and no `Option` |
| `min`, `minLength` | `min`, `min_len` |
| `timestamps: true` | A field with `created` and a field with `updated` |
| `await` a query | `.all()?`, `.first()?` or `.run()?` |
| `.select("name")` | A [part](read.md#some-fields) |
| `.populate("item")` | `typeo.load(ids)` |
| `.cursor()` | `.each { item => .. }` |
| `findOneAndUpdate` with `new: true` | `find_and_update(..).run()` |
| `updateOne` with `upsert: true` | `upsert_one(filter, new)` |
| `syncIndexes()` | `typeo.sync_indexes`, which never deletes an index |
| `connection.transaction(fn)` | `typeo.mongo.transaction` |

## A misspelled field

Mongoose sends the query. No document matches, and there is no error:

```js
await Item.find({ stok: { $lt: 5 } })
// []
```

typeo stops the build:

```blood
Item.find(f.stok.lt(5))
```

```text error
no `stok` field on shop.Item.Fields:
did you mean `stock`?
```

## Change a number safely

```js
await Item.updateOne(
  { _id: id, stock: { $gte: 2 } },
  { $inc: { stock: -2 } }
)
```

```blood
let enough = f.id.eq(id).and(f.stock.gte(2))
let sale = Item.update_one(enough)
    .inc(f.stock, -2)
    .run()?
```

## Follow references

```js
const sales = await Sale.find()
  .limit(50)
  .populate("item")
```

```blood
let sales = Sale.find(typeo.every())
    .limit(50)
    .all()?
let items = typeo.load([ s.item for s in sales ])?
```

`populate` puts the item in the sale. typeo keeps them apart: `items.get(sale.item)` gives the item, or `.None` if it was
deleted. For a second level, call `typeo.load` again.

## Different behavior

- **There is no `save()`.** A document that you read is a plain struct. To change it in MongoDB, write an [update](write.md#update).
- **A limit is always there.** `.all()` fails with `TooMany` if more than 1,000 documents match and you gave no limit.
- **Indexes are not automatic.** Mongoose makes them when the program starts. In typeo, you call `typeo.sync_indexes`.
- **Nothing is converted.** Mongoose changes the text `"5"` to the number 5. In typeo, text in a number field stops the build.
- **Network calls are visible.** Only a function with `needs { typeo.Store }` can use the database.

## Not in typeo

| Mongoose has | Use this |
|---|---|
| Hooks, such as `pre("save")`, and plugins | A function of your own that does the write |
| Discriminators | One struct with optional fields, or one collection for each type |
| Virtuals and methods | A function that takes the struct |
| `bulkWrite` | `bulk_write` of the driver |
| `alias` for a field | The same name in the struct |

Mongoose also has many years of use in production. typeo does not, and it is for [test data only](limits.md).
