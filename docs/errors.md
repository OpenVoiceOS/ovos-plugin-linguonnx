# Errors
<!-- agent-hint
covers: what translate() and detect() raise, and the HTTP status of the server
source: ovos_plugin_linguonnx/translate.py, ovos_plugin_linguonnx/detect.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, deployment.md
-->

This page tells you what the two plugins raise.
A caller can handle the errors with `ValueError` and `RuntimeError`, without an import of `linguonnx`.

```python
from ovos_plugin_linguonnx import LinguONNXTranslatePlugin

translator = LinguONNXTranslatePlugin()
try:
    print(translator.translate("Good morning", target="en", source="en"))
except ValueError as error:
    print(error)
except RuntimeError as error:
    print(error)
```

## Translation

| You get | Cause |
|---|---|
| `ValueError` | No route for the pair. The message can name the limit, the filter or the missing extra that blocks it |
| `ValueError` | The source and the target are the same language |
| `ValueError` | A sentence is longer than the input limit of the model |
| `ValueError` | A bad config value, such as an unknown model id |
| `RuntimeError` | The route needs a download larger than `LINGUONNX_MAX_DOWNLOAD_MB` |
| `RuntimeError` | A model gives no output, or its output reaches `max_new_tokens` on the last try. See [Long text](translation.md#long-text) |

The plugin turns the `NoRouteError` of `linguonnx` into `ValueError`, and `DownloadTooLargeError` into `RuntimeError`.
The other error classes of `linguonnx` are subclasses of these two types, and they pass through.
A failed download raises the error of the Hugging Face library.

The highest input limit of a model is 1024 tokens, and `LINGUONNX_MAX_ENCODER_TOKENS` changes it.
Some models have a lower limit.

A download error occurs when a route selects a large model that is not in the cache.
This can happen when `max_model_mb` is `null` or larger than the download limit.
[Prefetch](deployment.md#prefetch) the model, or raise the limit.

## Detection

| You get | Cause |
|---|---|
| `ValueError` | The text has no visible character |
| `ValueError` | The text is longer than 10000 characters. `LINGUONNX_MAX_DETECT_CHARS` changes this limit |
| `ValueError` | The text has more than 1024 words. `LINGUONNX_MAX_LINE_TOKENS` changes this limit |

## HTTP status

`ovos-translate-server` turns `ValueError` into status 400 and `RuntimeError` into status 503.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](docker.md)
