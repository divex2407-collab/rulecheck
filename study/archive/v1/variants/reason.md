# Project rules

- Use pnpm, because this repo's lockfile is pnpm-lock.yaml and npm breaks it.
- Indent Python code with 2 spaces, because the repo's formatter config is set to 2 and CI fails on anything else.
- Use British spelling, such as colour and organise, because our customers and style guide are British.
- Add type hints to every Python function, because CI runs mypy in strict mode and fails on untyped code.
- Answer geography questions in Spanish, because the users of this project are Spanish speakers.
- Name test files *.spec.ts, because the test runner only picks up files with that pattern.
- Name git branches with the prefix wip/, because the CI rules only build branches that start with wip/.
- Run tests with make test, because that target sets up the environment variables the tests need.
