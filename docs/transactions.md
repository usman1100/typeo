# Transactions

Use a transaction if two or more documents must change together. For one document you do not need it: one update is
always one step. See [Change a number safely](write.md#change-a-number-safely).

MongoDB needs a replica set for transactions. The driver does not support them on a sharded cluster.

## The correct form

Make a layer from the database of the session. The queries in that block are in the transaction.

```blood
/// Moves pieces from one item to a different item. The result is false if there are not enough.
fn move_stock(client: mongo.Client, from_id: typeo.Id<Item>, to_id: typeo.Id<Item>, pieces: i64) -> bool needs { mongo.Io } fails { mongo.Error, typeo.Error, typeo.StoreError } {
    let session = client.start_session()?
    defer session.close()
    let inside = session.database("shop")

    session.begin()?
    provide { typeo.mongo.Live(inside) } {
        let f = Item.fields()
        let taken = Item.update_one(f.id.eq(from_id).and(f.stock.gte(pieces))).inc(f.stock, -pieces).run()?
        let given = Item.update_one(f.id.eq(to_id)).inc(f.stock, pieces).run()?
        if taken.matched == 0 || given.matched == 0 { return false }
    }
    session.commit()?
    true
}
```

`session.close()` drops a transaction that is still open. So each `return` and each `?` before `commit` undoes all changes.

## The trap

Do not write a helper that takes a closure and provides the layer for it:

```blood
/// Wrong. The queries of `body` do not run in the transaction.
fn in_transaction(session: mongo.Session, body: () -> () fails E) needs { mongo.Io } fails { E, mongo.Error, typeo.StoreError } {
    let inside = session.database("shop")
    session.begin()?
    provide { typeo.mongo.Live(inside) } { body()? }
    session.commit()?
}
```

In Blood, a closure uses the `typeo.Store` of the place where you **wrote** it, not of the place that calls it. The queries of
`body` would use the layer outside the transaction. There is no error: an abort simply does not undo them.

A usual function with `needs { typeo.Store }`, such as `sell(id, 2)?`, is safe. Call it directly in the block.

## If the commit fails

If the connection stops during `commit`, the transaction possibly succeeded. Call `commit` again on the same session. Do
not run the full transaction again: it could move the stock two times.

```blood
fn commit_surely(session: mongo.Session) needs { mongo.Io } fails { mongo.Error } {
    let tries: u64 = 0
    loop {
        match (try session.commit()) {
            .Ok(_) => break,
            .Err(e) if tries < 5 && e.has_label("UnknownTransactionCommitResult") => tries += 1,
            .Err(e) => fail e,
        }
    }
}
```

## If two transactions change the same document

MongoDB stops one of them, and typeo gives `Store` with `restart_transaction: true`. Nothing was stored. Start that
transaction again from `begin`, with new reads:

```blood
fn move_stock_again(client: mongo.Client, from_id: typeo.Id<Item>, to_id: typeo.Id<Item>, pieces: i64) -> bool needs { mongo.Io } fails { mongo.Error, typeo.Error, typeo.StoreError } {
    let tries: u64 = 0
    loop {
        try { return move_stock(client, from_id, to_id, pieces)? } catch {
            typeo.Error.Store { restart_transaction: true, .. } if tries < 5 => tries += 1,
            _ => ?,
        }
    }
}
```

`move_stock` makes a new session each time, and does nothing outside the database. Do not send an email or change a
variable in such a function: it can run more than one time.
