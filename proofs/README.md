# Milestone 0

These programs answer the open questions in the architecture document. They use Blood 0.0.25,
bson.blood 0.1.3 and mongo.blood 0.2.2. Run them with `blood test`. They need no MongoDB server.

| Question | Answer | Proof |
|---|---|---|
| Can typeo implement `bson.Decode` for the struct of a user? | Yes | `user/questions_tests.blood`, test 1 |
| Does `typeo.Id<Item>` compile as a field of `Item`? | Yes | test 2 |
| Can an attribute have a number, such as `min: 0`? | Yes | test 3 |
| Can a derive call the check of a refined type? | Yes, for a named type | test 4 |
| Do the driver functions fit each `typeo.Store` operation? | Yes | `driver/question_tests.blood` |

## What the proofs found

- A refined type needs a name: `type Stock = i64 where self >= 0`. Blood 0.0.25 refuses
  `stock: i64 where self >= 0` in a struct.
- The driver does not export its ID generator. The live layer keeps its own
  `bson.ObjectIdGenerator`, so `provide` can fail if the system has no random bytes.
- `Client.database` and `Session.database` return the same type. One live layer over a
  `mongo.Database` works outside and inside a transaction, with no transaction ID in the commands.
- A driver cursor borrows its collection, so give the collection a name before you call `find`.

`driver/` uses `mongo.Fake`. It shows that the calls fit, not that a real server accepts them.
