# Models

A model is a struct that typeo stores as a document in one collection.

## The models of this guide

All guides use these types.

```blood models
/// The condition of an item.
@derive(bson.Model, Copy, Eq, Show)
pub enum Grade { New, Used }

@derive(typeo.Model, Eq, Show)
@typeo.Model(collection: "items")
pub struct Item {
    @typeo.Model(id)
    pub id: typeo.Id<Item>,
    @typeo.Model(unique, min_len: 1, max_len: 20)
    pub sku: str,
    pub name: str,
    pub grade: Grade = Grade.New,
    @typeo.Model(min: 0)
    pub stock: i64 = 0,
    pub note: Option<str>,
    pub tags: Vec<str> = [],
}

@derive(typeo.Nested, Eq, Show)
pub struct Address {
    pub city: str,
    pub visits: i64 = 0,
}

/// One line of an order.
@derive(typeo.Nested, Eq, Show)
pub struct Line {
    pub sku: str,
    pub pieces: i64,
}

@derive(typeo.Model, Eq, Show)
@typeo.Model(collection: "customers")
pub struct Customer {
    @typeo.Model(id)
    pub id: i64,
    pub name: str,
    @typeo.Model(unique)
    pub email: Option<str>,
    pub address: Option<Address>,
    pub lines: Vec<Line> = [],
}
```

## Attributes

| Attribute | Goes on | Effect |
|---|---|---|
| `collection: "items"` | the struct | The name of the collection. Necessary |
| `id` | one field | MongoDB stores the field as `_id`. Necessary |
| `unique` | a field | An index that refuses a second document with the same value |
| `index` | a field | An index that makes a search faster |
| `expires_after: 3600` | a date | An index that deletes the document this number of seconds after the date. See [Indexes](indexes.md#delete-old-documents) |
| `created` | one date | typeo stores the time of the insert. See [Times](#times) |
| `updated` | one date | typeo stores the time of the insert and of each update |
| `min: 0`, `max: 100` | a number | The smallest and the largest value |
| `min_len: 1`, `max_len: 20` | text or a list | The fewest and the most characters or values |

`unique`, `index` and `expires_after` do nothing until you call [`typeo.sync_indexes`](indexes.md). An attribute that cannot
work, such as `min` on text, stops the build.

## The ID

`typeo.Id<Item>` is an `ObjectId` that remembers its model. An `Id<Customer>` in a filter for `Item` stops the
build. Leave it out of an insert, and typeo makes one.

```blood
let from_url: typeo.Id<Item> = typeo.Id.parse("65f0c1a2b3c4d5e6f7a8b9c0")?
let to_url = from_url.to_hex()
```

`parse` fails with a `bson.Error` if the text is not 24 hex digits.

The ID can have a different type, such as `i64` or `str`. Then you must give the value in each insert, as
`Customer` does. An ID cannot be optional, and an update cannot change it.

To store the ID of a different model in a field, see [References](references.md).

### In JSON

Add `std.Json` to a model to use it in an HTTP API: `@derive(typeo.Model, std.Json)`. A `typeo.Id` is then a string of 24 hex digits, and
a `typeo.Key` is its value. A text that is not an ID fails, and so does a missing ID. `bson.DateTime` has no JSON form: for a model with a
date, make a struct for the answer. [examples/orders](../examples/orders) does this.

## Fields that can be left out

| Field | In an insert | If a stored document does not have it |
|---|---|---|
| `name: str` | Necessary | The read fails with `BadDocument` |
| `stock: i64 = 0` | Optional. The default is stored | The read gives the default |
| `note: Option<str>` | Optional. Nothing is stored | The read gives `.None` |

typeo never stores null for `.None`: the field is not in the document. A read accepts a null that a different
program stored in an optional field.

If a default is a literal, such as `0`, an insert takes a plain value: `stock: 5`. If it is not, such as
`Grade.New` or `[]`, an insert takes an option: `grade: .Some(.Used)`.

```blood
Item.insert(.{ sku: "B-10", name: "Bolt", stock: 5, grade: .Some(.Used), note: .Some("From 2019") }).run()?
```

## Rules

typeo checks `min`, `max`, `min_len` and `max_len` before an insert and before `.Set(v)` in an update. A value
that breaks a rule gives `Invalid { field: "stock", rule: "min 0" }`, and typeo sends nothing.

- A length counts characters (Unicode code points), not bytes.
- An optional field with no value breaks no rule.
- Rules do not apply to `.inc()`, `.push()` and `.add_to_set()`: typeo does not know the stored value.
  See [Write](write.md#change-a-number-safely).
- Rules do not apply to a read. A document that a different program stored can break them.

### Refined types

For a different rule, use a refined type with a name. Unlike an attribute, it also applies to a read.

```blood
pub type Percent = i64 where self >= 0 && self <= 100

@derive(typeo.Model)
@typeo.Model(collection: "discounts")
pub struct Discount {
    @typeo.Model(id)
    pub id: str,
    pub percent: Percent,
}
```

An insert and an update take the base type, here `percent: 20`, so a bad value gives `Invalid` and does not
stop the program. A stored document that breaks the rule gives `BadDocument`.

An optional refined field, such as `Option<Percent>`, stops the build.

## Times

```blood
@derive(typeo.Model)
@typeo.Model(collection: "visits")
pub struct Visit {
    @typeo.Model(id)
    pub id: typeo.Id<Visit>,
    pub page: str,
    @typeo.Model(created)
    pub made_at: std.time.Timestamp,
    @typeo.Model(updated)
    pub changed_at: std.time.Timestamp,
}
```

`Visit.insert(.{ page: "home" })` stores the time in both fields. Each update with a step stores it in `changed_at`, also
`update_many`, `upsert_one` and `find_and_update`.

- The type is `std.time.Timestamp` or `bson.DateTime`, or an option of it. MongoDB keeps milliseconds.
- The time comes from the clock of your program, not of the server.
- In an insert, you can give a time, for example to import old data: `made_at: .Some(time)`.
- `.set()` cannot change these fields.
- `UpdateCounts.modified` counts each selected document, because `changed_at` changes.
- A change through the driver does not store the time.

To add these fields to a collection that has documents, use an option first. See
[Change a model](change-a-model.md#add-a-necessary-field).

## Nested structs

A struct in a field or in an array needs `@derive(typeo.Nested)`, as `Address` and `Line` have. Defaults and
optional fields work as they do in a model.

A nested struct cannot have rules or indexes. To check its values, use a refined type. To index one of its
fields, use [`typeo.index`](indexes.md#more-than-one-field). typeo stops the build if you write
`@typeo.Model(min: 0)` in a nested struct that a model contains.

An enum needs `@derive(bson.Model)`. MongoDB stores the name of the variant, such as `"Used"`. An enum with
values in its variants does not work.

## What MongoDB stores

A field keeps its name. There is no attribute to rename it.

| Blood | MongoDB |
|---|---|
| `i8`, `i16`, `i32`, `u8`, `u16` | int |
| `i64`, `u32`, `u64` | long. A `u64` above the largest `i64` is a decimal |
| `f32`, `f64` | double |
| `str`, `bool` | string, bool |
| `typeo.Id<M>`, `bson.ObjectId` | objectId |
| `std.time.Timestamp`, `bson.DateTime` | date, with milliseconds only |
| `bson.Decimal128` | decimal |
| `std.Uuid`, `bson.Binary` | binData |
| `Vec<T>` | array. For bytes, use `bson.Binary`, not `Vec<u8>` |
| an enum with `@derive(bson.Model)` | string |
| a struct with `@derive(typeo.Nested)` | object |

A read converts a number if the value stays the same. For example, the shell stores `5` as a double, and an
`i64` field reads it as 5. A stored `5.5` in an `i64` field gives `BadDocument`.
