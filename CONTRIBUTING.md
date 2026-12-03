# Contributing

## Workflow
- One GitHub issue per task, with an owner and a "done when" line.
- Never commit directly to `main`. Work on a branch named `feature/<task>`.
- Keep PRs small. Someone else reviews, and nobody merges their own PR.
- Record decisions in an issue or the README, not just in chat.

## Code
- Reusable logic goes in `src/`. Notebooks (in `notebooks/`) are for exploring and presenting results.
- Notebooks import from `src/`. Don't copy-paste code between them.
- Before committing a notebook: restart kernel, run all cells, strip outputs (`nbstripout`).

## Data and secrets
- Never commit raw data, API keys or `.env` files.
- Get data with the download script or the README instructions.