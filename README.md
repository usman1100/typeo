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

## What you get

```blood
// Filters know the type of each field, also in nested structs and arrays.
let in_lahore = c.address.at(a.city).eq("Lahore")
let large_order = c.lines.any(l.sku.eq("B-10").and(l.pieces.gt(5)))
let customers = Customer.find(in_lahore.and(large_order)).sort(c.name.asc()).limit(20).all()?

// Updates name only what changes.
Item.update_one(f.sku.eq("B-10")).set(.{ name: .Set("Bolt M6"), note: .Clear }).inc(f.stock, 5).run()?

// Indexes come from the model.
let report = typeo.sync_indexes([Item.spec(), typeo.index([f.grade.asc(), f.stock.desc()])])?
```

- **Visible network calls.** Only a function with `needs { typeo.Store }` can use the database.
- **Checks before a write.** A value that breaks a rule, such as `min: 0`, is not sent.
- **Clear reports about old documents.** `.all_checked()` lists each document that does not fit the struct.
- **Tests without a server.** `typeo.Recorder` records each command.
- **The driver stays in reach.** Use raw BSON, or mongo.blood directly, for all other cases.

## Documentation

- [Tutorial](docs/tutorial.md): build and test a small program.
- Guides: [models](docs/models.md), [read](docs/read.md), [write](docs/write.md), [indexes](docs/indexes.md),
  [change a model](docs/change-a-model.md), [transactions](docs/transactions.md), [errors](docs/errors.md),
  [tests](docs/tests.md), [raw BSON](docs/raw.md).
- [Reference](docs/reference.md), [how it works](docs/how-it-works.md) and [limits](docs/limits.md).

## Work on typeo

```sh
blood check && blood lint && blood test --skip-tag live
python3 build_errors/run.py             # wrong programs must not compile
python3 scripts/docs.py                 # the code and the links in the documentation
scripts/live.sh                         # the live tests and the documentation, on MongoDB in Docker
python3 scripts/reference.py            # write docs/reference.md again, after a change of a comment
```
