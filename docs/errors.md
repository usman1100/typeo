# Errors

All queries fail with `typeo.Error`.

| Error | Cause | What to do |
|---|---|---|
| `Invalid { field, rule }` | A value breaks a rule, or an update cannot work. typeo sent nothing | Show the message to the user |
| `Duplicate { index }` | A unique index refused the write | Tell the user that the value exists |
| `BadDocument { id, path, problem }` | A stored document does not fit the struct | [Repair the document](change-a-model.md#find-bad-documents) |
| `TooMany { limit }` | `.all()` has no limit, and more than 1,000 documents match | Add `.limit(n)` |
| `InsertStopped { stored, cause }` | `insert_many` stopped. The first `stored` documents are in the database | Examine `cause`, and continue after the document that it refused |
| `OutcomeUnknown` | The connection stopped after the send | Read before you write again |
| `Store { message, code, restart_transaction }` | A different error of the driver or the server | If `restart_transaction` is true, [start the transaction again](transactions.md#if-two-transactions-change-the-same-document). If not, record it, and stop |

Handle the errors that a user can cause, and let the others continue:

```blood
fn add_item(sku: str, name: str) -> str needs { typeo.Store } fails { typeo.Error } {
    match (try Item.insert(.{ sku: sku.clone(), name: name.clone() }).run()) {
        .Ok(item) => "Added ${item.name}",
        .Err(.Invalid { field, rule }) => "The field $field must keep the rule: $rule",
        .Err(.Duplicate { index }) if index == "sku_1" => "This sku exists",
        .Err(e) => fail e.clone(),
    }
}
```

## Invalid

`rule` is the rule as text: `min 0`, `max_len 20`, or the condition of a refined type. In an update, `Invalid` also tells you that
two steps change the same field, that a step changes the ID, or that the update has no change.

## Duplicate

`index` is the name of the index, such as `sku_1`, or `_id_` if the ID exists. For the names, see
[Indexes](indexes.md#the-report).

## InsertStopped

MongoDB stores the documents of an `insert_many` in order. `stored` is the number of documents before the stop, so it is also the
position of the document that MongoDB refused. `cause` is the error for that document, such as `Duplicate`.

If `cause` is `OutcomeUnknown`, more than `stored` documents are possibly in the database. In a transaction, no document
stays if you do not commit.

## OutcomeUnknown

typeo sent the write, but the connection stopped before the answer. MongoDB did it, or did not do it.

Do not send it again without a check: a second `.inc()` could change the stock two times. Read the document first. If you
cannot see the difference in the document, make it visible. For example, store the ID of each sale:

```blood
fn sell_once(id: typeo.Id<Item>, sale: str) -> bool needs { typeo.Store } fails { typeo.Error } {
    let f = Item.fields()
    let open = f.id.eq(id).and(f.stock.gte(1)).and(f.tags.has(sale).not())
    Item.update_one(open).inc(f.stock, -1).push(f.tags, sale).run()?.matched == 1
}
```

You can send this again for the same sale: the second one selects no document.

An insert is simpler. Give the ID yourself, and send the same insert again. If the first one succeeded, you get
`Duplicate { index: "_id_" }`.

## Store

`code` is the [error code of MongoDB](https://www.mongodb.com/docs/manual/reference/error-codes/), such as `.Some(13)` if the
user has no permission. It is `.None` if the server gave no code, for example because there is no connection. Do not compare
the text of `message`: it can change.

`restart_transaction` is true only in a transaction that MongoDB stopped. Nothing was stored.

## Errors outside a query

`typeo.mongo.Live(db)` fails with `typeo.StoreError` if the system has no random bytes for new IDs. `mongo.Client.connect` and the
session functions fail with `mongo.Error`.
