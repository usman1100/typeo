# typeo

A MongoDB ODM for [Blood](https://github.com/anomalyco/blood). A misspelled field, an incorrect type,
or an operator that does not fit the field stops the build, not the request.

> **Use typeo with test data only.** Blood and the driver are before version 1.0, and Blood's TLS has
> no security audit. MongoDB Atlas needs TLS.

typeo needs Blood 0.0.25. It is tested with MongoDB 7.

## Start

Make a folder with this layout. Copy `typeo` and `typeo_mongo` from this repository.

```text
my_app/
  workspace.blood
  shop/
    package.blood
    main.blood
  typeo/
  typeo_mongo/
```

`workspace.blood`. The grants let the driver read certificates and use the network.

```blood file=workspace.blood
Workspace {
    toolchain: "0.0.25"
    members: ["shop", "typeo", "typeo_mongo"]
    grants: [
        Grant { via: ["mongo", "tls"], caps: [.Fs] }
        Grant { via: ["mongo", "tls.io"], caps: [.Fs, .Net] }
    ]
}
```

`shop/package.blood`

```blood file=shop/package.blood
Package {
    name: "shop"
    entry: "shop.main"
    caps: [.Clock, .Env, .Fs, .Net, .Random, .Stdio]
    deps: [
        Dep {
            name: "mongo"
            source: .Git { url: "https://github.com/infinitytmbots/mongo.blood", tag: "v0.2.2" }
            caps: [.Clock, .Fs, .Net, .Random]
        }
        Dep { name: "typeo", caps: [] }
        Dep { name: "typeo.mongo", caps: [.Clock, .Fs, .Net, .Random] }
    ]
}
```

`shop/main.blood`

```blood file=shop/main.blood
namespace shop

@derive(typeo.Model)
@typeo.Model(collection: "items")
pub struct Item {
    @typeo.Model(id)
    pub id: typeo.Id<Item>,
    @typeo.Model(unique, min_len: 1)
    pub sku: str,
    pub name: str,
    @typeo.Model(min: 0)
    pub stock: i64 = 0,
    pub note: Option<str>,
}

/// Sells `pieces` of an item. The result is false if the stock is too small.
fn sell(id: typeo.Id<Item>, pieces: i64) -> bool needs { typeo.Store } fails { typeo.Error } {
    let f = Item.fields()
    let sale = Item.update_one(f.id.eq(id).and(f.stock.gte(pieces))).inc(f.stock, -pieces).run()?
    sale.matched == 1
}

fn run() needs { typeo.Store, std.sys.Stdio } fails { typeo.Error, std.sys.IoError } {
    typeo.sync_indexes([Item.spec()])?
    Item.delete_many(typeo.every()).run()?

    let bolt = Item.insert(.{ sku: "B-10", name: "Bolt", stock: 5 }).run()?
    for pieces in [3i64, 3] {
        let sold = sell(bolt.id, pieces)?
        std.sys.Stdio.write_out(if sold { "Sold $pieces\n" } else { "Not enough for $pieces\n" })?
    }

    let f = Item.fields()
    for item in Item.find(f.stock.lt(5)).sort(f.name.asc()).limit(20).all()? {
        std.sys.Stdio.write_out("${item.name}: ${item.stock}\n")?
    }
}

pub fn main() fails { mongo.Error, typeo.Error, typeo.StoreError, std.sys.IoError } {
    provide { std.sys.Host } {
        let client = mongo.Client.connect(std.sys.Env.var("MONGO_URL") ?? "mongodb://localhost:27017")?
        defer client.close()
        let db = client.database("typeo_readme")
        provide { typeo.mongo.Live(db) } { run()? }
    }
}
```

Start a server and run the program:

```sh
docker run -d --name typeo-mongo -p 127.0.0.1:27017:27017 mongo:7
blood pkg lock
blood run shop.main
```

It prints:

```text file=output
Sold 3
Not enough for 3
Bolt: 2
```

Now write `f.stok` in place of `f.stock`, and run `blood check`. The build stops.

## Models

| Attribute | On | Effect |
|---|---|---|
| `collection: "items"` | the struct | The name of the collection. Necessary |
| `id` | one field | The field is stored as `_id`. Necessary. typeo makes the value of a `typeo.Id<Item>` |
| `unique`, `index` | a field | An index, which `typeo.sync_indexes` makes |
| `min`, `max` | a number | `insert` and `.Set(v)` refuse other values |
| `min_len`, `max_len` | text | The same, for the number of characters |

A field with a default can be left out of an insert. An `Option` field with no value is not stored.

A struct in a field or in an array needs `@derive(typeo.Nested)`, and an enum needs
`@derive(bson.Model)`. A nested struct cannot have rules or indexes of its own. A named refined type,
such as `type Stock = i64 where self >= 0`, works in both kinds of struct, but not in an `Option`.

## Read

Only `all`, `all_checked`, `first`, `count` and `run` go to the network. Each needs `typeo.Store`, so
the signature of your function shows it.

| Code | Selects |
|---|---|
| `f.stock.eq(5)`, `ne`, `lt`, `lte`, `gt`, `gte` | A comparison. `ne` also selects documents without the field |
| `f.sku.one_of(["B-10", "N-10"])` | One of the values |
| `f.note.is_missing()` | Documents without the field |
| `a.and(b)`, `a.or(b)`, `a.not()` | Combined filters |
| `f.address.at(a.city).eq("Lahore")` | A nested field, where `a` is `Address.fields()` |
| `f.tags.has("new")` | An array that has the value |
| `f.orders.any(o.sku.eq("B-10").and(o.pieces.gt(5)))` | An array with one element that matches both |
| `typeo.every()` | All documents |

- `.all()` without `.limit(n)` fails if more than 1,000 documents match. It never cuts the result.
- `.all()` stops at the first document that does not fit the struct. `.all_checked()` returns the good
  documents, and the ID, the path and the problem of each bad document.
- `typeo.raw_filter` and `typeo.raw_aggregate<Item, R>` accept BSON for all other cases. typeo does
  not check it, so never build it from data that a user sent.

## Write

```blood
Item.update_one(filter).set(.{ name: .Set("Nut"), note: .Clear }).run()?
Item.update_many(filter).inc(f.stock, 5).run()?
Item.update_one(filter).push(f.tags, "new").run()?     // also add_to_set and pull
Item.delete_many(filter).run()?
```

typeo does not know the stored number, so `min: 0` cannot protect `.inc()`. Put the limit in the
filter, as `sell` does.

| Error | Meaning | What to do |
|---|---|---|
| `Invalid { field, rule }` | A value breaks a rule. typeo sent nothing | Show the message |
| `BadDocument { id, path, problem }` | A stored document does not fit the struct | Repair the document |
| `Duplicate { index }` | A unique index refused the write | Tell the user that the value exists |
| `TooMany { limit }` | `.all()` has no limit and too many documents match | Add `.limit(n)` |
| `OutcomeUnknown` | The connection stopped after the send | Read the document before you try again |
| `Store { message }` | Any other error of the driver | Record it and stop |

typeo never repeats a write. After `OutcomeUnknown`, a second `.inc()` could change the stock two times.

## Indexes

```blood
let r = typeo.sync_indexes([Item.spec(), typeo.index([f.name.asc(), f.stock.desc()])])?
```

Call it in a deployment step. It makes the missing indexes, and it never changes or deletes one.
Examine `r.different` and `r.unknown`: an index in `different` does not do what the model says.

## Transactions

Write the block directly, with a layer for the session. MongoDB needs a replica set for this.

```blood
let session = client.start_session()?
defer session.close()
let inside = session.database("shop")
session.begin()?
provide { typeo.mongo.Live(inside) } {
    // The queries here are in the transaction.
}
session.commit()?
```

Do not move the block into a helper that takes a closure. In Blood, a closure keeps the service of the
location where you wrote it, so its queries would run outside the transaction, with no error.

## Tests without a server

`typeo.Recorder` records each command and gives the answers that you prepare. It does not evaluate
filters.

```blood
test "a sale puts the limit in the filter" {
    provide { typeo.Recorder } {
        typeo.RecorderControl.reply(.Updated(typeo.UpdateCounts { matched: 0, modified: 0 }))
        assert !sell(typeo.Id.from_raw(bson.ObjectId.ZERO), 2)?
        assert typeo.RecorderControl.sent().len() == 1
    }
}
```

A test that names `bson` needs it in `deps`, with the same tag as in `typeo/package.blood`.

## Work on typeo

```sh
blood check && blood lint && blood test --skip-tag live
python3 build_errors/run.py    # wrong programs must not compile
scripts/live.sh                # live tests, the example and this README, on MongoDB in Docker
```
