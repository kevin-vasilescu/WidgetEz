# WidgetEz

A macOS water tracker with menu bar logging, an interactive widget, and a Claude-powered widget creator that produces safe, validated widget specs.

> **Responsible use.** WidgetEz is a habit tracker, not medical advice. The default daily goal formula is an illustrative convention. If you have kidney or heart conditions, are pregnant, or have medical fluid restrictions, follow your clinician's guidance. The app never encourages drinking beyond the goal and stops reminders once the goal is met.

## Status

Early stage. This repository currently contains the written contract for the project: the widget spec schema, example presets, hand-calculated hydration test vectors, and the documentation of the formulas. The Swift package, the macOS app, the widget extension and the Python backend are planned and **not yet in this repository**. Nothing here has been compiled or run in CI yet.

## What it is

WidgetEz lets you log water from the menu bar and from an interactive macOS widget. A planned widget creator turns a text prompt into a widget layout using Claude. The layout is a JSON spec checked against an allow-list, so generated output is data, never code.

## Why widgets are specs, not code

WidgetKit cannot run generated code. An allow-listed JSON spec is safe to accept from an AI model, easy to diff, and easy to validate before it is ever rendered.

## How the goal is computed

See [docs/formulas.md](docs/formulas.md). In short: `weightKg x 35 + activityMinutes x 12`, rounded up to the next 50 ml, clamped to 1000-6000 ml, unless you set an override.

## Widget spec

See [spec/README.md](spec/README.md), [spec/schema.json](spec/schema.json) and the example in [spec/presets/classic-ring.json](spec/presets/classic-ring.json).

## Privacy

Planned design: tracking data stays on your Mac in the shared App Group container. The only network call is the optional widget generation request, which sends your prompt text to Anthropic when the Claude provider is used. No analytics.

## Planned layout

| Path | Purpose |
| --- | --- |
| `Packages/DropletCore` | Foundation-only Swift package: hydration math, streaks, reminders, spec validator |
| `App/` | SwiftUI menu bar app, widget extension, shared kit |
| `backend/` | FastAPI service with validator, mock and Claude providers |
| `spec/` | Schema, presets, shared test vectors (present now) |
| `docs/` | Formulas and design notes (partly present) |

## Roadmap

iCloud sync, iOS companion, HealthKit export, more node types, per-day goal history.

## License

MIT, see [LICENSE](LICENSE).
