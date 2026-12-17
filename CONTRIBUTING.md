# Contributing to LLM Llamas

Start from an up-to-date `main` and make a branch for your change. For example, use `feat/event-adapter` if you're working on the log adapter. Keep each PR focused so a teammate can review it in one sitting.

Keep commit messages short. These are examples of the format we use.

- `feat: add session event schema`
- `fix: handle missing agent ids`
- `docs: clarify Windows setup`

Before you open a PR, run the [checks in the README](README.md#before-opening-a-pr) for the part you touched. If you change a dependency, include the updated lockfile in the same PR.

Open your PR against `main`. Give the reviewer a quick summary, link the issue if there is one, and say what you tested. If the dashboard looks different, add a screenshot. Ask a teammate to review, address their feedback, and check that CI passes before merging.

Use made-up data or sanitized fixtures for tests and examples. Keep local environments, credentials, downloaded model weights, and raw experiment logs out of Git.
