# Reference

<!-- Written by scripts/reference.py from the comments in the code. Do not change it here. -->

Each public item of `typeo` and `typeo.mongo`. The guides in [this folder](README.md) show how to use them.

- **Models:** [`ModelAttrs`](#modelattrs), [`Model`](#model), [`Nested`](#nested)
- **IDs:** [`Id`](#id), [`Key`](#key), [`Key.of`](#key-of), [`Id.from_raw`](#id-from-raw), [`Id.parse`](#id-parse), [`Id.to_hex`](#id-to-hex)
- **Fields:** [`Field`](#field), [`Ordered`](#ordered), [`Field.path`](#field-path), [`Field.eq`](#field-eq), [`Field.ne`](#field-ne), [`Field.lt`](#field-lt), [`Field.lte`](#field-lte), [`Field.gt`](#field-gt), [`Field.gte`](#field-gte), [`Field.one_of`](#field-one-of), [`Field.is_missing`](#field-is-missing), [`Field.at`](#field-at), [`Field.has`](#field-has), [`Field.any`](#field-any), [`Field.starts_with`](#field-starts-with), [`Field.contains`](#field-contains), [`Order`](#order), [`Field.asc`](#field-asc), [`Field.desc`](#field-desc)
- **Filters:** [`Filter`](#filter), [`Filter.document`](#filter-document), [`Filter.and`](#filter-and), [`Filter.or`](#filter-or), [`Filter.not`](#filter-not), [`every`](#every-fn), [`text_search`](#text-search-fn), [`raw_filter`](#raw-filter-fn)
- **Reads:** [`MAX_WITHOUT_LIMIT`](#max-without-limit), [`Find`](#find), [`find`](#find-fn), [`Find.sort`](#find-sort), [`Find.sort_by_score`](#find-sort-by-score), [`Find.skip`](#find-skip), [`Find.limit`](#find-limit), [`Find.all`](#find-all), [`Checked`](#checked), [`BadDocument`](#baddocument), [`Find.all_checked`](#find-all-checked), [`Find.each`](#find-each), [`Find.first`](#find-first), [`Find.count`](#find-count), [`Part`](#part), [`find_part`](#find-part-fn)
- **Totals:** [`Column`](#column), [`Period`](#period), [`Field.key`](#field-key), [`Field.key_date`](#field-key-date), [`Field.sum`](#field-sum), [`Field.average`](#field-average), [`Field.smallest`](#field-smallest), [`Field.largest`](#field-largest), [`Field.count`](#field-count), [`Group`](#group), [`Find.group`](#find-group), [`Group.having`](#group-having), [`Group.sort`](#group-sort), [`Group.limit`](#group-limit), [`Group.all`](#group-all), [`Group.first`](#group-first), [`Find.sum`](#find-sum), [`Find.average`](#find-average), [`Find.smallest`](#find-smallest), [`Find.largest`](#find-largest), [`Find.distinct`](#find-distinct), [`Shape`](#shape)
- **References:** [`Loaded`](#loaded), [`Loaded.get`](#loaded-get), [`Loaded.len`](#loaded-len), [`Loaded.missing`](#loaded-missing), [`load`](#load-fn), [`load_keys`](#load-keys-fn), [`Find.load`](#find-load), [`Find.load_keys`](#find-load-keys)
- **Writes:** [`Insert`](#insert), [`insert`](#insert-fn), [`Insert.run`](#insert-run), [`InsertMany`](#insertmany), [`insert_many`](#insert-many-fn), [`InsertMany.run`](#insertmany-run), [`Change`](#change), [`OptionalChange`](#optionalchange), [`FieldChange`](#fieldchange), [`Patch`](#patch), [`Number`](#number), [`Update`](#update), [`update`](#update-fn), [`Update.set`](#update-set), [`Update.inc`](#update-inc), [`Update.push`](#update-push), [`Update.add_to_set`](#update-add-to-set), [`Update.pull`](#update-pull), [`Update.run`](#update-run), [`Update.run_and_get`](#update-run-and-get), [`FindAndUpdate`](#findandupdate), [`find_and_update`](#find-and-update-fn), [`FindAndUpdate.sort`](#findandupdate-sort), [`FindAndUpdate.set`](#findandupdate-set), [`FindAndUpdate.inc`](#findandupdate-inc), [`FindAndUpdate.push`](#findandupdate-push), [`FindAndUpdate.add_to_set`](#findandupdate-add-to-set), [`FindAndUpdate.pull`](#findandupdate-pull), [`FindAndUpdate.run`](#findandupdate-run), [`FindAndUpdate.run_before`](#findandupdate-run-before), [`Delete`](#delete), [`delete`](#delete-fn), [`Delete.run`](#delete-run), [`FindAndDelete`](#findanddelete), [`find_and_delete`](#find-and-delete-fn), [`FindAndDelete.sort`](#findanddelete-sort), [`FindAndDelete.run`](#findanddelete-run), [`upsert`](#upsert-fn)
- **Rules:** [`Rule`](#rule), [`Limit`](#limit)
- **Indexes:** [`Spec`](#spec), [`IndexDefinition`](#indexdefinition), [`index`](#index-fn), [`unique_index`](#unique-index-fn), [`partial_index`](#partial-index-fn), [`partial_unique_index`](#partial-unique-index-fn), [`Text`](#text), [`Weight`](#weight), [`Field.weight`](#field-weight), [`text_index`](#text-index-fn), [`Date`](#date), [`expiring_index`](#expiring-index-fn), [`IndexName`](#indexname), [`SyncReport`](#syncreport), [`sync_indexes`](#sync-indexes-fn)
- **Raw BSON:** [`RawAggregate`](#rawaggregate), [`raw_aggregate`](#raw-aggregate-fn), [`RawAggregate.all`](#rawaggregate-all)
- **Errors:** [`Error`](#error)
- **The live layer:** [`Live`](#live), [`transaction`](#transaction-fn)
- **The recorder:** [`Command`](#command), [`Reply`](#reply), [`RecorderControl`](#recordercontrol), [`Recorder`](#recorder)
- **The store:** [`StoreError`](#storeerror), [`FindCommand`](#findcommand), [`CountCommand`](#countcommand), [`InsertCommand`](#insertcommand), [`InsertManyCommand`](#insertmanycommand), [`InsertManyResult`](#insertmanyresult), [`UpdateCommand`](#updatecommand), [`FindAndUpdateCommand`](#findandupdatecommand), [`FindAndDeleteCommand`](#findanddeletecommand), [`UpdateCounts`](#updatecounts), [`DeleteCommand`](#deletecommand), [`AggregateCommand`](#aggregatecommand), [`IndexCommand`](#indexcommand), [`Store`](#store)

## Models

<a id="modelattrs"></a>

### `ModelAttrs`

```blood reference
pub struct ModelAttrs {
    /// On the struct: the name of the collection.
    pub collection: str = "",
    /// On one field: store it as `_id`.
    pub id: bool = false,
    /// On a field: an index that refuses a second document with the same value.
    pub unique: bool = false,
    /// On a field: an index that makes a search faster.
    pub index: bool = false,
    /// On a date: an index that deletes the document this number of seconds after the date.
    pub expires_after: i64 = 0,
    /// On one date: typeo stores the time of the insert.
    pub created: bool = false,
    /// On one date: typeo stores the time of the insert, and of each update.
    pub updated: bool = false,
    /// On a number: the smallest value that a write accepts.
    pub min: i64 = 0,
    /// On a number: the largest value that a write accepts.
    pub max: i64 = 0,
    /// On text or a list: the fewest characters or values that a write accepts.
    pub min_len: i64 = 0,
    /// On text or a list: the most characters or values that a write accepts.
    pub max_len: i64 = 0,
}
```

What `@typeo.Model(..)` may set.

<a id="model"></a>

### `Model`

```blood reference
pub trait Model {
    fn collection() -> str from {};
    /// The rules of all fields.
    fn rules() -> Vec<Rule> from {};
    /// The name of the field that has the time of the insert. Empty if there is none.
    fn created_field() -> str from {};
    /// The name of the field that has the time of the last change. Empty if there is none.
    fn updated_field() -> str from {};
    /// Checks the refined types of the fields that the document `v` has.
    fn check_refined(v: bson.Value) fails { bson.Error };
}
```

A struct that is stored as a document in a collection.

```blood
@derive(typeo.Model)
@typeo.Model(collection: "items")
struct Item {
    @typeo.Model(id)
    id: typeo.Id<Item>,
    name: str,
    @typeo.Model(min: 0)
    stock: i64 = 0,
    note: Option<str>,
}
```

The derive makes the BSON mapping and these items:

- `Item.fields()`: a typed field for each field of the struct, for filters and sorts.
- `Item.New`: the values for `Item.insert(new)` and `Item.insert_many([new])`. A field with a default can be left out, and so
  can an `Id` and a `created` or `updated` field, which typeo then makes. If the default is not a literal, the type is an `Option`.
- `Item.Patch`: the changes for `.set(patch)`, without the ID and the `created` and `updated` fields.
- `Item.spec()`: the indexes of the model, for `typeo.sync_indexes`.
- `Item.find`, `Item.update_one`, `Item.update_many`, `Item.upsert_one`, `Item.find_and_update`,
  `Item.find_and_delete`, `Item.delete_one` and `Item.delete_many`: each needs a filter. Use `typeo.every()` to select all documents.

A read ignores unknown fields. A missing field gets its default, or `.None` if it is optional.
A refined field has its base type in `Item.New` and `Item.Patch`, so a bad value gives
[`Error.Invalid`](#error) and does not stop the program.

<a id="nested"></a>

### `Nested`

```blood reference
pub trait Nested {
    /// The fields of the struct.
    fn shape() -> Vec<Shape> from {};
}
```

A struct that is stored in a field of a model, or in an array of a model.

```blood
@derive(typeo.Nested)
struct Address { city: str, zip: Option<str> }

let (f, a) = (Customer.fields(), Address.fields())
Customer.find(f.address.at(a.city).eq("Lahore"))
```

The derive makes `Address.fields()` and the BSON mapping, with the same rules as [`Model`](#model) for
defaults and optional fields. It has no attributes: to check a value, use a refined type.

## IDs

<a id="id"></a>

### `Id`

```blood reference
pub struct Id<M> {
    pub raw: bson.ObjectId,
}
```

The `_id` of a document of model `M`. An `Id<Order>` in a filter for `Item` stops the build.

<a id="key"></a>

### `Key`

```blood reference
pub struct Key<M, V> {
    pub raw: V,
}
```

The `_id` of a document of model `M`, if it is not an `ObjectId`: `typeo.Key<Country, str>`. MongoDB
stores only the value.

Use it in a [`Part`](#part) of a model that has an ID such as `str`. The model can use it too.

<a id="key-of"></a>

### `Key.of`

```blood reference
pub fn Key.of<M, V>(move raw: V) -> Key<M, V>
```

Makes a typed key. Nothing checks that a document has this ID.

<a id="id-from-raw"></a>

### `Id.from_raw`

```blood reference
pub fn Id.from_raw<M>(raw: bson.ObjectId) -> Id<M>
```

Makes a typed ID from an `ObjectId`. Nothing checks that a document has this ID.

<a id="id-parse"></a>

### `Id.parse`

```blood reference
pub fn Id.parse<M>(text: str) -> Id<M> fails
```

Reads 24 hex digits, such as an ID from a URL.

<a id="id-to-hex"></a>

### `Id.to_hex`

```blood reference
pub fn Id.to_hex<M>(id: Id<M>) -> str
```

The ID as 24 hex digits, such as for a URL.

## Fields

<a id="field"></a>

### `Field`

```blood reference
pub struct Field<M, V> {
    // private fields
}
```

The field of model `M` that holds a `V`. An optional field has its inner type as `V`.

`@derive(typeo.Model)` makes one for each field of the struct: `let f = Item.fields()`.

<a id="ordered"></a>

### `Ordered`

```blood reference
pub trait Ordered {}
```

Values that `lt`, `lte`, `gt` and `gte` can compare. MongoDB compares them as Blood does.

An enum is not here: its name is stored, so MongoDB would compare the letters.

<a id="field-path"></a>

### `Field.path`

```blood reference
pub fn Field.path<M, V>(f: Field<M, V>) -> str
```

The field's name in MongoDB, such as `_id`.

<a id="field-eq"></a>

### `Field.eq`

```blood reference
pub fn Field.eq<M, V: bson.Encode>(f: Field<M, V>, value: V) -> Filter<M> from {}
```

The value is equal.

<a id="field-ne"></a>

### `Field.ne`

```blood reference
pub fn Field.ne<M, V: bson.Encode>(f: Field<M, V>, value: V) -> Filter<M> from {}
```

The value is different. This also selects documents that do not have the field.

<a id="field-lt"></a>

### `Field.lt`

```blood reference
pub fn Field.lt<M, V: bson.Encode + Ordered>(f: Field<M, V>, value: V) -> Filter<M> from {}
```

The value is smaller.

<a id="field-lte"></a>

### `Field.lte`

```blood reference
pub fn Field.lte<M, V: bson.Encode + Ordered>(f: Field<M, V>, value: V) -> Filter<M> from {}
```

The value is smaller or equal.

<a id="field-gt"></a>

### `Field.gt`

```blood reference
pub fn Field.gt<M, V: bson.Encode + Ordered>(f: Field<M, V>, value: V) -> Filter<M> from {}
```

The value is larger.

<a id="field-gte"></a>

### `Field.gte`

```blood reference
pub fn Field.gte<M, V: bson.Encode + Ordered>(f: Field<M, V>, value: V) -> Filter<M> from {}
```

The value is larger or equal.

<a id="field-one-of"></a>

### `Field.one_of`

```blood reference
pub fn Field.one_of<M, V: bson.Encode>(f: Field<M, V>, values: Vec<V>) -> Filter<M> from {}
```

The value is one of `values`. An empty list selects nothing.

<a id="field-is-missing"></a>

### `Field.is_missing`

```blood reference
pub fn Field.is_missing<M, V>(f: Field<M, V>) -> Filter<M> from {}
```

The document does not have the field. Use it to find old documents.

<a id="field-at"></a>

### `Field.at`

```blood reference
pub fn Field.at<M, N, V>(f: Field<M, N>, inner: Field<N, V>) -> Field<M, V> from {}
```

A field of a nested document: `f.address.at(a.city)`, where `a` is `Address.fields()`.

If a document does not have the nested document, an update such as `.inc()` on this field makes
one with only this field. Put `f.address.is_missing().not()` in the filter of that update.

<a id="field-has"></a>

### `Field.has`

```blood reference
pub fn Field.has<M, E: bson.Encode>(f: Field<M, Vec<E>>, value: E) -> Filter<M> from {}
```

The array has an element that is equal to `value`.

<a id="field-any"></a>

### `Field.any`

```blood reference
pub fn Field.any<M, E>(f: Field<M, Vec<E>>, filter: Filter<E>) -> Filter<M> from {}
```

One element of the array matches all of `filter`. Two separate conditions could match two
different elements.

<a id="field-starts-with"></a>

### `Field.starts_with`

```blood reference
pub fn Field.starts_with<M>(f: Field<M, str>, text: str) -> Filter<M> from {}
```

The text starts with `text`. An index on the field makes this fast.

<a id="field-contains"></a>

### `Field.contains`

```blood reference
pub fn Field.contains<M>(f: Field<M, str>, text: str) -> Filter<M> from {}
```

The text contains `text`, with the same capital letters. MongoDB reads the text of each document, so
this is slow in a large collection: see [`text_search`](#text-search-fn).

<a id="order"></a>

### `Order`

```blood reference
pub struct Order<M> {
    // private fields
}
```

One part of a sort or of an index.

<a id="field-asc"></a>

### `Field.asc`

```blood reference
pub fn Field.asc<M, V>(f: Field<M, V>) -> Order<M> from {}
```

Smallest value first.

<a id="field-desc"></a>

### `Field.desc`

```blood reference
pub fn Field.desc<M, V>(f: Field<M, V>) -> Order<M> from {}
```

Largest value first.

## Filters

<a id="filter"></a>

### `Filter`

```blood reference
pub struct Filter<M> {
    // private fields
}
```

Selects documents of model `M`. Make one with an operator of [`Field`](#field).

<a id="filter-document"></a>

### `Filter.document`

```blood reference
pub fn Filter.document<M>(f: Filter<M>) -> bson.Document from {}
```

The filter as MongoDB gets it.

<a id="filter-and"></a>

### `Filter.and`

```blood reference
pub fn Filter.and<M>(a: Filter<M>, b: Filter<M>) -> Filter<M> from {}
```

Both conditions apply. This always writes `$and`, because a BSON document that has the same key
two times can lose one condition.

<a id="filter-or"></a>

### `Filter.or`

```blood reference
pub fn Filter.or<M>(a: Filter<M>, b: Filter<M>) -> Filter<M> from {}
```

One or both conditions apply.

<a id="filter-not"></a>

### `Filter.not`

```blood reference
pub fn Filter.not<M>(f: Filter<M>) -> Filter<M> from {}
```

The condition does not apply. This also selects documents that do not have the field.

<a id="every-fn"></a>

### `every`

```blood reference
pub fn every<M>() -> Filter<M>
```

Selects all documents of a model.

<a id="text-search-fn"></a>

### `text_search`

```blood reference
pub fn text_search<M>(text: str) -> Filter<M> from {}
```

Selects documents that contain one or more of the words in `text`. The collection needs a
[`text_index`](#text-index-fn). If not, the read fails with [`Error.Store`](#error).

```blood
Item.find(typeo.text_search("steel bolt")).sort_by_score().limit(20).all()?
```

A user can write `-word` for documents without the word, and `"two words"` for exactly this text.

<a id="raw-filter-fn"></a>

### `raw_filter`

```blood reference
pub fn raw_filter<M>(query: bson.Document) -> Filter<M> from {}
```

A filter that typeo cannot express. typeo does not check its fields or types, so never build it
from a document that a user sent.

## Reads

<a id="max-without-limit"></a>

### `MAX_WITHOUT_LIMIT`

```blood reference
pub const MAX_WITHOUT_LIMIT: u64 = 1000
```

The most documents that [`Find.all`](#find-all) returns without a limit.

<a id="find"></a>

### `Find`

```blood reference
pub struct Find<M, R> {
    // private fields
}
```

A read of model `M` that gives an `R` for each document: `M` itself, or a [`Part`](#part) of it. Only
`all`, `all_checked`, `each`, `first` and `count` go to the network.

<a id="find-fn"></a>

### `find`

```blood reference
pub fn find<M>(filter: Filter<M>) -> Find<M, M> from {}
```

Starts a read. `Item.find(filter)` calls this.

<a id="find-sort"></a>

### `Find.sort`

```blood reference
pub fn Find.sort<M, R>(move q: Find<M, R>, order: Order<M>) -> Find<M, R>
```

Adds a sort. The next call applies to documents that are equal in this one. A second sort on the
same field replaces the first.

<a id="find-sort-by-score"></a>

### `Find.sort_by_score`

```blood reference
pub fn Find.sort_by_score<M, R>(move q: Find<M, R>) -> Find<M, R> from {}
```

Adds a sort by how well a document matches a [`text_search`](#text-search-fn), best one first. Without a
`text_search` in the filter, the read fails with [`Error.Store`](#error).

<a id="find-skip"></a>

### `Find.skip`

```blood reference
pub fn Find.skip<M, R>(move q: Find<M, R>, n: u64) -> Find<M, R>
```

Leaves out the first `n` documents. Use it with a sort.

<a id="find-limit"></a>

### `Find.limit`

```blood reference
pub fn Find.limit<M, R>(move q: Find<M, R>, n: u64) -> Find<M, R>
```

Returns `n` documents or less. 0 returns no documents and sends nothing.

<a id="find-all"></a>

### `Find.all`

```blood reference
pub fn Find.all<M: Model, R: bson.Decode>(q: Find<M, R>) -> Vec<R> from {} needs
```

The documents that match. One document that does not fit the struct stops it with
[`Error.BadDocument`](#error): see [`Find.all_checked`](#find-all-checked). Without a limit, it fails with [`Error.TooMany`](#error) if more than
[`MAX_WITHOUT_LIMIT`](#max-without-limit) documents match.

<a id="checked"></a>

### `Checked`

```blood reference
pub struct Checked<M> {
    pub good: Vec<M>,
    pub bad: Vec<BadDocument>,
}
```

The result of [`Find.all_checked`](#find-all-checked).

<a id="baddocument"></a>

### `BadDocument`

```blood reference
pub struct BadDocument {
    /// The `_id` as text.
    pub id: str,
    /// The field that is wrong, such as `address.city`.
    pub path: str,
    pub problem: str,
}
```

A stored document that does not fit its struct.

<a id="find-all-checked"></a>

### `Find.all_checked`

```blood reference
pub fn Find.all_checked<M: Model, R: bson.Decode>(q: Find<M, R>) -> Checked<R> from {} needs
```

As [`Find.all`](#find-all), but it reports the bad documents and does not stop. A report has the first
problem of each document. Use it to repair old documents.

<a id="find-each"></a>

### `Find.each`

```blood reference
pub fn Find.each<M: Model, R: bson.Decode>(q: Find<M, R>, visit: R -> () from
```

Calls `visit` for each document that matches. It has no maximum, and keeps only 1000 documents in
memory. If `visit` fails, `each` stops with that error.

```blood
Item.find(typeo.every()).each { item => total += item.stock }?
```

Without a sort, the order is the order of the IDs. With a sort, an index on the same fields and then
the ID makes it fast: `typeo.index([f.name.asc(), f.id.asc()])`. It fails with [`Error.Invalid`](#error) if the
sort uses an array or [`Find.sort_by_score`](#find-sort-by-score).

It sends one command for each 1000 documents and keeps nothing open between them, so `visit` can
be slow, and can change the documents. It gets no document two times, unless a field of the sort
changes during the read. It does not see one state of the collection: it can miss a document that
another user inserts during the read.

<a id="find-first"></a>

### `Find.first`

```blood reference
pub fn Find.first<M: Model, R: bson.Decode>(q: Find<M, R>) -> Option<R> from {} needs
```

The first document that matches.

<a id="find-count"></a>

### `Find.count`

```blood reference
pub fn Find.count<M: Model, R>(q: Find<M, R>) -> u64 needs
```

The number of documents that `all` would return, without a maximum of its own.

<a id="part"></a>

### `Part`

```blood reference
pub trait Part {
    /// The paths of the fields in MongoDB, such as `address.city`.
    fn paths() -> Vec<str> from {};
}
```

Some fields of a model. MongoDB sends only these fields.

```blood
@derive(typeo.Part)
struct ItemName {
    @typeo.Model(id)
    id: typeo.Id<Item>,
    name: str,
}

let names = ItemName.find(f.stock.lt(5)).sort(f.name.asc()).all()?
```

The type of the ID names the model. If the ID of the model is not a [`Id`](#id), use [`Key`](#key):
`typeo.Key<Country, str>`. The filter and the sort use the fields of the model, also
fields that the part does not have.

Each field must have the name and the type of a field in the model. If the field has a default in
the model, it needs one here too. If not, the build stops.

For some fields of a nested struct, use a smaller struct with `@derive(typeo.Nested)`.

<a id="find-part-fn"></a>

### `find_part`

```blood reference
pub fn find_part<M: Model, R: Part>(filter: Filter<M>) -> Find<M, R> from {}
```

Starts a read of only the fields of `R`. `ItemName.find(filter)` calls this.

## Totals

<a id="column"></a>

### `Column`

```blood reference
pub struct Column<M, R> {
    // private fields
}
```

One field of a result `R`, and how MongoDB calculates it from documents of model `M`.

<a id="period"></a>

### `Period`

```blood reference
pub enum Period { Hour, Day, Month, Year }
```

A part of a date, for [`Field.key_date`](#field-key-date).

<a id="field-key"></a>

### `Field.key`

```blood reference
pub fn Field.key<R, M, V>(target: Field<R, V>, source: Field<M, V>) -> Column<M, R> from {}
```

Makes one group for each different value of `source`: `t.grade.key(f.grade)`. With two keys, there is one
group for each pair.

A document without the field goes to a group without a value. If this is possible, make the field in the
result optional. If not, the read fails with [`Error.BadDocument`](#error).

<a id="field-key-date"></a>

### `Field.key_date`

```blood reference
pub fn Field.key_date<R, M, V: Date, W: Date>(target: Field<R, V>, source: Field<M, W>, period: Period, zone: str = "UTC") -> Column<M, R> from {}
```

Makes one group for each hour, day, month or year of a date: `t.day.key_date(f.sold_at, .Day)`. The value is
the start of the period in the time zone `zone`, such as `"Asia/Karachi"`.

<a id="field-sum"></a>

### `Field.sum`

```blood reference
pub fn Field.sum<R, M, V: Number, W: Number>(target: Field<R, V>, source: Field<M, W>) -> Column<M, R> from {}
```

The sum of a number: `t.pieces.sum(f.stock)`. It is 0 if no document has the field.

<a id="field-average"></a>

### `Field.average`

```blood reference
pub fn Field.average<R, M, W: Number>(target: Field<R, f64>, source: Field<M, W>) -> Column<M, R> from {}
```

The average of a number. The field in the result must be optional, because a group can have no number.

<a id="field-smallest"></a>

### `Field.smallest`

```blood reference
pub fn Field.smallest<R, M, V: Ordered>(target: Field<R, V>, source: Field<M, V>) -> Column<M, R> from {}
```

The smallest value. The field in the result must be optional, because a group can have no value.

<a id="field-largest"></a>

### `Field.largest`

```blood reference
pub fn Field.largest<R, M, V: Ordered>(target: Field<R, V>, source: Field<M, V>) -> Column<M, R> from {}
```

The largest value. The field in the result must be optional, because a group can have no value.

<a id="field-count"></a>

### `Field.count`

```blood reference
pub fn Field.count<R, M, V: Number>(target: Field<R, V>) -> Column<M, R> from {}
```

The number of documents in the group: `t.items.count()`.

<a id="group"></a>

### `Group`

```blood reference
pub struct Group<M, R> {
    // private fields
}
```

A read that gives one `R` for each group of documents.

<a id="find-group"></a>

### `Find.group`

```blood reference
pub fn Find.group<M, R>(q: Find<M, M>, columns: [Column<M, R>]) -> Group<M, R> from {}
```

Puts the documents of a read in groups. `R` is a struct with `@derive(typeo.Nested)`.

```blood
@derive(typeo.Nested)
struct GradeTotal { grade: Grade, pieces: i64, items: u64 }

let (f, t) = (Item.fields(), GradeTotal.fields())
let totals = Item.find(f.stock.gt(0))
    .group([t.grade.key(f.grade), t.pieces.sum(f.stock), t.items.count()])
    .sort(t.pieces.desc())
    .all()?
```

Without a key, all documents are one group. A sort, a skip or a limit before `group` selects the
documents, and one after it selects the groups.

<a id="group-having"></a>

### `Group.having`

```blood reference
pub fn Group.having<M, R>(move g: Group<M, R>, filter: Filter<R>) -> Group<M, R>
```

Keeps only the groups that match: `.having(t.pieces.gt(100))`. A second call adds a condition.

<a id="group-sort"></a>

### `Group.sort`

```blood reference
pub fn Group.sort<M, R>(move g: Group<M, R>, order: Order<R>) -> Group<M, R>
```

Adds a sort by a field of the result. The next call applies to groups that are equal in this one.

<a id="group-limit"></a>

### `Group.limit`

```blood reference
pub fn Group.limit<M, R>(move g: Group<M, R>, n: u64) -> Group<M, R>
```

Returns `n` groups or less. 0 returns no groups and sends nothing.

<a id="group-all"></a>

### `Group.all`

```blood reference
pub fn Group.all<M: Model, R: Nested + bson.Decode>(g: Group<M, R>) -> Vec<R> from {} needs
```

The groups. Without a limit, it fails with [`Error.TooMany`](#error) if there are more than
[`MAX_WITHOUT_LIMIT`](#max-without-limit). No documents make no groups, also without a key.

It fails with [`Error.Invalid`](#error) if a necessary field of `R` has no column.

<a id="group-first"></a>

### `Group.first`

```blood reference
pub fn Group.first<M: Model, R: Nested + bson.Decode>(g: Group<M, R>) -> Option<R> from {} needs
```

The first group. Use it with a sort, or if there is no key.

<a id="find-sum"></a>

### `Find.sum`

```blood reference
pub fn Find.sum<M: Model, V: Number + bson.Decode>(q: Find<M, M>, field: Field<M, V>) -> V from {} needs
```

The sum of a number in all documents of the read: `Item.find(filter).sum(f.stock)`. It is 0 without
documents. If the sum does not fit the type, it fails with [`Error.BadDocument`](#error).

<a id="find-average"></a>

### `Find.average`

```blood reference
pub fn Find.average<M: Model, V: Number>(q: Find<M, M>, field: Field<M, V>) -> Option<f64> from {} needs
```

The average of a number in all documents of the read. `.None` if no document has the field.

<a id="find-smallest"></a>

### `Find.smallest`

```blood reference
pub fn Find.smallest<M: Model, V: Ordered + bson.Decode>(q: Find<M, M>, field: Field<M, V>) -> Option<V> from {} needs
```

The smallest value in all documents of the read. `.None` if no document has the field.

<a id="find-largest"></a>

### `Find.largest`

```blood reference
pub fn Find.largest<M: Model, V: Ordered + bson.Decode>(q: Find<M, M>, field: Field<M, V>) -> Option<V> from {} needs
```

The largest value in all documents of the read. `.None` if no document has the field.

<a id="find-distinct"></a>

### `Find.distinct`

```blood reference
pub fn Find.distinct<M: Model, V: bson.Decode>(q: Find<M, M>, field: Field<M, V>) -> Vec<V> from {} needs
```

The different values of a field, smallest one first. It leaves out documents without the field, and
fails with [`Error.TooMany`](#error) if there are more than [`MAX_WITHOUT_LIMIT`](#max-without-limit) values. For more, use
[`Find.group`](#find-group) with a key and a limit.

<a id="shape"></a>

### `Shape`

```blood reference
pub struct Shape {
    pub name: str,
    /// The type is an `Option`.
    pub optional: bool,
    /// It is not optional and has no default.
    pub necessary: bool,
}
```

One field of a struct with `@derive(typeo.Nested)`.

## References

<a id="loaded"></a>

### `Loaded`

```blood reference
pub struct Loaded<K, R> {
    // private fields
}
```

The result of a load: documents by ID.

<a id="loaded-get"></a>

### `Loaded.get`

```blood reference
pub fn Loaded.get<K: Eq + Hash, R>(l: Loaded<K, R>, id: K) -> Option<view R> from
```

The document with this ID. `.None` if no document has it, or if you did not ask for it.

<a id="loaded-len"></a>

### `Loaded.len`

```blood reference
pub fn Loaded.len<K, R>(l: Loaded<K, R>) -> u64
```

The number of documents.

<a id="loaded-missing"></a>

### `Loaded.missing`

```blood reference
pub fn Loaded.missing<K: std.Clone, R>(l: Loaded<K, R>) -> Vec<K>
```

The IDs that no document has, such as the ID of a deleted customer. MongoDB does not check that a
document exists when you store its ID.

<a id="load-fn"></a>

### `load`

```blood reference
pub fn load<M: Model + bson.Decode>(ids: [Id<M>]) -> Loaded<Id<M>, M> from {} needs
```

Gets the documents with these IDs, in one command for each 1000 different IDs.

```blood
let orders = Order.find(typeo.every()).limit(50).all()?
let customers = typeo.load([ o.customer for o in orders ])?
for o in orders {
    if customers.get(o.customer) is .Some(c) { std.sys.Stdio.write_out(c.name)? }
}
```

One ID can be in the list many times. To read only some fields, or to add a condition, see
[`Find.load`](#find-load).

<a id="load-keys-fn"></a>

### `load_keys`

```blood reference
pub fn load_keys<M: Model + bson.Decode, V: bson.Encode + bson.Decode + Eq + Hash + std.Clone>(keys: [Key<M, V>]) -> Loaded<Key<M, V>, M> from {} needs
```

As [`load`](#load-fn), for a model whose ID is not a [`Id`](#id).

<a id="find-load"></a>

### `Find.load`

```blood reference
pub fn Find.load<M: Model, R: bson.Decode>(q: Find<M, R>, ids: [Id<M>]) -> Loaded<Id<M>, R> from {} needs
```

As [`load`](#load-fn), but only the documents that also match the filter. With a [`Part`](#part), MongoDB sends only its
fields: `CustomerName.find(typeo.every()).load(ids)`.

It fails with [`Error.Invalid`](#error) if the read has a skip or a limit.

<a id="find-load-keys"></a>

### `Find.load_keys`

```blood reference
pub fn Find.load_keys<M: Model, R: bson.Decode, V: bson.Encode + bson.Decode + Eq + Hash + std.Clone>(q: Find<M, R>, keys: [Key<M, V>]) -> Loaded<Key<M, V>, R> from {} needs
```

As [`Find.load`](#find-load), for a model whose ID is not a [`Id`](#id).

## Writes

<a id="insert"></a>

### `Insert`

```blood reference
pub struct Insert<M> {
    // private fields
}
```

A new document of model `M`.

<a id="insert-fn"></a>

### `insert`

```blood reference
pub fn insert<M, N: bson.Encode>(new: N) -> Insert<M> from {}
```

Starts an insert. `Item.insert(new)` calls this.

<a id="insert-run"></a>

### `Insert.run`

```blood reference
pub fn Insert.run<M: Model + bson.Encode + bson.Decode>(q: Insert<M>) -> M from {} needs
```

Checks the rules, stores the document and returns it with its ID and its defaults.

<a id="insertmany"></a>

### `InsertMany`

```blood reference
pub struct InsertMany<M> {
    // private fields
}
```

New documents of model `M`.

<a id="insert-many-fn"></a>

### `insert_many`

```blood reference
pub fn insert_many<M, N: bson.Encode>(new: Vec<N>) -> InsertMany<M> from {}
```

Starts an insert of many documents. `Item.insert_many(new)` calls this.

<a id="insertmany-run"></a>

### `InsertMany.run`

```blood reference
pub fn InsertMany.run<M: Model + bson.Encode + bson.Decode>(q: InsertMany<M>) -> Vec<M> from {} needs
```

Checks the rules of all documents, stores the documents in order, and returns them with their IDs
and their defaults. An empty list sends nothing.

If a value breaks a rule, typeo sends nothing. The field in [`Error.Invalid`](#error) then starts with the
position of the document, such as `2.stock` for the third one. If MongoDB refuses a document, it
stops there, and the documents before it stay: see [`Error.InsertStopped`](#error).

<a id="change"></a>

### `Change`

```blood reference
pub enum Change<V> {
    Unchanged,
    Set(V),
}
```

A change to a field that always has a value.

<a id="optionalchange"></a>

### `OptionalChange`

```blood reference
pub enum OptionalChange<V> {
    Unchanged,
    Set(V),
    /// Removes the field.
    Clear,
}
```

A change to an optional field.

<a id="fieldchange"></a>

### `FieldChange`

```blood reference
pub struct FieldChange {
    // private fields
}
```

What one field of a patch does.

<a id="patch"></a>

### `Patch`

```blood reference
pub trait Patch {
    fn changes(p: Self) -> Vec<FieldChange> from {};
}
```

The changes of a patch such as `Item.Patch`. `@derive(typeo.Model)` implements it.

<a id="number"></a>

### `Number`

```blood reference
pub trait Number {}
```

Numbers, which `inc` can change.

<a id="update"></a>

### `Update`

```blood reference
pub struct Update<M, P> {
    // private fields
}
```

A change to documents of model `M`. `P` is its patch, such as `Item.Patch`.

<a id="update-fn"></a>

### `update`

```blood reference
pub fn update<M, P>(filter: Filter<M>, many: bool) -> Update<M, P> from {}
```

Starts an update. `Item.update_one(filter)` and `Item.update_many(filter)` call this.

<a id="update-set"></a>

### `Update.set`

```blood reference
pub fn Update.set<M, P: Patch>(move u: Update<M, P>, patch: P) -> Update<M, P>
```

Changes the fields that `patch` gives. The other fields stay the same.

<a id="update-inc"></a>

### `Update.inc`

```blood reference
pub fn Update.inc<M, P, V: bson.Encode + Number>(move u: Update<M, P>, field: Field<M, V>, by: V) -> Update<M, P>
```

Adds `by` to a number. A negative `by` subtracts.

typeo does not know the stored number, so it cannot check a rule such as `min: 0` here. Put the
limit in the filter: `f.stock.gte(2)` before `.inc(f.stock, -2)`.

<a id="update-push"></a>

### `Update.push`

```blood reference
pub fn Update.push<M, P, E: bson.Encode>(move u: Update<M, P>, field: Field<M, Vec<E>>, item: E) -> Update<M, P>
```

Adds `item` to the end of an array.

<a id="update-add-to-set"></a>

### `Update.add_to_set`

```blood reference
pub fn Update.add_to_set<M, P, E: bson.Encode>(move u: Update<M, P>, field: Field<M, Vec<E>>, item: E) -> Update<M, P>
```

Adds `item` to an array that does not have it.

<a id="update-pull"></a>

### `Update.pull`

```blood reference
pub fn Update.pull<M, P, E: bson.Encode>(move u: Update<M, P>, field: Field<M, Vec<E>>, item: E) -> Update<M, P>
```

Removes each element that is equal to `item` from an array.

<a id="update-run"></a>

### `Update.run`

```blood reference
pub fn Update.run<M: Model + bson.Encode + bson.Decode, P>(u: Update<M, P>) -> UpdateCounts needs
```

Checks the rules and sends the update.

<a id="update-run-and-get"></a>

### `Update.run_and_get`

```blood reference
pub fn Update.run_and_get<M: Model + bson.Encode + bson.Decode, P>(u: Update<M, P>) -> M from {} needs
```

As [`Update.run`](#update-run) for an `upsert_one`, but it returns the document: the one that matched, with the
changes, or the new one. MongoDB does both as one step.

```blood
let item = Item.upsert_one(f.sku.eq("B-10"), .{ sku: "B-10", name: "Bolt" }).run_and_get()?
```

For an update without a new document, use [`FindAndUpdate`](#findandupdate). This fails with [`Error.Invalid`](#error).

<a id="findandupdate"></a>

### `FindAndUpdate`

```blood reference
pub struct FindAndUpdate<M, P> {
    // private fields
}
```

A change to one document that also returns the document. MongoDB does both as one step.

<a id="find-and-update-fn"></a>

### `find_and_update`

```blood reference
pub fn find_and_update<M, P>(filter: Filter<M>) -> FindAndUpdate<M, P> from {}
```

Starts a change that returns the document. `Item.find_and_update(filter)` calls this.

<a id="findandupdate-sort"></a>

### `FindAndUpdate.sort`

```blood reference
pub fn FindAndUpdate.sort<M, P>(move q: FindAndUpdate<M, P>, order: Order<M>) -> FindAndUpdate<M, P>
```

Selects which document changes if more than one matches: the first one in this order. The next
call applies to documents that are equal in this one.

<a id="findandupdate-set"></a>

### `FindAndUpdate.set`

```blood reference
pub fn FindAndUpdate.set<M, P: Patch>(move q: FindAndUpdate<M, P>, patch: P) -> FindAndUpdate<M, P>
```

See [`Update.set`](#update-set).

<a id="findandupdate-inc"></a>

### `FindAndUpdate.inc`

```blood reference
pub fn FindAndUpdate.inc<M, P, V: bson.Encode + Number>(move q: FindAndUpdate<M, P>, field: Field<M, V>, by: V) -> FindAndUpdate<M, P>
```

See [`Update.inc`](#update-inc).

<a id="findandupdate-push"></a>

### `FindAndUpdate.push`

```blood reference
pub fn FindAndUpdate.push<M, P, E: bson.Encode>(move q: FindAndUpdate<M, P>, field: Field<M, Vec<E>>, item: E) -> FindAndUpdate<M, P>
```

See [`Update.push`](#update-push).

<a id="findandupdate-add-to-set"></a>

### `FindAndUpdate.add_to_set`

```blood reference
pub fn FindAndUpdate.add_to_set<M, P, E: bson.Encode>(move q: FindAndUpdate<M, P>, field: Field<M, Vec<E>>, item: E) -> FindAndUpdate<M, P>
```

See [`Update.add_to_set`](#update-add-to-set).

<a id="findandupdate-pull"></a>

### `FindAndUpdate.pull`

```blood reference
pub fn FindAndUpdate.pull<M, P, E: bson.Encode>(move q: FindAndUpdate<M, P>, field: Field<M, Vec<E>>, item: E) -> FindAndUpdate<M, P>
```

See [`Update.pull`](#update-pull).

<a id="findandupdate-run"></a>

### `FindAndUpdate.run`

```blood reference
pub fn FindAndUpdate.run<M: Model + bson.Encode + bson.Decode, P>(q: FindAndUpdate<M, P>) -> Option<M> from {} needs
```

Checks the rules, changes the document and returns it as it is after the change. The result is
`.None` if no document matches.

If it fails with [`Error.BadDocument`](#error), the change is stored, but the document does not fit the struct.

<a id="findandupdate-run-before"></a>

### `FindAndUpdate.run_before`

```blood reference
pub fn FindAndUpdate.run_before<M: Model + bson.Encode + bson.Decode, P>(q: FindAndUpdate<M, P>) -> Option<M> from {} needs
```

As [`FindAndUpdate.run`](#findandupdate-run), but it returns the document as it was before the change.

<a id="delete"></a>

### `Delete`

```blood reference
pub struct Delete<M> {
    // private fields
}
```

Removes documents of model `M`.

<a id="delete-fn"></a>

### `delete`

```blood reference
pub fn delete<M>(filter: Filter<M>, many: bool) -> Delete<M> from {}
```

Starts a delete. `Item.delete_one(filter)` and `Item.delete_many(filter)` call this.

<a id="delete-run"></a>

### `Delete.run`

```blood reference
pub fn Delete.run<M: Model>(q: Delete<M>) -> u64 needs
```

Sends the delete and returns the number of deleted documents.

<a id="findanddelete"></a>

### `FindAndDelete`

```blood reference
pub struct FindAndDelete<M> {
    // private fields
}
```

Removes one document and returns it. MongoDB does both as one step.

<a id="find-and-delete-fn"></a>

### `find_and_delete`

```blood reference
pub fn find_and_delete<M>(filter: Filter<M>) -> FindAndDelete<M> from {}
```

Starts a delete that returns the document. `Item.find_and_delete(filter)` calls this.

<a id="findanddelete-sort"></a>

### `FindAndDelete.sort`

```blood reference
pub fn FindAndDelete.sort<M>(move q: FindAndDelete<M>, order: Order<M>) -> FindAndDelete<M>
```

Selects which document goes if more than one matches: the first one in this order. The next call
applies to documents that are equal in this one.

<a id="findanddelete-run"></a>

### `FindAndDelete.run`

```blood reference
pub fn FindAndDelete.run<M: Model + bson.Decode>(q: FindAndDelete<M>) -> Option<M> from {} needs
```

Deletes the document and returns it. The result is `.None` if no document matches.

If it fails with [`Error.BadDocument`](#error), the document is deleted, but it did not fit the struct.

<a id="upsert-fn"></a>

### `upsert`

```blood reference
pub fn upsert<M, P, N: bson.Encode>(filter: Filter<M>, new: N) -> Update<M, P> from {}
```

Starts an update with a new document. `Item.upsert_one(filter, new)` calls this.

If no document matches `filter`, MongoDB inserts `new`, and the other steps of the update apply to
it: with `stock: 0` in `new`, `.inc(f.stock, 5)` stores 5. Without other steps, a document that
matches does not change.

Two calls at the same time can both insert. Put a unique index on the field of the filter: one of
them then fails with [`Error.Duplicate`](#error), and you can call it again.

## Rules

<a id="rule"></a>

### `Rule`

```blood reference
pub struct Rule {
    /// The field's name in MongoDB.
    pub field: str,
    pub limit: Limit,
}
```

One rule of a field, from an attribute such as `@typeo.Model(min: 0)`.

<a id="limit"></a>

### `Limit`

```blood reference
pub enum Limit {
    /// The smallest number.
    Min(i64),
    /// The largest number.
    Max(i64),
    /// The fewest characters of a text, or values of a list.
    MinLen(i64),
    /// The most characters of a text, or values of a list.
    MaxLen(i64),
}
```

The limit of a [`Rule`](#rule).

## Indexes

<a id="spec"></a>

### `Spec`

```blood reference
pub struct Spec {
    // private fields
}
```

The indexes that a collection must have. `Item.spec()`, [`index`](#index-fn) and [`unique_index`](#unique-index-fn) make one.

<a id="indexdefinition"></a>

### `IndexDefinition`

```blood reference
pub struct IndexDefinition {
    // private fields
}
```

One index of a [`Spec`](#spec).

<a id="index-fn"></a>

### `index`

```blood reference
pub fn index<M: Model>(fields: [Order<M>]) -> Spec from {}
```

An index on fields of one model, in order: `typeo.index([f.name.asc(), f.stock.desc()])`.

<a id="unique-index-fn"></a>

### `unique_index`

```blood reference
pub fn unique_index<M: Model>(fields: [Order<M>]) -> Spec from {}
```

An index that refuses a second document with the same values. MongoDB counts a missing field as
a value here.

<a id="partial-index-fn"></a>

### `partial_index`

```blood reference
pub fn partial_index<M: Model>(fields: [Order<M>], filter: Filter<M>) -> Spec from {}
```

An index of only the documents that `filter` selects. MongoDB uses it only for a read whose filter
has the same condition, or a smaller one.

```blood
typeo.partial_index([f.name.asc()], f.stock.gt(0))
```

MongoDB accepts `eq`, `gt`, `gte`, `lt`, `lte`, `one_of`, `and` and `or` in this filter.

<a id="partial-unique-index-fn"></a>

### `partial_unique_index`

```blood reference
pub fn partial_unique_index<M: Model>(fields: [Order<M>], filter: Filter<M>) -> Spec from {}
```

An index that refuses a second document with the same values, but only compares the documents that
`filter` selects. See [`partial_index`](#partial-index-fn).

<a id="text"></a>

### `Text`

```blood reference
pub trait Text {}
```

A field that [`text_index`](#text-index-fn) can use.

<a id="weight"></a>

### `Weight`

```blood reference
pub struct Weight<M> {
    // private fields
}
```

One field of a [`text_index`](#text-index-fn).

<a id="field-weight"></a>

### `Field.weight`

```blood reference
pub fn Field.weight<M, V: Text>(f: Field<M, V>, weight: u32) -> Weight<M> from {}
```

The field in a [`text_index`](#text-index-fn). A word in a field with weight 10 counts 10 times as much as one in a
field with weight 1. The largest weight is 99,999.

<a id="text-index-fn"></a>

### `text_index`

```blood reference
pub fn text_index<M: Model>(fields: [Weight<M>], language: str = "english") -> Spec from {}
```

The index that [`text_search`](#text-search-fn) needs. A collection can have only one.

```blood
typeo.text_index([f.name.weight(10), f.note.weight(1)])
```

MongoDB finds different forms of a word, such as `bolt` and `bolts`, by the rules of `language`.
`"none"` finds only the same word.

<a id="date"></a>

### `Date`

```blood reference
pub trait Date {}
```

Dates, which [`expiring_index`](#expiring-index-fn) can use.

<a id="expiring-index-fn"></a>

### `expiring_index`

```blood reference
pub fn expiring_index<M: Model, V: Date>(field: Field<M, V>, seconds: u64) -> Spec from {}
```

An index that deletes documents: MongoDB deletes a document `seconds` after the date in `field`,
or up to some minutes later. A document that does not have the field stays.

<a id="indexname"></a>

### `IndexName`

```blood reference
pub struct IndexName {
    pub collection: str,
    pub name: str,
}
```

The name of an index in a collection.

<a id="syncreport"></a>

### `SyncReport`

```blood reference
pub struct SyncReport {
    /// Indexes that it made.
    pub created: Vec<IndexName>,
    /// Indexes on the correct fields with different options, such as an index that is not unique.
    /// The rule of the model does not apply until you replace them.
    pub different: Vec<IndexName>,
    /// Indexes that no definition names.
    pub unknown: Vec<IndexName>,
}
```

What [`sync_indexes`](#sync-indexes-fn) did and found.

<a id="sync-indexes-fn"></a>

### `sync_indexes`

```blood reference
pub fn sync_indexes(specs: [Spec]) -> SyncReport from {} needs
```

Makes the missing indexes. It never changes or deletes an index: the report shows the rest.

Call it in a deployment step, not at each start. It fails with [`Error.Duplicate`](#error) if stored
documents break a new unique index. Indexes that it made before the error stay.

```blood
typeo.sync_indexes([Item.spec(), typeo.index([f.name.asc(), f.stock.desc()])])?
```

## Raw BSON

<a id="rawaggregate"></a>

### `RawAggregate`

```blood reference
pub struct RawAggregate<M, R> {
    // private fields
}
```

An aggregation on the collection of `M` that gives an `R` for each document of its result.

<a id="raw-aggregate-fn"></a>

### `raw_aggregate`

```blood reference
pub fn raw_aggregate<M, R>(pipeline: Vec<bson.Document>) -> RawAggregate<M, R> from {}
```

typeo does not check the stages, so never build them from a document that a user sent.
`R` can be a struct with `@derive(typeo.Nested)`, or a `bson.Document`.

<a id="rawaggregate-all"></a>

### `RawAggregate.all`

```blood reference
pub fn RawAggregate.all<M: Model, R: bson.Decode>(q: RawAggregate<M, R>) -> Vec<R> from {} needs
```

Runs the aggregation. It has no maximum, so add a `$limit` stage if the result can be large.

## Errors

<a id="error"></a>

### `Error`

```blood reference
pub enum Error {
    /// A value breaks a rule, or an update cannot work. typeo sent nothing.
    Invalid { field: str, rule: str },
    /// A stored document does not fit the struct. Repair the document.
    BadDocument { id: str, path: str, problem: str },
    /// `.all()` has no limit, and more than `limit` documents match. Add `.limit(n)`.
    TooMany { limit: u64 },
    /// A unique index refused the write. `index` is its name, such as `sku_1`.
    Duplicate { index: str },
    /// The connection stopped after the send, so the write possibly happened. Read the document
    /// before you try again: a second `.inc()` could change it two times.
    OutcomeUnknown,
    /// An `insert_many` stopped. The first `stored` documents are in the database, and `cause` belongs
    /// to the next one. If `cause` is `OutcomeUnknown`, more documents are possibly stored. In a
    /// transaction, no document stays if you do not commit.
    InsertStopped { stored: u64, cause: Error },
    /// The driver reported a different error.
    Store {
        message: str,
        /// The error code of MongoDB, if the server gave one.
        code: Option<i32> = .None,
        /// True if MongoDB stopped the transaction and stored nothing. Start it again from `begin`.
        restart_transaction: bool = false,
    },
}
```

The failure of each query.

## The live layer

<a id="live"></a>

### `Live`

```blood reference
pub layer Live(db: view mongo.Database): typeo.Store needs { mongo.Io } fails { typeo.Error }
```

Sends the commands of typeo to one database.

```blood
let client = mongo.Client.connect(url)?
defer client.close()
let db = client.database("shop")
provide { typeo.mongo.Live(db) } { .. }
```

For a transaction, use the database of a session: `let db = session.database("shop")`.
The layer fails if the system has no random bytes for new IDs.

<a id="transaction-fn"></a>

### `transaction`

```blood reference
pub fn transaction<T>(client: mongo.Client, database: str, body: mongo.Database -> Result<T, typeo.Error> from
```

Runs `body` in a transaction: all its changes are stored, or none.

`body` gets the database of the transaction. Provide the layer **in** it, and call a function that
has the queries:

```blood
let order = typeo.mongo.transaction(client, "shop") { db =>
    provide { typeo.mongo.Live(db) } { try place(customer, lines) }
}?
```

Nothing is stored if `body` gives `.Err(e)` or fails with an error of its own. If MongoDB stops the
transaction because a different one changed the same document, or the connection stops in `body`, it runs again after a
short wait, for up to 10 seconds. So it must do nothing outside the database.

It fails with `OutcomeUnknown` if the connection stopped during the commit and the
result is not known. MongoDB needs a replica set for transactions.

## The recorder

<a id="command"></a>

### `Command`

```blood reference
pub enum Command {
    Find(FindCommand),
    Count(CountCommand),
    Insert(InsertCommand),
    InsertMany(InsertManyCommand),
    Update(UpdateCommand),
    FindAndUpdate(FindAndUpdateCommand),
    FindAndDelete(FindAndDeleteCommand),
    Delete(DeleteCommand),
    Aggregate(AggregateCommand),
    ListIndexes(str),
    CreateIndex(IndexCommand),
}
```

A command that the [`Recorder`](#recorder) got.

<a id="reply"></a>

### `Reply`

```blood reference
pub enum Reply {
    /// For `find`, `aggregate` and `list_indexes`. For `find_and_update`, `find_and_delete` and
    /// `run_and_get`, one document or none.
    Documents(Vec<bson.Document>),
    /// For `count`, and the number of deleted documents for `delete`.
    Count(u64),
    /// For `insert`, and for `insert_many` if it stored all documents.
    Inserted,
    /// For an `insert_many` that stopped after `stored` documents.
    InsertedSome { stored: u64, failure: StoreError },
    /// For `update`.
    Updated(UpdateCounts),
    /// For `create_index`.
    IndexCreated,
    /// The next command fails, whatever it is.
    Failure(StoreError),
}
```

An answer that a test prepares for the [`Recorder`](#recorder).

<a id="recordercontrol"></a>

### `RecorderControl`

```blood reference
pub service RecorderControl {
    /// Adds the answer for the next command that has none.
    fn reply(answer: Reply)
    /// The commands, first one first.
    fn sent() -> Vec<Command>
    /// Sets the time for `created` and `updated` fields. Before the first call, it is the start of 1970.
    fn set_now(time: bson.DateTime)
}
```

Controls the [`Recorder`](#recorder) from a test.

<a id="recorder"></a>

### `Recorder`

```blood reference
pub layer Recorder: Store, RecorderControl
```

Records each command and gives the answers that the test prepared, in order. It does not
evaluate filters. A command without the correct answer fails, so a test cannot pass by accident.

Its IDs are 000000000000000000000001, 000000000000000000000002, and so on.

## The store

<a id="storeerror"></a>

### `StoreError`

```blood reference
pub enum StoreError {
    /// A unique index refused the write.
    Duplicate { index: str },
    /// The write possibly happened.
    OutcomeUnknown,
    /// The fields are the same as in [[Error.Store]].
    Failed { message: str, code: Option<i32> = .None, restart_transaction: bool = false },
}
```

The failure of a [`Store`](#store) command. A query changes it into an [`Error`](#error).

<a id="findcommand"></a>

### `FindCommand`

```blood reference
pub struct FindCommand {
    pub collection: str,
    pub filter: bson.Document,
    /// The fields to return, such as `{ name: 1 }`. Empty for all fields.
    pub projection: bson.Document = bson.Document.new(),
    pub sort: bson.Document,
    pub skip: u64,
    /// The maximum number of documents. It is never 0.
    pub limit: u64,
}
```

A read.

<a id="countcommand"></a>

### `CountCommand`

```blood reference
pub struct CountCommand {
    pub collection: str,
    pub filter: bson.Document,
}
```

A count.

<a id="insertcommand"></a>

### `InsertCommand`

```blood reference
pub struct InsertCommand {
    pub collection: str,
    pub document: bson.Document,
}
```

An insert of one document.

<a id="insertmanycommand"></a>

### `InsertManyCommand`

```blood reference
pub struct InsertManyCommand {
    pub collection: str,
    /// One document or more.
    pub documents: Vec<bson.Document>,
}
```

An insert of many documents, in order.

<a id="insertmanyresult"></a>

### `InsertManyResult`

```blood reference
pub struct InsertManyResult {
    /// The number of stored documents, from the start of the list.
    pub stored: u64,
    /// Why it stopped before the end.
    pub failure: Option<StoreError> = .None,
}
```

The result of an insert of many documents.

<a id="updatecommand"></a>

### `UpdateCommand`

```blood reference
pub struct UpdateCommand {
    pub collection: str,
    pub filter: bson.Document,
    pub update: bson.Document,
    pub many: bool,
    /// Insert a document if none matches.
    pub upsert: bool = false,
}
```

An update. `many` is false for one document.

<a id="findandupdatecommand"></a>

### `FindAndUpdateCommand`

```blood reference
pub struct FindAndUpdateCommand {
    pub collection: str,
    pub filter: bson.Document,
    /// Selects the document if more than one matches.
    pub sort: bson.Document,
    pub update: bson.Document,
    /// Return the document as it is after the change, not before.
    pub return_new: bool,
    /// Insert a document if none matches.
    pub upsert: bool = false,
}
```

An update of one document that returns the document.

<a id="findanddeletecommand"></a>

### `FindAndDeleteCommand`

```blood reference
pub struct FindAndDeleteCommand {
    pub collection: str,
    pub filter: bson.Document,
    /// Selects the document if more than one matches.
    pub sort: bson.Document,
}
```

A delete of one document that returns the document.

<a id="updatecounts"></a>

### `UpdateCounts`

```blood reference
pub struct UpdateCounts {
    /// Documents that the filter selected.
    pub matched: u64,
    /// Documents that changed. This is less than `matched` if some already had the new values.
    pub modified: u64,
    /// Documents that an upsert inserted: 0 or 1. `matched` does not count them.
    pub inserted: u64 = 0,
}
```

The result of an update.

<a id="deletecommand"></a>

### `DeleteCommand`

```blood reference
pub struct DeleteCommand {
    pub collection: str,
    pub filter: bson.Document,
    pub many: bool,
}
```

A delete. `many` is false for one document.

<a id="aggregatecommand"></a>

### `AggregateCommand`

```blood reference
pub struct AggregateCommand {
    pub collection: str,
    pub pipeline: Vec<bson.Document>,
}
```

An aggregation.

<a id="indexcommand"></a>

### `IndexCommand`

```blood reference
pub struct IndexCommand {
    pub collection: str,
    /// The path and the direction of each field, in order.
    pub keys: bson.Document,
    pub unique: bool,
    /// The index leaves out documents that do not have the field.
    pub sparse: bool,
    /// MongoDB deletes a document this number of seconds after the date in the field.
    pub expires_after: Option<u64> = .None,
    /// The index has only the documents that this filter selects. Empty for all.
    pub partial: bson.Document = bson.Document.new(),
    /// For a text index: the weight of each field. Empty for other indexes.
    pub weights: bson.Document = bson.Document.new(),
    /// For a text index: the language of the text. Empty for other indexes.
    pub language: str = "",
}
```

A new index.

<a id="store"></a>

### `Store`

```blood reference
pub service Store {
    /// Makes an ID. This does not use the network.
    fn new_id() -> bson.ObjectId
    /// The time for `created` and `updated` fields. This does not use the network.
    fn now() -> bson.DateTime
    fn find(c: FindCommand) -> Vec<bson.Document> fails { StoreError }
    fn count(c: CountCommand) -> u64 fails { StoreError }
    fn insert(c: InsertCommand) fails { StoreError }
    /// Fails only if it does not know that a document was stored. See [[InsertManyResult]].
    fn insert_many(c: InsertManyCommand) -> InsertManyResult fails { StoreError }
    fn update(c: UpdateCommand) -> UpdateCounts fails { StoreError }
    fn find_and_update(c: FindAndUpdateCommand) -> Option<bson.Document> fails { StoreError }
    fn find_and_delete(c: FindAndDeleteCommand) -> Option<bson.Document> fails { StoreError }
    fn delete(c: DeleteCommand) -> u64 fails { StoreError }
    fn aggregate(c: AggregateCommand) -> Vec<bson.Document> fails { StoreError }
    /// The definitions of the indexes. The list is empty if the collection does not exist.
    fn list_indexes(collection: str) -> Vec<bson.Document> fails { StoreError }
    fn create_index(c: IndexCommand) fails { StoreError }
}
```

Sends commands to MongoDB. A function that has `needs { typeo.Store }` can use the network.

Use `typeo.mongo.Live` or [`Recorder`](#recorder). You can write your own layer, but a version before 1.0 can
add operations and command fields, and your layer then does not compile until you add them.
