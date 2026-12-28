# Totals

MongoDB can calculate sums, averages and counts, so your program does not read all documents.

## One number

```blood
let pieces = Item.find(f.grade.eq(.New)).sum(f.stock)?
```

| Call | Result | Without a value |
|---|---|---|
| `.count()` | The number of documents | 0 |
| `.sum(f.stock)` | The sum, with the type of the field | 0 |
| `.average(f.stock)` | `Option<f64>` | `.None` |
| `.smallest(f.stock)`, `.largest(f.stock)` | An option of the type of the field | `.None` |
| `.distinct(f.grade)` | The different values, smallest one first | An empty list |

A `.sort()`, `.skip()` or `.limit()` before the call selects the documents.

## A total for each group

Make a struct for the result, and tell for each field how to calculate it:

```blood
@derive(typeo.Nested, Eq, Show)
struct GradeStock {
    grade: Grade,
    pieces: i64,
    mean: Option<f64>,
    items: u64,
}

fn stock_by_grade() -> Vec<GradeStock> from {} needs { typeo.Store } fails { typeo.Error } {
    let (f, t) = (Item.fields(), GradeStock.fields())
    Item.find(f.stock.gt(0))
        .group([
            t.grade.key(f.grade),
            t.pieces.sum(f.stock),
            t.mean.average(f.stock),
            t.items.count(),
        ])
        .having(t.items.gte(2))
        .sort(t.pieces.desc())
        .limit(10)
        .all()?
}
```

`t` has the fields of the result, and `f` has the fields of the model. The build checks both sides: the sum of a text field, or a key with a
different type, stops it.

| Column | Value | The field in the result |
|---|---|---|
| `t.grade.key(f.grade)` | One group for each value | The same type |
| `t.day.key_date(f.sold_at, .Day)` | One group for each `.Hour`, `.Day`, `.Month` or `.Year` | A date: the start of the period |
| `t.pieces.sum(f.stock)` | The sum. 0 without a value | A number |
| `t.mean.average(f.stock)` | The average | `Option<f64>` |
| `t.least.smallest(f.stock)`, `t.most.largest(f.stock)` | The smallest or largest value | An option of the same type |
| `t.items.count()` | The number of documents | A number |

- With two keys, there is one group for each pair. Without a key, all documents are one group.
- `.having()` selects groups, and `.sort()` and `.limit()` after `.group()` are for the groups. Before `.group()`, they are for the documents.
- `.all()` gives `TooMany` for more than 1,000 groups without a limit. `.first()` gives the first group, or `.None`.
- No documents make no groups.
- `key_date` uses UTC. For a different time zone, add its name: `t.day.key_date(f.sold_at, .Day, "Asia/Karachi")`.

## Before typeo sends it

typeo gives `Invalid` and sends nothing if:

- a field of the result has no column, no default, and is not optional
- a field has two columns
- an average, a smallest or a largest value goes to a field that is not optional, because a group can have no value

## Missing fields and large sums

- MongoDB does not know the defaults of your struct. A missing number does not count in a sum or in an average.
- Documents without the key field are one group. Make the field in the result optional, or leave them out: `f.note.is_missing().not()`. If
  not, you get `BadDocument`.
- If a sum is larger than its type, you get `BadDocument`, not a wrong number.
- An `f64` is not exact. Do not use it for money: store the smallest unit, such as cents, in an `i64`.

For all other stages, see [raw BSON](raw.md#aggregations).
