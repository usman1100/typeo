# Security

> **Use typeo with test data only.** Blood and the driver are before version 1.0, and Blood's TLS and cryptography have no security audit.
> The table below is about typeo. It cannot make the layers under it safe.

To report a vulnerability, see [SECURITY.md](../SECURITY.md).

## What typeo does

| Attack | Protection |
|---|---|
| A user sends an operator, such as `{"$ne": null}`, in the place of a password | A `str` field takes only text. typeo puts each value after an operator, so MongoDB compares it and does not run it. This is also true for a field with the type `bson.Value` or `bson.Document` |
| A user sends a pattern | `starts_with` and `contains` find exactly the text. `eq` and `one_of` do not read a pattern in a value |
| A user sends the name of a field | A filter, a sort and an update take only a `typeo.Field`, not text |
| A user asks for all documents | `.all()` without a limit stops after 1,000 documents |
| A write of a wrong value | typeo checks the rules, and sends nothing if a value breaks one |

A live test sends operators, patterns and field names as values, and checks that MongoDB does not run them.

## What you must do

**Do not make a raw query from the data of a user.** `typeo.raw_filter` and `typeo.raw_aggregate` go to MongoDB as they are. Search for `raw_`
in a review. See [Raw BSON](raw.md).

**Do not read a model from a request.** With `@derive(std.Json)`, a user can give each field of the model, such as `is_admin` or `price`. Make
a struct with only the fields that a user can give:

```blood
@derive(std.Json)
struct ItemForm { sku: str, name: str }

fn add_from(text: str) -> Item from {} needs { typeo.Store } fails { typeo.Error, std.json.Bad } {
    let form = std.json.decode<ItemForm>(text)?
    Item.insert(.{ sku: form.sku.clone(), name: form.name.clone() }).run()?
}
```

**Do not send a full model to a user** if it has secret fields. Make a struct for the answer, or read a [part](read.md#some-fields).

**Put the owner in the filter.** An ID from a URL can be the ID of a different user: `find(f.id.eq(id).and(f.owner.eq(me)))`. A typed ID tells
the model, not who can read it.

**Give a limit of your own** if a user selects the size of a page: `.limit(std.num.min(size, 100))`.

**Do not show `Store { message }` to a user.** It has the text of MongoDB, which can contain values and the address of the server. The
text of `Invalid` has only the field and the rule.

**Rules do not apply to `.inc()`, `.push()` and `.add_to_set()`.** Put the limit in the filter. See [Write](write.md#change-a-number-safely).

**`text_search` and `contains` can be slow.** Do not let a user start many of them.

**Give the program only the access that it needs.** Use a MongoDB user with a password and the role `readWrite` for one database. Keep the URL out of your
code: read it with `std.sys.Env.var`.

## What was examined for version 0.9

All places where a value, a path or a text goes into a command. This found four problems, which 0.9 corrects: a document with a key such as
`$each` in `.push()` and `.add_to_set()`, a pattern in `.one_of()`, and a field in the place of a time zone in `.key_date()`. They were
possible only with a field of the type `bson.Value` or `bson.Document`, or with a time zone from a user.

The author of typeo did this review. It is not an independent audit.
