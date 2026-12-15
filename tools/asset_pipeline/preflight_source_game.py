#!/usr/bin/env python3
"""Preflight a local Source game folder and its BSP maps without copying game assets.

This is an installation/layout checker, not a BSP converter. It reads gameinfo.txt,
resolves only known path macros, and validates BSP headers with inspect_bsp.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path


class KeyValuesError(ValueError):
    pass


def tokenize_keyvalues(text: str) -> list[str]:
    tokens: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i].isspace():
            i += 1
            continue
        if text.startswith("//", i):
            end = text.find("\n", i + 2)
            i = n if end < 0 else end + 1
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end < 0:
                raise KeyValuesError("unterminated block comment")
            i = end + 2
            continue
        ch = text[i]
        if ch in "{}":
            tokens.append(ch)
            i += 1
            continue
        if ch == '"':
            i += 1
            value = []
            while i < n:
                ch = text[i]
                if ch == '"':
                    i += 1
                    break
                if ch == "\\":
                    i += 1
                    if i >= n:
                        raise KeyValuesError("unterminated escape in quoted string")
                    value.append(text[i])
                    i += 1
                else:
                    value.append(ch)
                    i += 1
            else:
                raise KeyValuesError("unterminated quoted string")
            tokens.append("".join(value))
            continue
        start = i
        while i < n and not text[i].isspace() and text[i] not in '{}"':
            if text.startswith("//", i) or text.startswith("/*", i):
                break
            i += 1
        if start == i:
            raise KeyValuesError(f"unexpected character at byte {i}")
        tokens.append(text[start:i])
    return tokens


def parse_keyvalues(tokens: list[str]) -> list[tuple[str, object]]:
    def parse_object(pos: int, nested: bool) -> tuple[list[tuple[str, object]], int]:
        pairs: list[tuple[str, object]] = []
        while pos < len(tokens):
            if tokens[pos] == "}":
                if not nested:
                    raise KeyValuesError("unexpected closing brace")
                return pairs, pos + 1
            if tokens[pos] == "{":
                raise KeyValuesError("key expected before opening brace")
            key = tokens[pos]
            pos += 1
            if pos >= len(tokens):
                raise KeyValuesError(f"missing value for key {key!r}")
            if tokens[pos] == "{":
                value, pos = parse_object(pos + 1, True)
            elif tokens[pos] == "}":
                raise KeyValuesError(f"missing value for key {key!r}")
            else:
                value = tokens[pos]
                pos += 1
            pairs.append((key, value))
        if nested:
            raise KeyValuesError("missing closing brace")
        return pairs, pos

    parsed, end = parse_object(0, False)
    if end != len(tokens):
        raise KeyValuesError("unexpected trailing tokens")
    return parsed


def find_object(pairs: list[tuple[str, object]], name: str):
    for key, value in pairs:
        if key.casefold() == name.casefold() and isinstance(value, list):
            return value
    return None


def find_value(pairs: list[tuple[str, object]], name: str):
    for key, value in pairs:
        if key.casefold() == name.casefold() and isinstance(value, str):
            return value
    return None


def resolve_search_path(raw: str, game_dir: Path, engine_root: Path | None) -> dict:
    expanded = raw.replace("\\", "/")
    expanded = expanded.replace("|gameinfo_path|", str(game_dir).replace("\\", "/").rstrip("/") + "/")
    unresolved = []
    marker = "|all_source_engine_paths|"
    if marker in expanded:
        if engine_root is None:
            unresolved.append("all_source_engine_paths")
        else:
            expanded = expanded.replace(marker, str(engine_root).replace("\\", "/").rstrip("/") + "/")
    import re
    for macro in re.findall(r"\|([^|]+)\|", expanded):
        unresolved.append(macro)
    if unresolved:
        return {
            "raw": raw,
            "resolved": None,
            "exists": False,
            "unresolved_macros": sorted(set(unresolved)),
        }
    path = Path(expanded)
    if not path.is_absolute():
        path = game_dir / path
    path = path.resolve()
    return {
        "raw": raw,
        "resolved": str(path),
        "exists": path.is_dir(),
        "unresolved_macros": [],
        "relative_base": "game_dir" if not Path(expanded).is_absolute() else None,
    }


def _inspect_bsp(path: Path) -> dict:
    try:
        from inspect_bsp import inspect_file
    except ImportError:
        from .inspect_bsp import inspect_file
    return inspect_file(path)


def preflight_game_dir(game_dir: Path, map_path: Path | None = None,
                       engine_root: Path | None = None) -> dict:
    game_dir = game_dir.resolve()
    gameinfo = game_dir / "gameinfo.txt"
    if not gameinfo.is_file():
        raise FileNotFoundError(f"gameinfo.txt not found in {game_dir}")

    text = gameinfo.read_text(encoding="utf-8-sig", errors="replace")
    tree = parse_keyvalues(tokenize_keyvalues(text))
    game_info = find_object(tree, "GameInfo") or tree
    game_name = find_value(game_info, "game")
    filesystem = find_object(game_info, "FileSystem") or game_info
    search_paths = find_object(filesystem, "SearchPaths")
    mounts = []
    if search_paths is not None:
        for key, value in search_paths:
            if key.casefold() in {"game", "game+mod", "mod", "platform"} and isinstance(value, str):
                mounts.append(resolve_search_path(value, game_dir, engine_root))

    selected_maps = []
    if map_path is not None:
        candidate = map_path if map_path.is_absolute() else game_dir / map_path
        candidate = candidate.resolve()
        if not candidate.is_file():
            raise FileNotFoundError(f"map not found: {candidate}")
        selected_maps.append(candidate)
    else:
        maps_dir = game_dir / "maps"
        if maps_dir.is_dir():
            selected_maps = sorted(maps_dir.glob("*.bsp"))

    map_reports = []
    for candidate in selected_maps:
        try:
            report = _inspect_bsp(candidate)
            report["path"] = str(candidate)
            report["converter_candidate"] = (
                report.get("format") == "Source 1 VBSP"
                and 19 <= report.get("version", 0) <= 21
            )
            map_reports.append(report)
        except (OSError, ValueError, struct_error()) as exc:
            if map_path is not None:
                raise
            map_reports.append({
                "path": str(candidate),
                "error": str(exc),
                "converter_candidate": False,
            })

    normalized_name = (game_name or "").casefold().replace(" ", "")
    return {
        "game_dir": str(game_dir),
        "gameinfo": str(gameinfo),
        "game_name": game_name,
        "looks_like_half_life_source": "half-life:source" in normalized_name
            or "half-life:source" in normalized_name.replace(" ", ""),
        "search_paths": mounts,
        "maps_dir": str(game_dir / "maps"),
        "maps_found": len(selected_maps),
        "maps": map_reports,
        "limitations": [
            "A BSP header identifies the engine format, not the specific Source game.",
            "Relative SearchPaths are resolved against --game-dir; pass --engine-root for all_source_engine_paths.",
            "This tool does not convert BSPs or copy Valve/Garry's Mod assets.",
        ],
    }


def struct_error():
    # Delay importing struct just for an exception tuple in this host-side utility.
    import struct
    return struct.error


def _synthetic_source_bsp() -> bytes:
    import struct
    header_size = 8 + 64 * 16 + 4
    data = bytearray(header_size)
    struct.pack_into("<4si", data, 0, b"VBSP", 19)
    return bytes(data)


def self_test() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "hl1"
        maps = root / "maps"
        maps.mkdir(parents=True)
        (root / "gameinfo.txt").write_text(
            '"GameInfo" { "game" "Half-Life: Source" '
            '"FileSystem" { "SearchPaths" { '
            '"Game" "|gameinfo_path|." '
            '"Game" "|all_source_engine_paths|hl1mp" '
            '} } }',
            encoding="utf-8",
        )
        bsp = maps / "test_map.bsp"
        bsp.write_bytes(_synthetic_source_bsp())
        report = preflight_game_dir(root, bsp)
        assert report["game_name"] == "Half-Life: Source"
        assert report["looks_like_half_life_source"]
        assert report["maps_found"] == 1
        assert report["maps"][0]["format"] == "Source 1 VBSP"
        assert report["maps"][0]["converter_candidate"]
        assert report["search_paths"][0]["exists"]
        assert report["search_paths"][1]["resolved"] is None
        report_with_engine = preflight_game_dir(root, bsp, Path(tmp))
        assert report_with_engine["search_paths"][1]["resolved"] is not None

        bad = maps / "bad.bsp"
        bad.write_bytes(b"VBSP")
        try:
            preflight_game_dir(root, bad)
        except ValueError:
            pass
        else:
            raise AssertionError("truncated BSP was accepted")

    print("Source game preflight self-test: OK")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path,
                        help="Source game folder containing gameinfo.txt")
    parser.add_argument("--map", type=Path,
                        help="optional BSP path, absolute or relative to --game-dir")
    parser.add_argument("--engine-root", type=Path,
                        help="root used to resolve |all_source_engine_paths|")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            self_test()
            return 0
        if args.game_dir is None:
            parser.error("--game-dir is required unless --self-test is used")
        report = preflight_game_dir(args.game_dir, args.map, args.engine_root)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"Game: {report['game_name'] or '(name not declared)'}")
            print(f"Folder: {report['game_dir']}")
            print(f"Search paths: {len(report['search_paths'])}")
            for mount in report["search_paths"]:
                state = mount["resolved"] if mount["resolved"] else "unresolved macro"
                print(f"  {mount['raw']} -> {state}")
            print(f"BSP maps inspected: {report['maps_found']}")
            for item in report["maps"]:
                if "error" in item:
                    print(f"  ERROR {item['path']}: {item['error']}")
                else:
                    print(f"  {item['format']} v{item['version']}: {item['path']}")
            print("This is a preflight only; no map conversion or game assets were copied.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
