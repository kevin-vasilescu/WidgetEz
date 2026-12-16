# Decisions

Each entry lists the context, the decision and the consequence.

## Repository name

Context: the brief named the project droplet-studio; the product name is WidgetEz. Decision: the repository is `WidgetEz`; the Swift package, Python package and CLI keep the names DropletCore, droplet_api and droplet-api. Consequence: names differ between product and code until a rename is worth the churn.

## Push through the GitHub connector

Context: the work was done without a local shell on the user's machine, so files were pushed as commits through the GitHub API, not with `git push`. Decision: group files into logical commits. Consequence: history is not the planned 16 to 20 commits, and nothing could be force-pushed or verified by a local `git status`.

## Swift not compiled

Context: no Swift toolchain was available. Decision: write the DropletCore package and tests, and rely on the `core` CI job on macos-latest as the first compiler. Consequence: the Swift code may need fixes after the first CI run.

## Claude tool input schema

Context: the brief asks for the tool input schema to be the full spec schema. Decision: the tool declares a bare object schema and the system prompt lists the allow-lists and limits; the Python validator is the authority and one repair attempt feeds errors back. Consequence: the model gets weaker structural hints than a full schema would give. Embedding the schema is a follow-up.

## Default model name

Context: the brief specifies `claude-sonnet-5-5` as the default. Decision: it is a single constant in `droplet_api/claude.py`, overridable with `DROPLET_MODEL`. Consequence: it was not verified against the live API; a wrong name fails with a provider error.

## Mock provider and family

Context: presets have a fixed family. Decision: the mock returns the preset's own family and ignores the requested one. Consequence: asking for a medium widget with a number prompt returns a small widget.

## Worked examples

Context: examples were hand-calculated. Decision: `tools/independent_check.py` recomputes them with exact fractions and zoneinfo, without importing the package. Result: no mismatches, including the DST day keys, the Kolkata cases and every reminder time.
