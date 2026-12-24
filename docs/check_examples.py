#!/usr/bin/env python3
"""Compare the tables and JSON blocks of the pages with the source files.

Reads the sources as text and as an AST. Imports no package of the project.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
DETECT_ID = "ovos-lang-detect-plugin-linguonnx"
TRANSLATE_ID = "ovos-translate-plugin-linguonnx"

errors = []


def config_reads(path):
    """``key -> default`` for each ``self.config`` read, constants resolved."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    constants, reads = {}, {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            try:
                constants[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError:
                pass
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get"
                and ast.unparse(node.func.value) == "self.config"):
            default = None
            if len(node.args) > 1:
                arg = node.args[1]
                default = (constants[arg.id] if isinstance(arg, ast.Name)
                           else ast.literal_eval(arg))
            reads[ast.literal_eval(node.args[0])] = default
    return tree, constants, reads


def translate_keys():
    tree, constants, reads = config_reads(ROOT / "ovos_plugin_linguonnx/translate.py")
    keys = set(reads) | set(constants["DECODE_KEYS"])
    for node in ast.walk(tree):
        if (isinstance(node, ast.Assign)
                and ast.unparse(node.targets[0]) == "passthrough"):
            keys |= set(ast.literal_eval(node.value))
    return keys, constants["DEFAULT_LANG"]


def tables(page):
    """Each markdown table of ``page`` as ``(header, rows)``."""
    found, block = [], []
    for line in page.read_text(encoding="utf-8").splitlines() + [""]:
        if line.startswith("|"):
            block.append([c.strip() for c in line.strip("|").split("|")])
        elif block:
            found.append((block[0], block[2:]))
            block = []
    return found


def table(page, first, column=None):
    for header, rows in tables(page):
        if header[0] == first and (column is None or column in header):
            return header, rows
    errors.append(f"{page.name}: no table with first column {first!r}")
    return [first], []


def bare(cell):
    return cell.strip("`").strip('"')


def shown(value):
    return value if isinstance(value, str) else json.dumps(value)


detect = config_reads(ROOT / "ovos_plugin_linguonnx/detect.py")[2]
translate, default_lang = translate_keys()

# Entry points
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
declared = {(name, group, target.split(":")[1])
            for group, eps in project["entry-points"].items()
            for name, target in eps.items()}
documented = {tuple(bare(c) for c in row)
              for row in table(ROOT / "README.md", "Plugin id")[1]}
if documented != declared:
    errors.append(f"README.md entry points {documented} != {declared}")
print(f"entry points compared: {len(declared)}")

# Detection keys and defaults
rows = table(ROOT / "docs/language-detection.md", "Key")[1]
documented = {bare(r[0]): bare(r[1]) for r in rows}
expected = {key: shown(value) for key, value in detect.items()}
if documented != expected:
    errors.append(f"language-detection.md keys {documented} != {expected}")
print(f"detection keys and defaults compared: {len(expected)}")

# Translation keys
rows = table(ROOT / "docs/configuration.md", "Key")[1]
documented = {bare(r[0]): bare(r[1]) for r in rows}
if set(documented) != translate:
    errors.append(f"configuration.md misses {translate - set(documented)}, "
                  f"adds {set(documented) - translate}")
if documented.get("lang") != default_lang:
    errors.append(f"configuration.md lang default {documented.get('lang')!r} "
                  f"!= {default_lang!r}")
print(f"translation keys compared: {len(translate)}")
translate_defaults = documented

# The key table of the deployment page repeats defaults
rows = table(ROOT / "docs/deployment.md", "Key")[1]
for row in rows:
    key, default = bare(row[0]), bare(row[2])
    if translate_defaults.get(key) != default:
        errors.append(f"deployment.md: {key} default {default!r} "
                      f"!= {translate_defaults.get(key)!r}")
print(f"deployment defaults compared: {len(rows)}")

# README key table
rows = table(ROOT / "README.md", "Key")[1]
for row in rows:
    key, plugin, default = bare(row[0]), row[1], bare(row[2])
    known = detect if plugin == "detection" else translate
    if key not in known:
        errors.append(f"README.md: {key!r} is not a {plugin} key")
    elif plugin == "detection" and default != shown(detect[key]):
        errors.append(f"README.md: {key} default {default!r} != {shown(detect[key])!r}")
    elif plugin == "translation" and default != translate_defaults.get(key):
        errors.append(f"README.md: {key} default {default!r} "
                      f"!= {translate_defaults.get(key)!r}")
print(f"README keys compared: {len(rows)}")

# JSON blocks
blocks = 0
ids = {DETECT_ID: set(detect), TRANSLATE_ID: translate}
for page in PAGES:
    for text in re.findall(r"^```json\n(.*?)^```", page.read_text(encoding="utf-8"),
                           re.S | re.M):
        blocks += 1
        for section, body in json.loads(text).items():
            if section not in ("language", "translation", "language_detection"):
                errors.append(f"{page.name}: unknown section {section!r}")
                continue
            for key, value in body.items():
                if key in ("detection_module", "translation_module"):
                    if value not in ids:
                        errors.append(f"{page.name}: unknown module {value!r}")
                elif key not in ids:
                    errors.append(f"{page.name}: unknown plugin section {key!r}")
                elif set(value) - ids[key]:
                    errors.append(f"{page.name}: unknown keys {set(value) - ids[key]}")
print(f"JSON blocks compared: {blocks}")

# Docker facts
dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
docker = (ROOT / "docs/docker.md").read_text(encoding="utf-8")
port = re.search(r"^EXPOSE (\d+)", dockerfile, re.M).group(1)
ports = set(re.findall(r"(?:localhost:|port `|-p )(\d+)", docker))
if ports != {port}:
    errors.append(f"docker.md ports {ports} != {port}")
requirements = re.findall(r"^- `([\w-]+\[[\w,]+\]>=[\w.]+)`", docker, re.M)
installed = set(re.findall(r'"([\w-]+\[[\w,]+\]>=[\w.]+)"', dockerfile))
if set(requirements) != installed:
    errors.append(f"docker.md requirements {requirements} != {installed}")
print(f"Docker requirements compared: {len(installed)}")

for error in errors:
    print(f"FAIL {error}")
print(f"pages read: {len(PAGES)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
