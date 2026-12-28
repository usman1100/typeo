# How it works

## Two packages

| Package | Contains | Capabilities |
|---|---|---|
| `typeo` | All logic | None |
| `typeo.mongo` | One layer that calls the driver | Clock, files, network, random |

Between them is one service, `typeo.Store`. A query makes a command, such as `UpdateCommand`, and gives it to the store. The
command and its answer are BSON documents.

```text
Item.find(..).all()  ->  FindCommand  ->  typeo.Store  ->  typeo.mongo.Live  ->  mongo.blood  ->  MongoDB
                                                      ->  typeo.Recorder (in a test)
```

You can write your own layer for `typeo.Store`, for example one that records the time of each command.
A version before 1.0 can add operations to `typeo.Store`, and you must then add them to your layer.

## The generated code

`@derive(typeo.Model)` on `Item` makes these items:

| Item | Contents |
|---|---|
| `Item.Fields`, `Item.fields()` | A `typeo.Field<Item, V>` for each field |
| `Item.New` | The values for an insert |
| `Item.Patch` | `.Unchanged`, `.Set(v)` and, for an optional field, `.Clear` |
| `Item.find`, `insert`, `insert_many`, `update_one`, `update_many`, `upsert_one`, `find_and_update`, `find_and_delete`, `delete_one`, `delete_many` | Short calls to typeo |
| `Item.spec()` | The indexes |
| `bson.Encode`, `bson.Decode` | The BSON mapping |

To see the code of your struct:

```sh
blood show --expanded shop.Item
```

The generated code has only data and calls. All logic is in usual functions in `typeo/`, which have tests.

`@derive(typeo.Part)` makes `find` and the BSON mapping. The derive sees the fields of the model through the type of the ID, and
compares them.

## How `.each` reads

`.each` does not keep a cursor of MongoDB. It sends one `find` for each 1,000 documents, in the order of the IDs, and each one starts
after the last ID of the one before. The index of `_id` makes this fast. If the filter selects few documents of a large
collection, an index on its fields helps, as for each read.

With a sort, the next `find` starts after the values of the last document. A document with a value of a wrong type is not left out:
the read reports it.

## How the build finds errors

A `Field<Item, i64>` knows its model and its value type. `f.stock.lt(5)` gives a `Filter<Item>`, and `Item.find` accepts only that. So a
wrong field name, a wrong value and a filter for a different model are type errors.

`build_errors/cases/` has a small wrong program for each error. `build_errors/run.py` checks that each one stops the build.

## What an insert does

1. It makes an ID, if the ID is a `typeo.Id` and you did not give one.
2. It adds the defaults, and checks the refined types.
3. It checks the rules. Until here, nothing was sent.
4. It sends one command.
