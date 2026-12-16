# Contributing

1. Fork the repository and create a branch.
2. Backend: `cd backend && pip install -e ".[dev]" && pytest`. Also run `ruff check .` and `mypy --strict droplet_api`.
3. Swift core: `cd Packages/DropletCore && swift test` (macOS).
4. Any change to validation rules must update `spec/vectors.json`, which both validators share.
5. Presets exist in `spec/presets` and `backend/droplet_api/data/presets` and must stay byte-identical.
6. Use Conventional Commit messages, for example `feat(api): add a node type`.
