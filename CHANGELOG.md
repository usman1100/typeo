# Changelog

## Unreleased

typeo now needs Blood 0.0.26, bson.blood 0.1.4 and mongo.blood 0.2.3. The code of typeo is the same.

- If your `package.blood` lists `bson` or `mongo`, change their tags to `v0.1.4` and `v0.2.3`, set `toolchain: "0.0.26"` in
  `workspace.blood`, and run `blood pkg lock`.
- Blood 0.0.27 and 0.0.28 are not supported yet, because mongo.blood does not support them yet.

## 1.0.0 (2026-12-28)

The names and the behavior of typeo are now stable. See [Upgrade](docs/upgrade.md) for the exact promise. The code is the same as in 0.9.

- New tests compare typeo with the same work in memory: random filters, sorts, pages, totals, groups, updates and upserts, on MongoDB 7
  and 8. A longer run with 10,000 random conditions found no difference.

Version 1.0 is not a promise about Blood and the driver. They are before version 1.0, and Blood's TLS has no security audit. So use typeo with
test data only.

## 0.9.0 (2026-12-28)

This is the last version before 1.0. From now on, a new version does not break your program. See [Upgrade](docs/upgrade.md) for the exact
promise.

- Security: `.push()` and `.add_to_set()` store a document that has a key such as `$each` or `$slice`, or MongoDB refuses it. Before, MongoDB
  read the key as an instruction, and could remove elements of the list. This was possible only for a list of `bson.Document` or `bson.Value`.
- Security: `.one_of()` does not read a pattern in a `bson.Value` as a search, and `.key_date()` does not read a time zone such as `$name`
  as a field.
- New guides: [Security](docs/security.md) and [Upgrade](docs/upgrade.md).

Changes that can stop your build:

- `typeo.Id.from_raw(x)` is now `typeo.Id.of(x)`.

## 0.7.0 (2026-12-28)

- `typeo.mongo.transaction(client, "shop") { db => .. }`: commits, starts again after a conflict, and repeats a commit that lost its
  connection. See [Transactions](docs/transactions.md).
- `typeo.Id` and `typeo.Key` have a JSON form, so a model can have `@derive(std.Json)`.
- `min_len` and `max_len` also work on a list.
- Faster: a read of 1,000 documents needed 44% more time than the plain driver, and now needs 12% more. `insert_many` needed 102% more, and
  now needs 78% more. One document needs the same time. See [Speed](docs/speed.md).
- A new example: [an order service over HTTP](examples/orders).

Changes that can stop your build:

- `typeo.mongo.Live(db)` fails with `typeo.Error`, not with `typeo.StoreError`. Remove `typeo.StoreError` from your `fails { .. }`, and
  remove its arms in a `catch`.

## 0.6.0 (2026-12-28)

- `.group([..])` on a read: sums, averages, counts, and smallest and largest values for each group. The build checks each field of
  the result. See [Totals](docs/totals.md).
- `.sum`, `.average`, `.smallest`, `.largest` and `.distinct` on a read.
- `key_date`: groups for each hour, day, month or year, in a time zone.
- Fixed: an aggregation that lost its connection gave `OutcomeUnknown`. Now it gives `Store`, if it has no `$out` or `$merge`.

Changes that can stop your build:

- `typeo.Nested` has the new operation `shape`. This is important only if you implement it without `@derive`.

## 0.5.0 (2026-12-28)

- `typeo.load` and `typeo.load_keys`: the documents of many references in one command. See [References](docs/references.md).
- `.load(ids)` on a read, for some fields or with a filter.
- `find_and_delete`: deletes a document and returns it.
- `.run_and_get()` on an `upsert_one`: finds the document or makes it, and returns it.
- Fixed: a model with an ID of a different model did not compile if that model had a rule or an index.

Changes that can stop your build:

- `typeo.Store` has the new operation `find_and_delete`, and `FindAndUpdateCommand` has the new field `upsert`. This is important
  only if you wrote your own layer.

## 0.4.0 (2026-12-28)

- `typeo.partial_index` and `typeo.partial_unique_index`: indexes of only the documents that a filter selects.
- `typeo.text_index`, `typeo.text_search` and `.sort_by_score()`: search for words.
- `starts_with` and `contains` on text fields.
- `.each` works with a `.sort()`.
- A `typeo.Part` can have some fields of a nested struct, and `typeo.Key` for a model whose ID is not a `typeo.Id`.
- The build compares the type of the ID in a part with the model.

Changes that can stop your build:

- In a part, write `@typeo.Model(id)` in place of `@typeo.Part(id)`. `typeo.PartAttrs` is removed.
- `IndexCommand` has the new fields `partial`, `weights` and `language`. This is important only if you wrote your own layer.

## 0.3.0 (2026-12-28)

- `.each { item => .. }` on a read: any number of documents, with only 1,000 in memory.
- `@derive(typeo.Part)`: reads only some fields of a model. The build compares them with the model.
- `expires_after` on a date field, and `typeo.expiring_index`: MongoDB deletes old documents.
- `created` and `updated` on a date field: typeo stores the time of the insert and of the last update.
- Fixed: a read that lost its connection gave `OutcomeUnknown`, which is only for writes. Now it gives `Store`.

Changes that can stop your build:

- `typeo.Find` has two types: `typeo.Find<Item, Item>` in place of `typeo.Find<Item>`. The second one is what the read gives.
- `typeo.Store` has the new operation `now`. `FindCommand` has the new field `projection`, and `IndexCommand` has
  `expires_after`. This is important only if you wrote your own layer.

## 0.2.0 (2026-12-28)

- `Item.insert_many`: typeo checks all documents before it sends them. If MongoDB stops, `typeo.Error.InsertStopped` tells how
  many are stored.
- `Item.upsert_one`: changes a document, or inserts a full one. `UpdateCounts` has the new field `inserted`.
- `Item.find_and_update`: changes one document and returns it, after or before the change.
- `typeo.Recorder` can make more than 255 IDs. Before, the test stopped.

Changes that can stop your build:

- `typeo.Error` has the new variant `InsertStopped`. A `match` without a last arm for other errors needs it.
- `typeo.Store` has the new operations `insert_many` and `find_and_update`, and `UpdateCommand` has the new field `upsert`. This
  is important only if you wrote your own layer.

## 0.1.0 (2026-12-28)

The first version. It needs Blood 0.0.25, bson.blood 0.1.3 and mongo.blood 0.2.2. It is tested with
MongoDB 7 and 8.

- Models: `@derive(typeo.Model)`, and `@derive(typeo.Nested)` for structs in fields and arrays.
- Reads: typed filters, sorts, `all`, `all_checked`, `first` and `count`.
- Writes: `insert`, `update_one`, `update_many`, `delete_one` and `delete_many`, with the rules
  `min`, `max`, `min_len` and `max_len`.
- Indexes: `unique`, `index`, `typeo.index`, `typeo.unique_index` and `typeo.sync_indexes`.
- Raw BSON: `typeo.raw_filter` and `typeo.raw_aggregate`.
- Errors: `typeo.Error.Store` has the `code` of MongoDB, and `restart_transaction` if MongoDB stopped a transaction.
- `typeo.Recorder` for tests without a server, and `typeo.mongo.Live` for MongoDB.

`typeo.Store` can get new operations in each version before 1.0.

Known limits:

- An optional field cannot have a refined type.
- A nested struct cannot have rules or indexes of its own.
- If a filter of the wrong model is written directly in a call, Blood 0.0.25 reports `type_mismatch`
  at the correct location, but it does not name the two types.
