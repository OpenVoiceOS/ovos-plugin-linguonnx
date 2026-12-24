# Docker
<!-- agent-hint
covers: the server image, its routes, its config sections and its cache
source: Dockerfile, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: deployment.md, configuration.md
-->

The repository has a `Dockerfile` for a server with both plugins.
The server is [`ovos-translate-server`](https://github.com/OpenVoiceOS/ovos-translate-server), on port `9686`.

## Start the server

```bash
docker run -p 9686:9686 -v linguonnx-cache:/home/ovos/.cache \
    ghcr.io/openvoiceos/ovos-plugin-linguonnx:dev
```

```bash
curl http://localhost:9686/status
curl http://localhost:9686/translate/en/gl/hello%20world
curl http://localhost:9686/detect/bom%20dia
```

| Route | Result |
|---|---|
| `/status` | The plugin id and its languages |
| `/detect/{text}` | The language of the text |
| `/classify/{text}` | Tags with probabilities |
| `/translate/{target}/{text}` | A translation. The detector finds the source |
| `/translate/{source}/{target}/{text}` | A translation |

The server starts with `--mcp`, so it also mounts an MCP endpoint at `/mcp`.

## Image content

- The plugin, from the source tree of the build.
- `ovos-translate-server[mcp]>=0.10.0a1`.
- `linguonnx[distance,opennmt,indic]>=0.12.0a1`.
- A user `ovos` with uid `1000`.

The image has no `rules` extra and no `fast-tokenizers` extra of `linguonnx`.

## Configuration

The server reads the `translation` and `language_detection` sections of `mycroft.conf`.
It also reads a top-level section with the plugin id.
It does not read the `language` section that OpenVoiceOS uses.

```json
{
  "translation": {
    "ovos-translate-plugin-linguonnx": {
      "max_concurrent_translations": 1
    }
  },
  "language_detection": {
    "ovos-lang-detect-plugin-linguonnx": {
      "collapse_varieties": true
    }
  }
}
```

Mount the file into the container:

```yaml
volumes:
  - ./mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro
```

## Model cache

The image holds no model.
The server downloads a model at the first request that needs it.
Mount a volume on the whole cache directory:

```yaml
volumes:
  - linguonnx-cache:/home/ovos/.cache
```

This directory holds the Hugging Face cache and the `linguonnx` cache.
A host directory that you bind to it must be writable for uid `1000`.

To limit the ONNX Runtime threads of translation, set the `threads` key.

## Build

```bash
docker build -t ovos-plugin-linguonnx .
```

The `docker` workflow publishes the `dev` tag at each push to `dev`.

---
[← Prev](errors.md) · [Home](index.md) · [Next →](deployment.md)
