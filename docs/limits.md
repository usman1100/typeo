# Limits

> **Use typeo with test data only.** Blood, the driver and typeo are before version 1.0, and Blood's TLS has no security
> audit. MongoDB Atlas needs TLS.

typeo 0.3 is made for Blood 0.0.25, and tested with MongoDB 7 and 8 on one server that is a replica set.

## Not in version 0.3

| Missing | Use this |
|---|---|
| References between collections | Store the ID, and do a second query |
| An upsert that returns the document, and a delete that returns it | `find_one_and_update` and `find_one_and_delete` of the driver |
| Different writes in one command | `bulk_write` of the driver |
| A part of a nested struct, or of a model whose ID is not a `typeo.Id` | `typeo.raw_aggregate` with `$project` |
| Text search and patterns | `typeo.raw_filter` |
| Partial indexes and text indexes | `create_index` of the driver |
| `.each` with a sort, or for an aggregation | Pages, or `find` and `aggregate` of the driver |
| Functions that run before a save | A function of your own that does the write |
| Automatic migrations | [Change a model](change-a-model.md) |
| A different name for a field in MongoDB | The same name in the struct |

## Limits of the driver

- TLS needs version 1.3. A password can have only printable ASCII characters.
- Atlas and sharded clusters are not tested. Transactions do not work on a sharded cluster.
- It refuses servers before MongoDB 4.2.

## Known limits

- An optional field cannot have a refined type.
- A nested struct cannot have rules or indexes of its own. `typeo.index` can index its fields.
- `.set()` cannot change one field of a nested struct. `.inc()`, `.push()`, `.add_to_set()` and `.pull()` can.
- An update can change each field one time.
- An index that you make with the driver is in `unknown` in the report of `typeo.sync_indexes`.
- `typeo.Store` can get new operations in each version before 1.0. If you write your own layer for it, you must then add them.
- `typeo.Store` is not shareable. In parallel work, such as `std.tasks.par_map`, each worker must provide its own
  `typeo.mongo.Live(db)`. The client can be the same.
- If you write a filter of a wrong model directly in a call, Blood reports `type_mismatch` at the correct location, but it does not
  name the two types.
