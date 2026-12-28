# Upgrade

Change the tag of `typeo` and `typeo.mongo` to the same new version, and run `blood pkg lock`. Then run `blood check`: if a change is
important for your program, the build stops at the correct place.

## The promise

From version 0.9 on, a new version does not break a program that uses typeo as this documentation shows. Version 2.0 is the first one
that can. This is for the names, their parameters, their results, the errors, and the form of the documents in MongoDB.

These are not in the promise:

- Items that have "Not for direct use" in the [reference](reference.md), and names with `derived` or `internal`. Only generated code uses them.
- The operations of `typeo.Store`, and the fields of its commands. This is important only if you write your own layer.
- The exact BSON of a command, which a test can see with `typeo.Recorder`. The meaning stays the same.
- The text of a message, such as `problem` in `BadDocument`.
- New names. A new version can add functions, fields with a default, and new kinds of `typeo.Error`. So put an arm for all other errors in a
  `catch` or a `match`: `e => ..`.
- A change that a security problem makes necessary. The changelog tells you.

**Blood and the driver are before version 1.0, and can change.** typeo is made for one version of Blood. If a new Blood breaks
programs, a new version of typeo supports it, and your own code can need changes too.

## From 0.9 to 1.0

No change.

## From 0.7 to 0.9

- `typeo.Id.from_raw(x)` is now `typeo.Id.of(x)`, as `typeo.Key.of(x)`.
- If a test compares the BSON of `.push()` or `.add_to_set()`, it is now `{"$push":{"tags":{"$each":["a"]}}}`.

## From 0.6 to 0.7

- `typeo.mongo.Live(db)` fails with `typeo.Error`. Remove `typeo.StoreError` from `fails { .. }` and from each `catch`.

## From 0.4 to 0.6

- No change, if you use `@derive` and do not write your own layer.

## From 0.3 to 0.4

- In a part, write `@typeo.Model(id)` in place of `@typeo.Part(id)`.

For older versions, see the [changelog](../CHANGELOG.md).
