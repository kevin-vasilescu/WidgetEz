# Architecture

```mermaid
flowchart LR
    App[Droplet menu bar app] --> Store[(App Group store)]
    Widget[Widget extension] --> Store
    App --> Core[DropletCore]
    Widget --> Core
    Studio[Widget Studio] -->|prompt| API[droplet-api]
    API --> Provider{provider}
    Provider --> Mock[mock presets]
    Provider --> Claude[Claude Messages API]
    API -->|validated spec| Studio
```

Status: `DropletCore` (Swift), the spec contract and the backend exist in this repository. The app, the widget extension and Widget Studio are planned.

## Flow of a generated widget

1. The user sends a prompt to `POST /v1/widgets/generate`.
2. The provider returns a candidate spec. For Claude this is the input of a forced `emit_widget_spec` tool call.
3. The Python validator checks the spec. On errors, one repair attempt sends the error list back to the provider.
4. Only a valid spec is returned with status 200. Otherwise the API returns 422 with the errors.

The spec is data. Nothing generated is ever executed.
