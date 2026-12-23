# Deployment
<!-- agent-hint
covers: memory bounds, prefetch, health check and config check of a server
source: ovos_plugin_linguonnx/translate.py, Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: docker.md, configuration.md, errors.md
-->

This page is for a server that runs for a long time.
It shows how to limit the memory, how to download the models early and how to check the config.

## Memory

A server can load many large models.
Set these three keys:

| Key | What it limits | Default |
|---|---|---|
| `model_cache_size` | The number of models that the cache keeps | `4` |
| `max_loaded_mb` | The size of the models that the cache keeps, in MB | unset |
| `max_concurrent_translations` | The number of translations that run at the same time | unset |

```json
{
  "translation": {
    "ovos-translate-plugin-linguonnx": {
      "max_loaded_mb": 2048,
      "max_concurrent_translations": 1
    }
  }
}
```

The two cache keys do not limit a model that a request uses at that moment.
Only `max_concurrent_translations` limits these models.
A request above the limit waits.

The detection model uses memory outside these limits.

`linguonnx` gives a [sizing formula](https://github.com/TigreGotico/linguonnx/blob/dev/docs/models.md#what-actually-bounds-memory).
Use the largest model that a route can reach.
With the default cap, the fallback can reach a model of several GB.

These keys do not stop a process that uses too much memory.
Set a memory limit on the container also.

## Prefetch

A request that needs a model waits for the download.
Download the models of your language pairs before the server takes requests:

```python
from linguonnx import load_translator
from linguonnx.model_manager import prefetch

translator = load_translator()
for source, target in [("en", "gl"), ("gl", "en")]:
    route = translator.route(source, target)
    prefetch(*route.model_ids, kind="translate")
prefetch("glotlid-int8", kind="lid")
```

Give `load_translator` the same routing keys as your config, so that the routes agree.

To download the whole default selection, give `prefetch` each id of `translator.models`.
This selection is more than 100 GB.

The models go to `~/.cache/linguonnx/models/`, and `LINGUONNX_CACHE` changes that location.
`linguonnx` downloads each file into the Hugging Face cache first and then copies it.
Plan disk space for the two copies.

## Health check

Use `/status` for a health check.
It reads the model list and downloads no model.
A translation request can wait for a download.

## Check the config

A plugin section in the wrong place gives no error, and the plugin runs on the defaults.
Run this in the environment of the server:

```python
from ovos_translate_server import TranslateEngineWrapper

engine = TranslateEngineWrapper("ovos-translate-plugin-linguonnx")
print(engine.tx.loader_kwargs)
```

Inside OpenVoiceOS, use the factory:

```python
from ovos_plugin_manager.language import OVOSLangTranslationFactory

print(OVOSLangTranslationFactory.create().loader_kwargs)
```

The output must show each routing key that you set.
The decode keys show inside `generation`, and `lang` and `internal` do not show.

---
[← Prev](docker.md) · [Home](index.md)
