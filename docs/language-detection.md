# Language detection
<!-- agent-hint
covers: detection plugin keys and defaults, methods, models, variety collapse
source: ovos_plugin_linguonnx/detect.py, ovos_plugin_linguonnx/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: errors.md, translation.md
-->

`ovos-lang-detect-plugin-linguonnx` finds the language of a text.
This page gives its keys, its methods and its models.

```python
from ovos_plugin_linguonnx import LinguONNXLangDetectPlugin

detector = LinguONNXLangDetectPlugin({"collapse_varieties": False})
print(detector.detect("bom dia"))
print(detector.detect_probs("bom dia"))
```

## Configuration

```json
{
  "language": {
    "detection_module": "ovos-lang-detect-plugin-linguonnx",
    "ovos-lang-detect-plugin-linguonnx": {
      "model": "glotlid-int8",
      "collapse_varieties": true,
      "min_confidence": 0.0
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `model` | `"glotlid-int8"` | The `linguonnx` detection model |
| `collapse_varieties` | `true` | `detect()` reports the macrolanguage of a variety |
| `min_confidence` | `0.0` | Below this score, `detect()` returns `lang` |
| `lang` | `"en-US"` | The tag that `detect()` returns below `min_confidence` |

OVOS Plugin Manager fills `lang` from the top-level `lang` of `mycroft.conf`.

## Methods

| Method or property | Result |
|---|---|
| `detect(text)` | One language tag. It obeys `collapse_varieties` and `min_confidence` |
| `detect_probs(text)` | Up to five tags with their probabilities. The two keys do not change this result |
| `available_languages` | The tags of the model. This property loads the model |

The plugin loads the model at the first use of one of these.
The package also exports the class as `LanguageDetectorPlugin`.

## Models

`glotlid-int8` is the default.
The `linguonnx` registry gives it 425 MB.
`glotlid` is the fp32 export of the same model, at 1681 MB.

`linguonnx` has other detection models, and some have other licences.
Read [the model list](https://github.com/TigreGotico/linguonnx/blob/dev/docs/detect.md) before you change `model`.

## Language varieties

The default model labels single language varieties, such as South Levantine Arabic (`ajp`).
OpenVoiceOS compares a detected tag with the languages that you enabled.
A variety tag can fail that comparison, so the plugin reports the macrolanguage by default.

| `collapse_varieties` | South Levantine Arabic | Cantonese |
|---|---|---|
| `true` | `ar` | `zh-Hani` |
| `false` | `apc` | `yue-Hani` |

The model label `ajp` becomes `apc`, because the language subtag registry replaces `ajp` with `apc`.

Set `false` when your code reads the variety, for example to log it or to route on it.
Some labels give the macrolanguage with each setting.
`arb` gives `ar`, and `cmn` gives `zh` with its script, such as `zh-Hani`.

---
[← Prev](index.md) · [Home](index.md) · [Next →](translation.md)
