# Changelog

## 0.3.0 (not released)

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
