"""Resolve a product manifest and its base products in build order."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


PRODUCT_NAME_PATTERN = re.compile(r"[A-Za-z0-9_-]+")
SCHEMA_VERSION = 1


@dataclass(frozen=True)
class ProductManifest:
    data: dict[str, Any]
    paths: tuple[Path, ...]


def _merge(base: dict[str, Any], overrides: dict[str, Any]) -> dict[str, Any]:
    result = base.copy()
    for key, value in overrides.items():
        if value is None:
            result.pop(key, None)
        elif isinstance(value, dict):
            inherited = result.get(key)
            result[key] = _merge(inherited if isinstance(inherited, dict) else {}, value)
        else:
            result[key] = value
    return result


def load_product_manifest(path: Path) -> ProductManifest:
    return _load(path.resolve(), ())


def _load(path: Path, stack: tuple[Path, ...]) -> ProductManifest:
    if path in stack:
        chain = " -> ".join(source.parent.name for source in (*stack, path))
        raise ValueError(f"product inheritance cycle: {chain}")
    try:
        overrides = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"product manifest not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid product manifest {path}: {exc}") from exc
    if not isinstance(overrides, dict):
        raise ValueError(f"product manifest root must be an object: {path}")

    product = path.parent.name
    if not PRODUCT_NAME_PATTERN.fullmatch(product):
        raise ValueError(f"invalid product directory: {path.parent}")
    if overrides.get("product") != product:
        raise ValueError(f"product must match its directory name {product!r}: {path}")
    version = overrides.get("schema_version")
    if version != SCHEMA_VERSION:
        raise ValueError(f"unsupported schema_version {version!r}: {path}")

    if "append" in overrides:
        raise ValueError(f"top-level append is invalid. Use <field>.append: {path}")

    append = {}
    for directive in tuple(overrides):
        if directive.endswith(".append"):
            append[directive.removesuffix(".append")] = overrides.pop(directive)

    if "from" in overrides:
        base = overrides.pop("from")
        if not isinstance(base, str) or not PRODUCT_NAME_PATTERN.fullmatch(base):
            raise ValueError(f"invalid base product {base!r}: {path}")
        parent = _load((path.parent.parent / base / "product.json").resolve(), (*stack, path))
        data = _merge(parent.data, overrides)
        paths = (*parent.paths, path)
    else:
        data, paths = overrides, (path,)
    for key, items in append.items():
        if not isinstance(items, list) or not isinstance(data.get(key), list):
            raise ValueError(f"{key}.append must extend an existing array: {path}")
        data[key] = data[key] + items
    return ProductManifest(data, paths)
