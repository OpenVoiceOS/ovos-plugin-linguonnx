# AGENTS.md

`ovos-plugin-linguonnx` holds two OpenVoiceOS plugins on `linguonnx`: language detection and translation.

## Map

| Path | Content |
|---|---|
| `ovos_plugin_linguonnx/__init__.py` | Exports and the class aliases |
| `ovos_plugin_linguonnx/detect.py` | `LinguONNXLangDetectPlugin` |
| `ovos_plugin_linguonnx/translate.py` | `LinguONNXTranslatePlugin` and the keys that it passes to `linguonnx` |
| `ovos_plugin_linguonnx/version.py` | Version block. The release automation writes it, so do not edit it |
| `pyproject.toml` | Dependencies and the two entry points |
| `Dockerfile` | Server image with `ovos-translate-server` |
| `test/` | Unit tests with a mock `linguonnx`, and one `network` test |
| `docs/` | User pages. `docs/check_examples.py` compares them with the source |

## Commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test                       # .github/workflows/build-tests.yml
uvx ruff check .                            # .github/workflows/lint.yml
python3 docs/check_examples.py              # no workflow runs it
```

The network test downloads a model.
`.github/workflows/network-tests.yml` runs it each week:

```bash
uv pip install --python .venv/bin/python --prerelease=allow -e ".[network]"
.venv/bin/pytest test -m network
```

The other checks on a pull request are `opm-check.yml`, `license_check.yml`, `pip_audit.yml`, `repo-health.yml` and `release-preview.yml`.
`docker.yml` builds the image when a pull request changes `Dockerfile`, `.dockerignore`, `pyproject.toml` or the workflow file.
`conventional-label.yml` sets the labels.

## Rules that the tests enforce

Config:

- The translator passes each parameter of `load_translator` that `linguonnx` accepts.
- A key that the config does not set does not reach `linguonnx`. `linguonnx` owns the defaults.
- The OVOS factory reads the plugin section under `language`.

Behaviour:

- A plugin loads no model when you construct it.
- A `generation` that is not a mapping, an unknown key in it, or a bad `threads` value raises `ValueError` at construction.
- `translate()` raises `ValueError` for no route and `RuntimeError` for a refused download.

## Traps

- `ovos-translate-server` reads `translation` and `language_detection`, not `language`.
- Read the parameters and defaults in the `linguonnx` source before you change a docs table.
