# Translation
<!-- agent-hint
covers: translation methods, source and target defaults, routing, extras
source: ovos_plugin_linguonnx/translate.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, errors.md, deployment.md
-->

`ovos-translate-plugin-linguonnx` translates text.
This page shows how to call it and how it selects the models.

```python
from ovos_plugin_linguonnx import LinguONNXTranslatePlugin

translator = LinguONNXTranslatePlugin()
print(translator.translate("Good morning", target="gl", source="en"))
print(sorted(translator.supported_translations("en")))
```

## Methods

| Method or property | Result |
|---|---|
| `translate(text, target, source)` | The translated text |
| `supported_translations(source_lang)` | The targets that have a route from `source_lang` |
| `available_languages` | Each tag that a model on the router reads or writes |
| `translate_list(data, lang_tgt, lang_src)` | Translates each string of a list |
| `translate_dict(data, lang_tgt, lang_src)` | Translates each string value of a dictionary |

A tag in `available_languages` can have no route from your source.
Use `supported_translations()` to ask for one source.

The plugin builds the translator at the first use.
The last two methods come from OVOS Plugin Manager.
They change the data that you give them.
The package also exports the class as `LanguageTranslatorPlugin`.

## Source and target

A tag can have a region, such as `pt-PT` or `en-US`.

| Argument that you omit | Value that the plugin uses |
|---|---|
| `source` | `lang`, then `en` |
| `target` | `internal`, then `lang`, then `en` |

A request from a language into the same language raises `ValueError`.
With no `internal` and no arguments, the source and the target are the same, so give a `target`.

## Routes

`linguonnx` holds many models, not one large model.
By default, a request goes through one model, or through two models with a pivot language between them.
A larger `max_hops` allows more models.
With the `rules` extra, a word converter can run as an extra step that `max_hops` does not count.
[The routing page of `linguonnx`](https://github.com/TigreGotico/linguonnx/blob/dev/docs/routing.md) gives the rules.

The default selection holds the int8 models and excludes the non-commercial models.
It includes a model with a share-alike licence.
Check the licence of a model before you use its output.

## European Portuguese

The `rules` extra of `linguonnx` converts the output to European Portuguese for a `pt-PT` target.
It also serves a `pt-PT` to `pt-BR` request.

```bash
uv pip install --prerelease=allow "linguonnx[rules]"
```

Without the extra, a `pt-PT` target gets no converter, and `pt-PT` to `pt-BR` has no route.

## Long text

`linguonnx` translates one sentence at a time and joins the results.
When the output of a sentence reaches `max_new_tokens`, `linguonnx` tries the sentence again with a block on repeated phrases.
When the second output also reaches the limit, the call raises an error and returns no cut text.
When `no_repeat_ngram_size` is not `0`, there is no second try.
See [Errors](errors.md).

---
[← Prev](language-detection.md) · [Home](index.md) · [Next →](configuration.md)
