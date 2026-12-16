# WidgetEz

A macOS water tracker with menu bar logging, an interactive widget, and a Claude-powered widget creator that produces safe, validated widget specs.

> **Responsible use.** WidgetEz is a habit tracker, not medical advice. The default daily goal formula is an illustrative convention. If you have kidney or heart conditions, are pregnant, or have medical fluid restrictions, follow your clinician's guidance. The app never encourages drinking beyond the goal and stops reminders once the goal is met.

## Status

Early stage. What exists today:

- The widget spec contract: [schema](spec/schema.json), six [presets](spec/presets), and 39 shared [validation vectors](spec/vectors.json).
- A Python backend in [backend/](backend): validator, hydration math, bindings, mock provider, a Claude provider with one repair attempt, rate limiter, FastAPI app and CLI.
- The Swift package [DropletCore](Packages/DropletCore): goal and unit math, formatting, day keys, streaks and reminder pacing, with XCTest tests. It has not been compiled yet; CI is its first build.
- [tools/independent_check.py](tools/independent_check.py) recomputes the worked examples without importing the package. It reported no mismatches.

Not built yet: the macOS app, widget extension, Widget Studio, the SVG preview renderer and gallery, the file store and the Swift spec validator. The Claude provider has only been tested against a fake transport, never against the live API.

## What it is

WidgetEz lets you log water from the menu bar and from an interactive macOS widget. A widget creator turns a text prompt into a widget layout using Claude. The layout is a JSON spec checked against an allow-list, so generated output is data, never code.

## Why widgets are specs, not code

WidgetKit cannot run generated code. An allow-listed JSON spec is safe to accept from an AI model, easy to diff, and easy to validate before it is ever rendered.

## Try the backend

```sh
cd backend
pip install -e ".[dev]"
droplet-api validate ../spec/presets/classic-ring.json
droplet-api serve --provider mock    # http://127.0.0.1:8787
ANTHROPIC_API_KEY=... droplet-api serve --provider claude
pytest
```

Endpoints: `GET /healthz`, `POST /v1/widgets/validate`, `POST /v1/widgets/generate`. Requests are limited to 20 per minute per client. Prompts and specs are never logged or stored. With the Claude provider, the prompt text is sent to Anthropic.

## How the goal is computed

See [docs/formulas.md](docs/formulas.md): `weightKg x 35 + activityMinutes x 12`, rounded up to the next 50 ml, clamped to 1000-6000 ml, unless you set an override.

## More

- [Architecture](docs/architecture.md) and [decisions](docs/decisions.md)
- [Widget spec](spec/README.md)
- [Security and responsible use](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

## Roadmap

macOS app and widget extension, Widget Studio, SVG preview gallery, iCloud sync, iOS companion, HealthKit export, per-day goal history.

## License

MIT, see [LICENSE](LICENSE).
