# Translation configuration
<!-- agent-hint
covers: each translation key, its default and the size cap
source: ovos_plugin_linguonnx/translate.py
generated: no
verify: python3 docs/check_examples.py
see: translation.md, deployment.md
-->

This page lists each key of `ovos-translate-plugin-linguonnx`.
The plugin passes a key to `linguonnx` only when you set it.

```json
{
  "language": {
    "translation_module": "ovos-translate-plugin-linguonnx",
    "ovos-translate-plugin-linguonnx": {
      "prefer": "dedicated",
      "num_beams": 1
    }
  }
}
```

Omit a key to get its default.
`null` is a value, not an omission.
For example, `"max_model_mb": null` removes the size cap.

## Keys

The defaults come from `load_translator` and `GenerationConfig` in `linguonnx`.
`lang` and `internal` belong to the plugin.

| Key | Default | Effect |
|---|---|---|
| `lang` | `en` | The source when a call gives none. OVOS Plugin Manager fills it from the top-level `lang` |
| `internal` | unset | The target when a call gives none |
| `models` | unset | A list of model ids. The router uses only these, and the selection filters do not apply |
| `model` | unset | One model id. It joins `models`. Alone, the router uses only this model |
| `prefer` | `"fewest_hops"` | `"dedicated"` prefers a model of one language pair, also when that adds a hop |
| `max_hops` | `2` | The most translation models on one route. `1` allows no pivot language. A word converter of the `rules` extra does not count |
| `pivot_ranking` | `"auto"` | `"phonological"` needs `linguonnx[distance]`. `"table"` uses a fixed table. `"auto"` selects one |
| `pivot_preference` | `es, en, fr, de, ru, zh, ar` | The pivot languages, in order of preference. Give a list |
| `max_routes` | `10` | No effect on the plugin. `linguonnx` marks this key as deprecated |
| `include_noncommercial` | `false` | Adds the models with a non-commercial licence, such as NLLB-200 |
| `precision` | `"int8"` | `"fp32"` selects the full models. `null` allows the two |
| `exclude_flagged` | `false` | Removes each model that the `linguonnx` quality check flags |
| `min_chrf` | unset | Removes each model with a measured chrF below this value |
| `max_model_mb` | `2048` | The size cap of one model, in MB. See [Size cap](#size-cap) |
| `oversize_fallback` | see [Size cap](#size-cap) | Allows a larger model when no route without a quality flag is under the cap |
| `count_cached_as_free` | the opposite of `oversize_fallback` | A model in the cache passes the cap |
| `model_cache_size` | `4` | How many loaded models stay in memory |
| `max_loaded_mb` | unset | The size budget of the loaded models, in MB |
| `max_concurrent_translations` | unset | How many translations run at the same time |
| `fetch_on_demand` | `true` | `false` routes only through the models in the cache |
| `providers` | unset | ONNX Runtime execution providers. When unset, `linguonnx` reads `LINGUONNX_ONNX_PROVIDERS` |
| `threads` | unset | ONNX Runtime threads of each session. `0` lets ONNX Runtime select |
| `num_beams` | `4` | The beam width. `1` is greedy decoding |
| `max_new_tokens` | `128` | The most output tokens of one sentence on one hop |
| `length_penalty` | `1.0` | The length term of the beam score |
| `no_repeat_ngram_size` | `0` | Blocks a repeated n-gram of this size. `0` blocks nothing |
| `generation` | unset | A mapping of the four keys above this one |

`threads` must be an integer of zero or more, or the plugin raises `ValueError`.
It needs `linguonnx` 1.4.0a1 or a later release, and the plugin ignores it with an older one.

You can set the four decode keys alone or in `generation`.
A key outside the mapping wins over the same key inside it.
An unknown key in `generation` raises `ValueError`.

## Size cap

`linguonnx` does not route through a model larger than the cap.
With no cap of your own, the cap is 2048 MB and `oversize_fallback` is on.
A pair that no smaller model serves then gets the smallest larger model that does.
`LINGUONNX_MAX_DOWNLOAD_MB` lowers the default cap when it is below 2048.

The `linguonnx` quality check can flag each route under the cap.
With `oversize_fallback` on, the pair then gets the smallest larger model that gives a route with no flag.
If no larger model gives such a route, the pair keeps a flagged route.

A cap that you set, in `max_model_mb` or in `LINGUONNX_MAX_MODEL_MB`, is strict.
A language that only a larger model covers then has no route.
A larger model that is in the cache still passes the cap, unless `count_cached_as_free` is `false`.
Set `oversize_fallback` to keep that language:

```json
{
  "language": {
    "translation_module": "ovos-translate-plugin-linguonnx",
    "ovos-translate-plugin-linguonnx": {
      "max_model_mb": 500,
      "oversize_fallback": true
    }
  }
}
```

`LINGUONNX_MAX_DOWNLOAD_MB` also limits the fallback for a model that is not in the cache.
Its default is 8192.
Do not set it near your cap, because the fallback then has no larger model to use.

When you set `models` or `model`, and set no cap and neither variable, the size cap and the download limit do not apply.

More about the cap:

- [Size budget](https://github.com/TigreGotico/linguonnx/blob/dev/docs/routing.md#size-budget)
- [What a budget costs in coverage](https://github.com/TigreGotico/linguonnx/blob/dev/docs/routing.md#what-a-budget-costs-in-coverage)
- [Routing depends on the cache](https://github.com/TigreGotico/linguonnx/blob/dev/docs/routing.md#routing-is-cache-dependent)

---
[← Prev](translation.md) · [Home](index.md) · [Next →](errors.md)
