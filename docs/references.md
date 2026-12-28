# References

A document can refer to a document of a different model. Store its ID:

```blood
@derive(typeo.Model, Eq, Show)
@typeo.Model(collection: "sales")
pub struct Sale {
    @typeo.Model(id)
    pub id: typeo.Id<Sale>,
    @typeo.Model(index)
    pub item: typeo.Id<Item>,
    @typeo.Model(index)
    pub buyer: typeo.Key<Customer, i64>,
    pub pieces: i64,
}
```

The type tells which model it is. Use `typeo.Id<Item>` if the ID of the model is a `typeo.Id`, and `typeo.Key<Customer, i64>` for all other
IDs. An ID of a wrong model stops the build:

```blood error="type_mismatch"
fn wrong(sale: Sale) -> typeo.Filter<Customer> from {} { Sale.fields().item.eq(sale.id) }
```

`typeo.Key.of(5)` makes a key, and `key.raw` is its value. MongoDB stores only the value.

## Nest or refer

Do not refer if you can nest. An address belongs to one customer and is read with the customer, so it is a
[nested struct](models.md#nested-structs). An item is in many sales and changes alone, so a sale refers to it.

## Load the documents

`typeo.load` gets the documents of many IDs in one command:

```blood
fn show_sales() needs { typeo.Store, std.sys.Stdio } fails { typeo.Error, std.sys.IoError } {
    let sales = Sale.find(typeo.every()).limit(50).all()?
    let items = typeo.load([ s.item for s in sales ])?
    let buyers = typeo.load_keys([ s.buyer for s in sales ])?
    for s in sales {
        let item = if items.get(s.item) is .Some(i) { i.name.clone() } else { "deleted item" }
        let buyer = if buyers.get(s.buyer) is .Some(b) { b.name.clone() } else { "deleted buyer" }
        std.sys.Stdio.write_out("$buyer: ${s.pieces} of $item\n")?
    }
}
```

This program sends three commands, for 50 sales or for 5. Do not call `.first()` for each sale in the loop: that sends one command
for each.

- An ID can be in the list many times. typeo asks for it one time.
- The IDs go in groups of 1,000, with one command for each group.

## Load only some fields, or only some documents

`.load(ids)` and `.load_keys(keys)` also end a `find`. Use a [part](read.md#some-fields) for some fields, and a filter for a condition:

```blood
@derive(typeo.Part)
struct ItemLabel {
    @typeo.Model(id)
    id: typeo.Id<Item>,
    name: str,
}

fn labels(sales: Vec<Sale>) -> typeo.Loaded<typeo.Id<Item>, ItemLabel> from {} needs { typeo.Store } fails { typeo.Error } {
    ItemLabel.find(typeo.every()).load([ s.item for s in sales ])?
}
```

## The other direction

To get the sales of an item, filter by the reference. The `index` on the field makes this fast:

```blood
fn sales_of(item: Item) -> Vec<Sale> from {} needs { typeo.Store } fails { typeo.Error } {
    let s = Sale.fields()
    Sale.find(s.item.eq(item.id)).sort(s.id.desc()).limit(20).all()?
}
```

For many items, use `s.item.one_of(ids)`.

## Documents that do not exist

MongoDB does not check a reference. If you delete an item, its sales keep the ID. A load does not fail then: `.get(id)` gives `.None`, and
`.missing()` has all IDs without a document. With a filter, it also has the IDs of the documents that the filter leaves out.

If the item must exist, check it and insert the sale in one [transaction](transactions.md). Only a read in the transaction is not
sufficient: a different user can delete the item before the commit. Change the item too, as in `.inc(f.stock, -pieces)`: MongoDB then
stops one of the two.
