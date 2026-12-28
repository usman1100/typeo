# Tutorial

You will build a program that sells parts from a stock. It never sells a part that is not there, also
when two buyers act at the same time. You will test it with no server, then run it on MongoDB.

You need Blood 0.0.25 and Docker.

## 1. Make the project

Make this layout.

```text
my_app/
  workspace.blood
  shop/
    package.blood
    item.blood
    stock.blood
    stock_tests.blood
    main.blood
```

`workspace.blood` names the members. The grants let the driver read certificates and use the network.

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

`shop/package.blood` names the dependencies. `typeo` has `caps: []`: it cannot use the network. Only
`typeo.mongo` and the driver can.

```blood file=shop/package.blood
Package {
    name: "shop"
    entry: "shop.main"
    caps: [.Clock, .Env, .Fs, .Net, .Random, .Stdio]
    deps: [
        Dep { name: "bson", source: .Git { url: "https://github.com/infinitytmbots/bson.blood", tag: "v0.1.3" } }
        Dep {
            name: "mongo"
            source: .Git { url: "https://github.com/infinitytmbots/mongo.blood", tag: "v0.2.2" }
            caps: [.Clock, .Fs, .Net, .Random]
        }
        Dep { name: "typeo", source: .Git { url: "https://github.com/usman1100/typeo", tag: "v0.2.0", path: "typeo" }, caps: [] }
        Dep {
            name: "typeo.mongo"
            source: .Git { url: "https://github.com/usman1100/typeo", tag: "v0.2.0", path: "typeo_mongo" }
            caps: [.Clock, .Fs, .Net, .Random]
        }
    ]
}
```

## 2. Write the model

A model is a struct with `@derive(typeo.Model)`. Put this in `shop/item.blood`:

```blood file=shop/item.blood
namespace shop

@derive(typeo.Model, Eq, Show)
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
```

- `collection` is the name in MongoDB.
- `id` marks the field that MongoDB stores as `_id`. typeo makes its value.
- `unique` asks for an index that refuses a second item with the same `sku`.
- `min` and `min_len` are rules. typeo checks them before it sends a value.
- `stock` has a default, and `note` is optional. An insert can leave out both.

## 3. Read and write

Put the logic in `shop/stock.blood`:

```blood file=shop/stock.blood
namespace shop

/// Sells `pieces` of an item. The result is false if the stock is too small.
pub fn sell(id: typeo.Id<Item>, pieces: i64) -> bool needs { typeo.Store } fails { typeo.Error } {
    let f = Item.fields()
    let enough = f.id.eq(id).and(f.stock.gte(pieces))
    let sale = Item.update_one(enough).inc(f.stock, -pieces).run()?
    sale.matched == 1
}

/// Items that have fewer than `limit` pieces, by name.
pub fn low_stock(limit: i64) -> Vec<Item> from {} needs { typeo.Store } fails { typeo.Error } {
    let f = Item.fields()
    Item.find(f.stock.lt(limit)).sort(f.name.asc()).limit(20).all()?
}
```

`Item.fields()` gives a typed name for each field. `f.stock` holds an `i64`, so `f.stock.lt("5")` stops the
build. So does `f.stok`.

`needs { typeo.Store }` in a signature shows that the function can use the database. A function without
it cannot, and the compiler checks this.

`sell` does not read the stock first. If it did, two buyers could both read "1 piece" and both buy it.
Here, the filter and the change are one command, and MongoDB does them as one step. If the stock is too
small, the filter selects no document and `matched` is 0.

## 4. Test it with no server

`typeo.Recorder` takes the place of MongoDB. It records each command, and gives the answers that you
prepare. Put this in `shop/stock_tests.blood`:

```blood file=shop/stock_tests.blood
namespace shop

test "a sale changes the stock only if there are enough pieces" {
    provide { typeo.Recorder } {
        typeo.RecorderControl.reply(.Updated(typeo.UpdateCounts { matched: 0, modified: 0 }))
        assert !sell(typeo.Id.from_raw(bson.ObjectId.ZERO), 2)?

        let sent = typeo.RecorderControl.sent()
        assert sent.len() == 1
        assert sent[0] is .Update(command) && command.update.to_json() == r#"{"$inc":{"stock":-2}}"#
    }
}
```

Run it:

```sh
blood pkg lock
blood test shop
```

## 5. Run it on MongoDB

`shop/main.blood` connects, and gives the live layer to the rest of the program:

```blood file=shop/main.blood
namespace shop

fn run() needs { typeo.Store, std.sys.Stdio } fails { typeo.Error, std.sys.IoError } {
    // A real program makes its indexes in a deployment step, not at each start.
    typeo.sync_indexes([Item.spec()])?
    Item.delete_many(typeo.every()).run()?

    let bolt = Item.insert(.{ sku: "B-10", name: "Bolt", stock: 5 }).run()?
    Item.insert(.{ sku: "N-10", name: "Nut", stock: 80 }).run()?

    for pieces in [2i64, 2, 2] {
        let sold = sell(bolt.id, pieces)?
        std.sys.Stdio.write_out(if sold { "Sold $pieces\n" } else { "Not enough for $pieces\n" })?
    }
    for item in low_stock(5)? { std.sys.Stdio.write_out("Low: ${item.name}, ${item.stock} left\n")? }

    match (try Item.insert(.{ sku: "B-10", name: "Other bolt" }).run()) {
        .Ok(_) => std.sys.Stdio.write_out("Two items have the same sku\n")?,
        .Err(.Duplicate { index }) => std.sys.Stdio.write_out("Refused by the index $index\n")?,
        .Err(e) => fail e,
    }
}

pub fn main() fails { mongo.Error, typeo.Error, typeo.StoreError, std.sys.IoError } {
    provide { std.sys.Host } {
        let client = mongo.Client.connect(std.sys.Env.var("MONGO_URL") ?? "mongodb://localhost:27017")?
        defer client.close()
        let db = client.database("typeo_tutorial")
        provide { typeo.mongo.Live(db) } { run()? }
    }
}
```

Start a server, if the one from the README does not run already. Then run the program:

```sh
docker run -d --name typeo-mongo -p 127.0.0.1:27017:27017 mongo:7
blood run shop.main
```

```text file=output
Sold 2
Sold 2
Not enough for 2
Low: Bolt, 1 left
Refused by the index sku_1
```

Remove the server with `docker rm -f typeo-mongo`.

## Next

- Add an address or a list to a struct: [Models](models.md#nested-structs).
- Add a field to a model that already has documents: [Change a model](change-a-model.md).
- See all filters: [Read](read.md).
