# Speed

typeo calls the driver, and adds checks and a conversion to your struct. This table compares the same work with the plain driver and with
typeo, on a struct with 7 fields. Each value is a median.

| Work | Driver | typeo | Difference |
|---|---:|---:|---:|
| Insert one document | 184 µs | 185 µs | 0% |
| Read one by its ID | 184 µs | 185 µs | 0% |
| Update one | 190 µs | 191 µs | 0% |
| Insert 1,000 in one call | 3,573 µs | 6,377 µs | 78% |
| Read 1,000 in one call | 2,220 µs | 2,490 µs | 12% |

This was typeo 0.7 on an Apple M4 Pro, with MongoDB 8 in Docker on the same computer. A server in a network answers more slowly, so the
part of typeo is then smaller. Your numbers will be different: `scripts/speed.sh` measures them in less than a minute.

- **One document:** the server and the connection need almost all of the time.
- **`insert_many`:** typeo needs about 3 µs more for each document. It checks the rules of all documents before it sends the first
  one, and it gives you the stored documents with their IDs and defaults.
- **A read of many documents:** typeo needs about 0.3 µs more for each document. Read [only some fields](read.md#some-fields) if you do
  not need all.

## Make a program faster

- Add an [index](indexes.md) for each filter and sort that you use often. This is much more important than all of the above.
- Do not send a query for each element of a list. Use [`typeo.load`](references.md#load-the-documents), `one_of` or `insert_many`.
- Let MongoDB calculate [totals](totals.md).
