# typeo

A MongoDB ODM for [Blood](https://github.com/anomalyco/blood). A misspelled field, an incorrect type,
or an operator that does not fit the field stops the build, not the request.

> **Use typeo with test data only.** Blood and the driver are before version 1.0, and Blood's TLS has
> no security audit. MongoDB Atlas needs TLS.

typeo needs Blood 0.0.25. It is tested with MongoDB 7 and 8.

## Start

Make a folder with this layout.

```text
my_app/
  workspace.blood
  shop/
    package.blood
    main.blood
```

`workspace.blood`. The grants let the driver read certificates and use the network.

```blood file=workspace.blood
Workspace {
    toolchain: "0.0.25"
    members: ["shop"]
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
        Dep { name: "typeo", source: .Git { url: "https://github.com/usman1100/typeo", tag: "v1.0.0", path: "typeo" }, caps: [] }
        Dep {
            name: "typeo.mongo"
            source: .Git { url: "https://github.com/usman1100/typeo", tag: "v1.0.0", path: "typeo_mongo" }
            caps: [.Clock, .Fs, .Net, .Random]
        }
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

pub fn main() fails { mongo.Error, typeo.Error, std.sys.IoError } {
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

## What you get

```blood
// Filters know the type of each field, also in nested structs and arrays.
let in_lahore = c.address.at(a.city).eq("Lahore")
let large_order = c.lines.any(l.sku.eq("B-10").and(l.pieces.gt(5)))
let customers = Customer.find(in_lahore.and(large_order)).sort(c.name.asc()).limit(20).all()?

// Updates name only what changes.
Item.update_one(f.sku.eq("B-10")).set(.{ name: .Set("Bolt M6"), note: .Clear }).inc(f.stock, 5).run()?

// Insert the item if it is not there, or change the one that is.
Item.upsert_one(f.sku.eq("N-10"), .{ sku: "N-10", name: "Nut" }).inc(f.stock, 5).run()?

// Read any number of documents, without all of them in memory.
let pieces: i64 = 0
Item.find(f.stock.gt(0)).each { item => pieces += item.stock }?

// Get the items of many sales in one command.
let sales = Sale.find(typeo.every()).limit(50).all()?
let items = typeo.load([ s.item for s in sales ])?

// Totals for each group, with a checked type for each field of the result.
let t = GradeStock.fields()
let totals = Item.find(f.stock.gt(0)).group([t.grade.key(f.grade), t.pieces.sum(f.stock), t.items.count()]).all()?

// Search for words, with the best ones first.
let found = Item.find(typeo.text_search("steel bolt")).sort_by_score().limit(20).all()?

// Indexes come from the model.
let report = typeo.sync_indexes([Item.spec(), typeo.index([f.grade.asc(), f.stock.desc()])])?
```

- **Visible network calls.** Only a function with `needs { typeo.Store }` can use the database.
- **Checks before a write.** A value that breaks a rule, such as `min: 0`, is not sent.
- **Clear reports about old documents.** `.all_checked()` lists each document that does not fit the struct.
- **Reads of some fields.** A `typeo.Part` is checked against its model.
- **Times.** typeo stores the time of the insert and of the last update, and MongoDB can delete old documents.
- **Tests without a server.** `typeo.Recorder` records each command.
- **The driver stays in reach.** Use raw BSON, or mongo.blood directly, for all other cases.

## Documentation

- [Tutorial](docs/tutorial.md): build and test a small program.
- Guides: [models](docs/models.md), [read](docs/read.md), [write](docs/write.md), [totals](docs/totals.md), [references](docs/references.md), [indexes](docs/indexes.md),
  [change a model](docs/change-a-model.md), [transactions](docs/transactions.md), [errors](docs/errors.md),
  [tests](docs/tests.md), [raw BSON](docs/raw.md).
- [Reference](docs/reference.md), [how it works](docs/how-it-works.md), [speed](docs/speed.md), [security](docs/security.md), [upgrade](docs/upgrade.md) and [limits](docs/limits.md).
- Examples: [a stock program](examples/stock) and [an order service over HTTP](examples/orders).

## Work on typeo

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a vulnerability, see [SECURITY.md](SECURITY.md).

typeo has the [MIT license](LICENSE).
