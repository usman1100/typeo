# Raw BSON

If typeo cannot express a query, write it as BSON. Each such place has the word `raw`, so you can find it in a review.

> typeo does not check raw BSON. Never build it from a document or a field name that a user sent: `{"$ne": null}` in the
> place of a password selects all users. A **value** from a user is safe if you put it after an operator:
> `bson.doc().with("sku", bson.doc().with(r"$eq", text))`. See [Security](security.md).

## Filters

A raw filter works with typed filters, sorts, updates and deletes:

```blood
let has_two_tags = typeo.raw_filter<Item>(bson.doc().with("tags", bson.doc().with(r"$size", 2i32)))
let items = Item.find(has_two_tags.and(f.stock.gt(0))).sort(f.name.asc()).all()?
```

## Aggregations

For sums, averages and counts, use the typed [totals](totals.md) first.

`typeo.raw_aggregate<M, R>` runs a pipeline on the collection of `M`, and reads each result as an `R`. `R` can be a struct with
`@derive(typeo.Nested)`, or `bson.Document`.

```blood
@derive(typeo.Nested)
struct GradeTotal {
    grade: Grade,
    pieces: i64,
}

/// The number of pieces in the stock for each grade.
fn pieces_by_grade() -> Vec<GradeTotal> from {} needs { typeo.Store } fails { typeo.Error } {
    let group = bson.doc().with("_id", r"$grade").with("pieces", bson.doc().with(r"$sum", r"$stock"))
    let shape = bson.doc().with("grade", r"$_id").with("pieces", 1i32)
    typeo.raw_aggregate<Item, GradeTotal>([
        bson.doc().with(r"$group", group),
        bson.doc().with(r"$project", shape),
    ]).all()?
}
```

- `.all()` has no maximum here. Add a `$limit` stage if the result can be large.
- In Blood, write `r"$sum"`, not `"$sum"`. Without the `r`, `$sum` is the value of a variable.
- Field names in a pipeline are text. If you rename a field in the struct, the build does not find them.

## Use the driver directly

typeo does not hide the driver. Use `client` or `db` for all other work, on the same collection:

```blood
let items = client.collection("shop", "items")
let size = items.estimated_document_count()?
```

See the [documentation of mongo.blood](https://mongo.bloodpkgs.org).
