# typeo documentation

**Start here**

- [Tutorial](tutorial.md): build a small stock program, with a test, in about 20 minutes.

**Guides**

- [Models](models.md): structs, IDs, defaults, rules, nested structs, and what MongoDB stores.
- [Read](read.md): filters, sorts, pages, nested fields and arrays.
- [Write](write.md): insert, update, delete, and changes that are safe when two users act together.
- [Indexes](indexes.md): define them, make them, and read the report.
- [Change a model](change-a-model.md): old documents, bad documents and repairs.
- [Transactions](transactions.md): the correct form, and one trap.
- [Errors](errors.md): what each error means and what to do.
- [Tests](tests.md): test your code with no server.
- [Raw BSON](raw.md): when typeo cannot express a query.

**More**

- [Reference](reference.md): each public type and function.
- [How it works](how-it-works.md): the generated code and the driver boundary.
- [Security](security.md): what typeo protects, and what you must do.
- [Upgrade](upgrade.md): what stays the same, and the changes in each version.
- [Speed](speed.md): typeo compared with the plain driver.
- [Limits](limits.md): what typeo does not do. Read it before you select typeo.

The guides use one set of models, which is in [Models](models.md#the-models-of-this-guide). In the
short examples, `f` is `Item.fields()`, `c` is `Customer.fields()`, `a` is `Address.fields()` and `l` is
`Line.fields()`.
