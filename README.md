# ovos-plugin-linguonnx
<!-- agent-hint
covers: what the two plugins do, install, the config block, one Python example
source: pyproject.toml, ovos_plugin_linguonnx/detect.py, ovos_plugin_linguonnx/translate.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) package detects the language of a text and translates text on your own machine.
It uses [`linguonnx`](https://github.com/TigreGotico/linguonnx), which runs the models on ONNX Runtime.
The models need no torch.

One package holds two plugins:

| Plugin id | Entry point group | Class |
|---|---|---|
| `ovos-lang-detect-plugin-linguonnx` | `opm.lang.detect` | `LinguONNXLangDetectPlugin` |
| `ovos-translate-plugin-linguonnx` | `opm.lang.translate` | `LinguONNXTranslatePlugin` |

## Install

```bash
uv pip install --prerelease=allow ovos-plugin-linguonnx
```

Every release of the package is a prerelease, so the command needs `--prerelease=allow`.
Run it in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

The models come from Hugging Face.
A plugin downloads a model at the first call that needs it, so that call needs the internet.

Some models need an extra of `linguonnx`.
The translator does not route through a model whose extra is missing.

```bash
uv pip install --prerelease=allow "linguonnx[distance,opennmt,indic,rules]"
```

| Extra | What it adds |
|---|---|
| `distance` | Pivot languages ranked by phonological distance |
| `opennmt` | The Proxecto Nós models |
| `indic` | The IndicTrans2 models |
| `rules` | The `pt-PT` and `pt-BR` word converters, and the Mirandese and Barranquenho translators |
| `fast-tokenizers` | The AfroLID detector and some translation models |

## Configuration

Put this in `mycroft.conf`:

```json
{
  "language": {
    "detection_module": "ovos-lang-detect-plugin-linguonnx",
    "translation_module": "ovos-translate-plugin-linguonnx",
    "ovos-lang-detect-plugin-linguonnx": {
      "collapse_varieties": true
    },
    "ovos-translate-plugin-linguonnx": {
      "max_concurrent_translations": 1
    }
  }
}
```

Every key is optional.
These are the keys that most users change:

| Key | Plugin | Default | Effect |
|---|---|---|---|
| `collapse_varieties` | detection | `true` | Reports `ar` for an Arabic variety, and `zh` with its script, such as `zh-Hani`, for a Chinese variety |
| `min_confidence` | detection | `0.0` | Below this score, `detect()` returns `lang` |
| `max_concurrent_translations` | translation | unset | How many translations run at the same time |
| `max_model_mb` | translation | `2048` | The size cap of one model on a route |
| `include_noncommercial` | translation | `false` | Adds the models with a non-commercial licence |

[`ovos-translate-server`](https://github.com/OpenVoiceOS/ovos-translate-server) reads other sections of `mycroft.conf`.
See [Docker](docs/docker.md#configuration).

## Example

```python
from ovos_plugin_linguonnx import (LinguONNXLangDetectPlugin,
                                   LinguONNXTranslatePlugin)

detector = LinguONNXLangDetectPlugin()
print(detector.detect("bom dia"))

translator = LinguONNXTranslatePlugin()
print(translator.translate("Good morning", target="gl", source="en"))
```

The first run downloads the models.

## Documentation

| Page | What you get there |
|---|---|
| [Language detection](docs/language-detection.md) | Detection keys, methods, models and language varieties |
| [Translation](docs/translation.md) | Translation methods, language tags and routes |
| [Configuration](docs/configuration.md) | Each translation key and the size cap |
| [Errors](docs/errors.md) | What each plugin raises |
| [Docker](docs/docker.md) | The server image |
| [Deployment](docs/deployment.md) | Memory, prefetch and checks for a server |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/linguonnx-plugins/) | These plugins inside OpenVoiceOS |

## Credits

- [linguonnx](https://github.com/TigreGotico/linguonnx) is the detection and translation engine.
- [OpenVoiceOS-Model-Exports/glotlid-onnx](https://huggingface.co/OpenVoiceOS-Model-Exports/glotlid-onnx) is the ONNX export of GlotLID, the default detection model.

## License

[Apache-2.0](LICENSE)
