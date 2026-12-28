# Limits

> **Use typeo with test data only.** Blood, the driver and typeo are before version 1.0, and Blood's TLS has no security
> audit. MongoDB Atlas needs TLS.

typeo 0.1 is made for Blood 0.0.25, and tested with MongoDB 7.

## Not in version 0.1

| Missing | Use this |
|---|---|
| References between collections | Store the ID, and do a second query |
| Insert of many documents in one command | A loop, or `insert_many` of the driver |
| Upsert, and an update that returns the document | The driver |
| Reads of only some fields | `typeo.raw_aggregate` with `$project` |
| Text search and patterns | `typeo.raw_filter` |
| Cursors for very large results | Pages, or `find` of the driver |
| Automatic timestamps, and functions that run before a save | Set the values in your code |
| Automatic migrations | [Change a model](change-a-model.md) |
| A different name for a field in MongoDB | The same name in the struct |

## Known limits

- An optional field cannot have a refined type.
- A nested struct cannot have rules or indexes of its own. `typeo.index` can index its fields.
- `.set()` cannot change one field of a nested struct. `.inc()`, `.push()`, `.add_to_set()` and `.pull()` can.
- An update can change each field one time.
- `typeo.Store` is not shareable. In parallel work, such as `std.tasks.par_map`, each worker must provide its own
  `typeo.mongo.Live(db)`. The client can be the same.
- If you write a filter of a wrong model directly in a call, Blood reports `type_mismatch` at the correct location, but it does not
  name the two types.
