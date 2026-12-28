# Changelog

## 0.1.0 (not released)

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
