# Build errors

Each file in `cases/` is a small wrong program. Its first line is a part of the expected message.
`python3 build_errors/run.py` checks all of them in one `blood check`. Use `-v` to print the messages.

`correct.blood` and `models.blood` must compile. They show that the wrong programs fail for the
correct reason.

Blood 0.0.26 finds a filter of the wrong model at the correct location. But if the filter is
written directly in the call, the message is only `type_mismatch`, without the two types.
