# Work on typeo

You need Blood 0.0.26, Python 3 and Docker. Before a pull request, run:

```sh
blood check && blood lint && blood test --skip-tag live
python3 build_errors/run.py             # wrong programs must not compile
python3 scripts/reference.py            # write docs/reference.md again, after a change of a comment
scripts/live.sh                         # the live tests and the documentation, on MongoDB in Docker
```

- Add a test for each change. If a wrong program must stop the build, add it to `build_errors/cases/`.
- Do not break a program that uses typeo: see [the promise](docs/upgrade.md#the-promise).
- Add a line to `CHANGELOG.md` if a user can see the change.
- `scripts/speed.sh` compares the speed with the plain driver. Use it after a change of a read or a write.
- `MONGO_VERSION=8 scripts/live.sh` uses a different version of MongoDB.

## Make a release

1. Set the same `version` in `typeo/package.blood` and `typeo_mongo/package.blood`, and the same tag in the
   documentation. `scripts/docs.py` checks that they agree.
2. Write the date in `CHANGELOG.md`, and merge.
3. Tag the commit: `git tag v0.1.0 && git push origin v0.1.0`. Blood has no registry, so the tag is the release. Never
   move a tag: the lock files of users contain its commit.
