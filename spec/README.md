# Widget spec v1

A widget is a JSON document, never code. A validator accepts only the allow-listed node types, colors, symbols, actions and bindings below. Unknown keys anywhere are errors.

- Top level: `schema` (1), `name` (up to 40 characters), `family` (small, medium, large), `background` (color), `root` (node).
- Nodes: `text`, `ring`, `bar`, `icon`, `vstack`, `hstack`, `spacer`, `button`.
- Colors: tokens (primary, secondary, accent, water, success, warning, background, surface, track) or `#RRGGBB`.
- Text bindings: `{{intake}}`, `{{goal}}`, `{{remaining}}`, `{{percent}}`, `{{streak}}`, `{{glasses}}`.
- Button actions: `log_small`, `log_glass`, `log_large`, `undo`.
- Limits: depth at most 4, at most 24 nodes, at most 20 errors reported.
- Error codes: E_SCHEMA_VERSION, E_UNKNOWN_KEY, E_UNKNOWN_TYPE, E_DEPTH, E_COUNT, E_BINDING, E_TEXT_LENGTH, E_COLOR, E_SYMBOL, E_ACTION, E_FAMILY, E_REQUIRED, E_TYPE, E_RANGE.

The JSON Schema in `schema.json` is an initial draft that covers structure and enumerations. Depth, node count and binding checks need the code validator.
