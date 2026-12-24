from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import sys
from pathlib import Path

if __package__:
    from .product_manifest import PRODUCT_NAME_PATTERN, load_product_manifest
else:
    from product_manifest import PRODUCT_NAME_PATTERN, load_product_manifest


def print_info(message: str) -> None:
    print(f"[INFO] {message}")


def print_success(message: str) -> None:
    print(f"[SUCCESS] {message}")


def print_warning(message: str) -> None:
    print(f"[WARNING] {message}")


def print_error(message: str) -> None:
    print(f"[ERROR] {message}", file=sys.stderr)


def list_products(products_dir: Path) -> list[str]:
    if not products_dir.is_dir():
        return []
    names: list[str] = []
    for child in products_dir.iterdir():
        if child.is_dir() and not child.name.startswith("."):
            names.append(child.name)
    return sorted(names)


STRING_POOL = Path("StringPool.csv")
STRING_POOL_APPEND = Path("StringPool.append.csv")
PRODUCT_FILE_OVERLAYS = (
    (Path("apps") / "home" / "home_cfg.c", Path("apps") / "home" / "home_cfg.c"),
    (STRING_POOL, STRING_POOL),
)

IMAGES_DIR = Path("lfsc/system/images")
AUDIO_DIR = Path("lfsc/system/audio")
PRODUCT_TREE_OVERLAYS = (IMAGES_DIR, AUDIO_DIR, Path("lfsd"))

UI_RES_JSON = Path("ui.res.json")
JYTC_SYSTEM_IMAGES_DIR = "/jyt_c/system/images"
JYTC_SYSTEM_AUDIO_DIR = "/jyt_c/system/audio"


def clear_directory_contents(directory: Path, preserve_names: set[str] | None = None) -> None:
    if not directory.exists():
        directory.mkdir(parents=True, exist_ok=True)
        return
    if not directory.is_dir():
        raise RuntimeError(f"not a directory: {directory}")
    preserve_names = preserve_names or set()
    for entry in directory.iterdir():
        if entry.name in preserve_names:
            continue
        if entry.is_dir():
            shutil.rmtree(entry)
        else:
            entry.unlink()


def copy_tree(src_dir: Path, dst_dir: Path) -> None:
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git", ".svn")]
        root_path = Path(root)
        rel_root = root_path.relative_to(src_dir)
        for filename in files:
            src_file = root_path / filename
            rel_file = rel_root / filename
            dst_file = dst_dir / rel_file
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            if dst_file.is_dir():
                raise RuntimeError(f"product file would replace a directory: {dst_file}")
            shutil.copy2(src_file, dst_file)


def copy_file(src_file: Path, dst_file: Path) -> None:
    if not src_file.is_file():
        raise RuntimeError(f"product file not found: {src_file}")
    dst_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_file, dst_file)


def read_string_pool(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file, skipinitialspace=True)
        header = [name.strip() for name in next(rows, [])]
        if not header or header[0] != "StringID":
            raise ValueError(f"String pool header must start with StringID: {path}")
        return header, [row for row in rows if row and row[0].strip()]


def sync_string_pool(source: Path, destination: Path, product_dirs: tuple[Path, ...]) -> None:
    additions = [directory / STRING_POOL_APPEND for directory in product_dirs
                 if (directory / STRING_POOL_APPEND).is_file()]
    if not additions:
        copy_file(source, destination)
        return

    header, rows = read_string_pool(source)
    ids = {row[0].strip() for row in rows}
    for addition in additions:
        next_header, next_rows = read_string_pool(addition)
        if next_header != header:
            raise ValueError(f"String pool columns must match {source}: {addition}")
        for row in next_rows:
            string_id = row[0].strip()
            if string_id in ids:
                raise ValueError(f"Appended string ID already exists: {string_id} ({addition})")
            ids.add(string_id)
        rows.extend(next_rows)

    with destination.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def remove_file_if_exists(path: Path) -> bool:
    if not path.exists():
        return False
    if path.is_dir():
        raise RuntimeError(f"expected file, got directory: {path}")
    path.unlink()
    return True


def file_resource_id(file_path: Path, fallback_prefix: str) -> str:
    resource_id = re.sub(r"[^0-9A-Za-z_]", "_", file_path.stem)
    resource_id = resource_id.strip("_")
    if not resource_id or resource_id[0].isdigit():
        resource_id = f"{fallback_prefix}_{resource_id}"
    return resource_id


def generate_ui_res_json(images_dir: Path, audio_dir: Path, output_file: Path) -> None:
    images: dict[str, dict[str, str]] = {}
    for image_file in sorted(images_dir.iterdir(), key=lambda p: p.name):
        if not image_file.is_file() or image_file.name == ".gitkeep":
            continue
        resource_id = file_resource_id(image_file, "img")
        if resource_id in images:
            raise RuntimeError(f"duplicate image resource id: {resource_id}")
        images[resource_id] = {
            "path": f"{JYTC_SYSTEM_IMAGES_DIR}/{image_file.name}",
        }

    audio: dict[str, dict[str, str]] = {}
    for audio_file in sorted(audio_dir.iterdir(), key=lambda p: p.name):
        if not audio_file.is_file() or audio_file.name == ".gitkeep":
            continue
        resource_id = file_resource_id(audio_file, "audio")
        if resource_id in audio:
            raise RuntimeError(f"duplicate audio resource id: {resource_id}")
        audio[resource_id] = {
            "path": f"{JYTC_SYSTEM_AUDIO_DIR}/{audio_file.name}",
        }

    output_file.write_text(
        json.dumps({"name": "ui", "images": images, "audio": audio}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def clear_resource_tree(repo_root: Path, relative: Path) -> None:
    dst_tree = repo_root / relative
    print_info(f"clearing product tree: {dst_tree}")
    preserve = {".gitkeep"} if relative in (IMAGES_DIR, AUDIO_DIR) else None
    clear_directory_contents(dst_tree, preserve_names=preserve)


def clean_product_overlay(repo_root: Path) -> None:
    for tree in PRODUCT_TREE_OVERLAYS:
        clear_resource_tree(repo_root, tree)

    overlay_files = {dst for _, dst in PRODUCT_FILE_OVERLAYS}
    overlay_files.add(UI_RES_JSON)
    removed = 0
    for rel_path in overlay_files:
        if remove_file_if_exists(repo_root / rel_path):
            removed += 1
    print_success(
        f"product overlay cleaned: removed_files={removed}, "
        f"trees_cleared={len(PRODUCT_TREE_OVERLAYS)}"
    )


def resolve_product_resource_dirs(products_dir: Path, product_name: str) -> tuple[Path, ...]:
    if not PRODUCT_NAME_PATTERN.fullmatch(product_name):
        raise RuntimeError(
            f"invalid product name: {product_name}\n"
            f"allowed pattern: [A-Za-z0-9_-]+\n"
            f"available: {', '.join(list_products(products_dir)) or '(none)'}"
        )

    product_dir = products_dir / product_name
    if not product_dir.is_dir():
        raise RuntimeError(
            f"product not found: {product_dir}\n"
            f"available: {', '.join(list_products(products_dir)) or '(none)'}"
        )

    manifest = product_dir / "product.json"
    if not manifest.is_file():
        return (product_dir,)
    return tuple(path.parent for path in load_product_manifest(manifest).paths)


def apply_product_overlay(repo_root: Path, product_name: str) -> None:
    product_dirs = resolve_product_resource_dirs(repo_root / "products", product_name)
    print_info(f"repo_root: {repo_root}")
    print_info(f"product:   {product_name}")
    print_info("resource layers: " + " -> ".join(str(path) for path in product_dirs))

    for relative in PRODUCT_TREE_OVERLAYS:
        sources = [path / relative.name for path in product_dirs if (path / relative.name).is_dir()]
        if not sources:
            raise RuntimeError(f"product resource tree not found: {relative.name} ({product_name})")
        clear_resource_tree(repo_root, relative)
        for source in sources:
            print_info(f"copy tree: {source} -> {repo_root / relative}")
            copy_tree(source, repo_root / relative)

    ui_res_json = repo_root / UI_RES_JSON
    print_info(f"generate resource json: {ui_res_json}")
    generate_ui_res_json(repo_root / IMAGES_DIR, repo_root / AUDIO_DIR, ui_res_json)
    print_success(f"generated: {UI_RES_JSON.as_posix()}")

    for src_rel, dst_rel in PRODUCT_FILE_OVERLAYS:
        for index in range(len(product_dirs) - 1, -1, -1):
            src = product_dirs[index] / src_rel
            if src.is_file():
                break
        else:
            raise RuntimeError(f"product file not found: {src_rel} ({product_name})")
        dst = repo_root / dst_rel
        print_info(f"copy file: {src} -> {dst}")
        if src_rel == STRING_POOL:
            sync_string_pool(src, dst, product_dirs[index:])
        else:
            copy_file(src, dst)
        print_success(f"overlaid: {dst_rel.as_posix()}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", help="product name to sync, or 'clean' to remove product overlay")
    args = parser.parse_args()

    script_path = Path(__file__).resolve()
    repo_root = script_path.parent.parent

    try:
        if args.command == "clean":
            clean_product_overlay(repo_root)
        else:
            apply_product_overlay(repo_root, args.command)
    except Exception as exc:  # noqa: BLE001
        print_error(str(exc))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
