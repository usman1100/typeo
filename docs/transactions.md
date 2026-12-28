# Transactions

Use a transaction if two or more documents must change together. For one document you do not need it: one update is
always one step. See [Change a number safely](write.md#change-a-number-safely).

MongoDB needs a replica set for transactions. The driver does not support them on a sharded cluster.

## Run a transaction

Write a function that gets the database, provides the layer for it, and has the queries. Give it to `typeo.mongo.transaction`:

```blood
/// Moves pieces from one item to a different item.
fn move_stock(db: mongo.Database, from_id: typeo.Id<Item>, to_id: typeo.Id<Item>, pieces: i64) needs { mongo.Io } fails { typeo.Error } {
    provide { typeo.mongo.Live(db) } {
        let f = Item.fields()
        let taken = Item.update_one(f.id.eq(from_id).and(f.stock.gte(pieces))).inc(f.stock, -pieces).run()?
        let given = Item.update_one(f.id.eq(to_id)).inc(f.stock, pieces).run()?
        if taken.matched == 0 { fail .Invalid { field: "stock", rule: "$pieces pieces or more" } }
        if given.matched == 0 { fail .Invalid { field: "id", rule: "an item that exists" } }
    }
}

fn move_two(client: mongo.Client, from_id: typeo.Id<Item>, to_id: typeo.Id<Item>) needs { mongo.Io } fails { typeo.Error } {
    typeo.mongo.transaction(client, "shop") { db => try move_stock(db, from_id, to_id, 2) }?
}
```

If `move_stock` fails, MongoDB stores nothing. If it succeeds, typeo commits, and gives you its result.

`typeo.mongo.transaction` also does the difficult parts:

- If a different transaction changes the same document, MongoDB stops one of them. typeo starts it again after a
  short wait, for up to 10 seconds. After that, you get `Store` with `restart_transaction: true`.
- If the connection stops before the commit, nothing is stored, and typeo also starts again.
- If the connection stops during the commit, typeo sends the commit again. If the result is still not known, you get `OutcomeUnknown`.

**The function can run more than one time.** Do not send an email in it, and do not change a variable. Do this after the transaction.

## An error of your own

The closure gives a `Result` with a `typeo.Error`. If your function has a second kind of error, send it on with `fail`. The transaction
then also stores nothing:

```blood
@derive(Show)
struct ShopClosed { day: str }

fn sell_open(db: mongo.Database, id: typeo.Id<Item>, day: str) -> Item from {} needs { mongo.Io } fails { typeo.Error, ShopClosed } {
    if day == "Sunday" { fail ShopClosed { day: day.clone() } }
    provide { typeo.mongo.Live(db) } {
        let f = Item.fields()
        Item.find_and_update(f.id.eq(id).and(f.stock.gte(1))).inc(f.stock, -1).run()? ?? fail .Invalid { field: "stock", rule: "min 1" }
    }
}

fn sell_today(client: mongo.Client, id: typeo.Id<Item>, day: str) -> Item from {} needs { mongo.Io } fails { typeo.Error, ShopClosed } {
    typeo.mongo.transaction(client, "shop") { db =>
        try { .Ok(sell_open(db, id, day)?) } catch {
            ShopClosed { day: closed } => fail ShopClosed { day: closed.clone() },
            e => .Err(e.clone()),
        }
    }?
}
```

## The trap

A closure uses the `typeo.Store` of the place where you **wrote** it. So queries that you write directly in the closure use the layer
outside, and are not in the transaction:

```blood
/// Wrong. This insert stays also if the transaction stops.
fn wrong_place(client: mongo.Client) needs { mongo.Io, typeo.Store } fails { typeo.Error } {
    let _ = typeo.mongo.transaction(client, "shop") { _db => try Item.insert(.{ sku: "B-10", name: "Bolt" }).run() }?
}
```

There is no error. The correct function has `db: mongo.Database` and `needs { mongo.Io }`, not `needs { typeo.Store }`. If you do not use `db`,
the transaction is empty.

A usual function with `needs { typeo.Store }` is safe **in** the `provide` block, such as `sell(id, 2)?`.

## Do it yourself

The helper uses `session.begin()`, `session.commit()` and `session.abort()` of the driver. You can call them yourself: use
`typeo.mongo.Live(session.database("shop"))`, and see the [documentation of mongo.blood](https://mongo.bloodpkgs.org).
