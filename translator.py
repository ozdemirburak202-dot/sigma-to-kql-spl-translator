from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

DEFAULT_FIELD_MAP: dict[str, dict[str, str]] = {
    "kql": {
        "process": "InitiatingProcessFileName",
        "command": "ProcessCommandLine",
        "user": "AccountName",
    },
    "spl": {
        "process": "process_name",
        "command": "process_command_line",
        "user": "user",
    },
}


def load_field_map(config_path: str | None) -> dict[str, dict[str, str]]:
    if not config_path:
        return {k: dict(v) for k, v in DEFAULT_FIELD_MAP.items()}
    loaded = json.loads(Path(config_path).read_text(encoding="utf-8"))
    merged = {k: dict(v) for k, v in DEFAULT_FIELD_MAP.items()}
    for target, fmap in loaded.items():
        merged.setdefault(target, {}).update(fmap)
    return merged


def translate_rule(
    rule: dict[str, Any],
    target: str = "kql",
    field_map: dict[str, dict[str, str]] | None = None,
) -> dict[str, Any]:
    active_map = field_map if field_map is not None else DEFAULT_FIELD_MAP
    normalized_target = target.lower()
    if normalized_target not in active_map:
        raise ValueError(f"Desteklenmeyen hedef format: {target}")

    mapping = active_map[normalized_target]
    match_items = rule.get("match", {})
    clauses: list[str] = []
    unmapped_fields: list[str] = []

    for field, value in match_items.items():
        if field not in mapping:
            unmapped_fields.append(field)
        target_field = mapping.get(field, field)
        escaped = str(value).replace('"', '\\"')
        if normalized_target == "spl":
            clauses.append(f'{target_field}="*{escaped}*"')
        else:
            clauses.append(f'{target_field} contains "{escaped}"')

    connector = " AND " if normalized_target == "spl" else " and "
    return {
        "title": rule.get("title", "untitled_rule"),
        "target": normalized_target,
        "query": connector.join(clauses),
        "unmapped_fields": unmapped_fields,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Kural-SIEM sorgu çevirici")
    parser.add_argument("--rule", required=True, help="Kural JSON dosyası")
    parser.add_argument("--config", default=None, help="Alan eşleştirme JSON dosyası")
    parser.add_argument("--target", choices=["kql", "spl"], default="kql", help="Hedef sorgu dili")
    args = parser.parse_args()

    rule = json.loads(Path(args.rule).read_text(encoding="utf-8"))
    fmap = load_field_map(args.config)
    print(json.dumps(translate_rule(rule, target=args.target, field_map=fmap), indent=2))


if __name__ == "__main__":
    main()
