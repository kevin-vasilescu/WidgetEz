# WidgetEz

A macOS water tracker with menu bar logging, an interactive widget, and a Claude-powered widget creator that produces safe, validated widget specs.

> **Responsible use.** WidgetEz is a habit tracker, not medical advice. The default daily goal formula is an illustrative convention. If you have kidney or heart conditions, are pregnant, or have medical fluid restrictions, follow your clinician's guidance. The app never encourages drinking beyond the goal and stops reminders once the goal is met.

## Status

Early stage. What exists today:

- The widget spec contract: [schema](spec/schema.json), six [presets](spec/presets), and 39 shared [validation vectors](spec/vectors.json).
- A Python backend in [backend/](backend): spec validator, hydration math and formatting, text bindings, a deterministic mock provider, a rate limiter, a FastAPI app and a CLI (`droplet-api validate`, `serve`).
- Hand-calculated [hydration vectors](spec/hydration_vectors.json) and [formula docs](docs/formulas.md).

What does not exist yet: the Swift package, the macOS app, the widget extension, the Claude provider, the SVG preview renderer and gallery. The Python tests that do not need FastAPI pass locally (95 tests); the HTTP tests and the CI workflow have not been run yet.

## What it is

WidgetEz lets you log water from the menu bar and from an interactive macOS widget. A planned widget creator turns a text prompt into a widget layout using Claude. The layout is a JSON spec checked against an allow-list, so generated output is data, never code.

## Why widgets are specs, not code

WidgetKit cannot run generated code. An allow-listed JSON spec is safe to accept from an AI model, easy to diff, and easy to validate before it is ever rendered.

## Try the backend

```sh
cd backend
pip install -e ".[dev]"
droplet-api validate ../spec/presets/classic-ring.json
droplet-api serve   # http://127.0.0.1:8787, mock provider
pytest
```

Endpoints: `GET /healthz`, `POST /v1/widgets/validate`, `POST /v1/widgets/generate`. Requests are limited to 20 per minute per client. Prompts are not logged or stored.

## How the goal is computed

See [docs/formulas.md](docs/formulas.md). In short: `weightKg x 35 + activityMinutes x 12`, rounded up to the next 50 ml, clamped to 1000-6000 ml, unless you set an override.

## Widget spec

See [spec/README.md](spec/README.md). The JSON Schema covers structure; depth, node count and binding checks live in the code validator.

## Privacy

Planned design: tracking data stays on your Mac in the shared App Group container. The only network call is the optional widget generation request, which would send your prompt text to Anthropic once the Claude provider exists. No analytics. See [SECURITY.md](SECURITY.md).

## Roadmap

Swift package and macOS app, widget extension, Claude provider with a repair attempt, SVG preview gallery, iCloud sync, iOS companion, HealthKit export, per-day goal history.

## License

MIT, see [LICENSE](LICENSE).
