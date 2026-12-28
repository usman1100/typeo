# Tests

## Without a server

`typeo.Recorder` is a `typeo.Store` for tests. It records each command, and gives the answers that you prepare, in order.

```blood
test "low stock is sorted by name" {
    provide { typeo.Recorder } {
        let bolt = bson.doc().with("_id", bson.ObjectId.ZERO).with("sku", "B-10").with("name", "Bolt")
        typeo.RecorderControl.reply(.Documents([bolt]))

        let f = Item.fields()
        let items = Item.find(f.stock.lt(5)).sort(f.name.asc()).all()?
        assert items.len() == 1 && items[0].stock == 0

        let sent = typeo.RecorderControl.sent()
        assert sent[0] is .Find(command) && command.filter == f.stock.lt(5).document()
        assert sent[0] is .Find(command) && command.sort.to_json() == r#"{"name":1}"#
    }
}
```

| Command | Answer |
|---|---|
| `all`, `all_checked`, `first`, `raw_aggregate`, `group`, `distinct` | `.Documents([..])` |
| `sum`, `average`, `smallest`, `largest` | `.Documents([d])`, where `d` has the field `total` |
| `each` | `.Documents([..])`, and one more for each 1,000 documents |
| `count`, `delete_one`, `delete_many` | `.Count(n)` |
| `insert` | `.Inserted` |
| `insert_many` | `.Inserted`, or `.InsertedSome { stored, failure }` if it stops |
| `update_one`, `update_many` | `.Updated(typeo.UpdateCounts { matched, modified })` |
| `upsert_one` | The same, with `inserted: 1` if it inserts |
| `find_and_update`, `find_and_delete`, `run_and_get` | `.Documents([..])` with one document, or none |
| `load`, `load_keys` | `.Documents([..])` for each 1,000 different IDs. No command for an empty list |
| `sync_indexes` | `.Documents([..])` for each collection, and `.IndexCreated` for each new index |
| each command | `.Failure(e)`, to test an error |

If a command has no answer, or has the answer for a different command, it fails. A test cannot pass by accident.

### Test an error

```blood
test "a duplicate gives a message" {
    provide { typeo.Recorder } {
        typeo.RecorderControl.reply(.Failure(.Duplicate { index: "sku_1" }))
        assert (try Item.insert(.{ sku: "B-10", name: "Bolt" }).run()) is .Err(.Duplicate { .. })
    }
}
```

### Test that nothing was sent

```blood
test "a negative stock is not sent" {
    provide { typeo.Recorder } {
        let wrong = try Item.insert(.{ sku: "B-10", name: "Bolt", stock: -1 }).run()
        assert wrong == .Err(.Invalid { field: "stock", rule: "min 0" })
        assert typeo.RecorderControl.sent().is_empty()
    }
}
```

The IDs that typeo makes in a test are always `000000000000000000000001`, `000000000000000000000002`, and so on.

The time for `created` and `updated` fields is the start of 1970. Change it with
`typeo.RecorderControl.set_now(bson.DateTime.from_millis(5000))`.

## With a server

The recorder does not evaluate filters. It shows that you send the correct command, not that the command finds the correct
documents. Use a real server for:

- a filter that you are not sure about, above all with arrays or missing fields
- unique indexes
- two users at the same time
- transactions

Give these tests a tag, so that you can leave them out:

```blood
@tag("live")
test "live: the last piece is sold one time" {
    provide { std.sys.Host } {
        let client = mongo.Client.connect(std.sys.Env.var("MONGO_URL") ?? "mongodb://localhost:27017")?
        defer client.close()
        let db = client.database("shop_test")
        db.drop()?
        provide { typeo.mongo.Live(db) } {
            let f = Item.fields()
            let bolt = Item.insert(.{ sku: "B-10", name: "Bolt", stock: 1 }).run()?
            let last = f.id.eq(bolt.id).and(f.stock.gte(1))
            assert Item.update_one(last).inc(f.stock, -1).run()?.matched == 1
            assert Item.update_one(last).inc(f.stock, -1).run()?.matched == 0
        }
    }
}
```

```sh
blood test --skip-tag live    # without a server
blood test --tag live         # with a server
```

`db.drop()` deletes the database. Use a name that only the tests use.
