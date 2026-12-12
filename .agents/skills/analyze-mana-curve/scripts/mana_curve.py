#!/usr/bin/env python3
"""Analyze the mana curve, color balance, and hypergeometric probabilities of a Commander decklist."""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

SCRYFALL_COLLECTION_URL = "https://api.scryfall.com/cards/collection"
COLORS = ("W", "U", "B", "R", "G")
COLOR_NAMES = {"W": "White", "U": "Blue", "B": "Black", "R": "Red", "G": "Green"}
CARD_TYPES = ("Creature", "Artifact", "Enchantment", "Instant", "Sorcery", "Planeswalker", "Battle")
DECK_LINE_RE = re.compile(r"^(\d+)\s+(.+?)\s*$")
MANA_SYMBOL_RE = re.compile(r"\{([^}]+)\}")


def parse_decklist(path: Path, first_is_commander: bool = True) -> tuple[list[tuple[str, int]], list[tuple[str, int]]]:
    """Parse a standard decklist.txt into (commander_entries, mainboard_entries)."""
    commanders: list[tuple[str, int]] = []
    mainboard: list[tuple[str, int]] = []
    section: str | None = None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("//") or line.startswith("#"):
            continue
        lower = line.lower().rstrip(":")
        if lower in ("commander", "commanders"):
            section = "commander"
            continue
        if lower in ("mainboard", "deck", "main"):
            section = "mainboard"
            continue

        match = DECK_LINE_RE.match(line)
        if not match:
            continue
        qty = int(match.group(1))
        name = match.group(2).strip()

        if section == "commander":
            commanders.append((name, qty))
        elif section == "mainboard":
            mainboard.append((name, qty))
        elif first_is_commander and not commanders:
            commanders.append((name, qty))
        else:
            mainboard.append((name, qty))

    return commanders, mainboard


def lookup_name(card_name: str) -> str:
    """Use the front face name for split/DFC/adventure cards when querying Scryfall."""
    return card_name.split(" // ")[0].strip()


def fetch_cards_scryfall(names: list[str]) -> dict[str, dict[str, Any]]:
    """Fetch card metadata from Scryfall /cards/collection in batches of 75."""
    unique_queries = list(dict.fromkeys(lookup_name(n) for n in names))
    results: dict[str, dict[str, Any]] = {}

    for i in range(0, len(unique_queries), 75):
        batch = unique_queries[i : i + 75]
        payload = json.dumps({"identifiers": [{"name": name} for name in batch]}).encode("utf-8")
        req = urllib.request.Request(
            SCRYFALL_COLLECTION_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "mtg-assistant/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise urllib.error.URLError(f"HTTP {exc.code}: {body}") from exc

        for card in data.get("data", []):
            results[card["name"].lower()] = card
            front = lookup_name(card["name"]).lower()
            results[front] = card

        not_found = data.get("not_found", [])
        if not_found:
            missing = ", ".join(item.get("name", "?") for item in not_found)
            print(f"Warning: Scryfall did not find: {missing}", file=sys.stderr)

    return results


def load_cards_json(path: Path) -> dict[str, dict[str, Any]]:
    """Load pre-fetched card metadata from a JSON file (list or dict)."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    results: dict[str, dict[str, Any]] = {}
    items = raw.values() if isinstance(raw, dict) else raw
    for card in items:
        if not isinstance(card, dict) or "name" not in card:
            continue
        results[card["name"].lower()] = card
        results[lookup_name(card["name"]).lower()] = card
    return results


def get_card_field(card: dict[str, Any], field: str, default: Any = "") -> Any:
    """Get a field from card or its front card_face."""
    if field in card and card[field] is not None:
        return card[field]
    faces = card.get("card_faces") or []
    if faces and field in faces[0]:
        return faces[0][field]
    return default


def count_colored_pips(mana_cost: str) -> dict[str, float]:
    """Count colored mana pips in a mana cost string (hybrid pips count 0.5 per color)."""
    pips: dict[str, float] = {c: 0.0 for c in COLORS}
    for sym in MANA_SYMBOL_RE.findall(mana_cost or ""):
        parts = [p for p in sym.upper().split("/") if p in COLORS]
        if len(parts) == 1:
            pips[parts[0]] += 1.0
        elif len(parts) > 1:
            weight = 1.0 / len(parts)
            for p in parts:
                pips[p] += weight
    return pips


def primary_type(type_line: str) -> str:
    """Classify a nonland card into its primary card type."""
    front_type = type_line.split(" // ")[0]
    for card_type in CARD_TYPES:
        if card_type in front_type:
            return card_type
    return "Other"


def hypergeom_ge(population: int, successes: int, draws: int, min_hits: int) -> float:
    """Exact probability P(X >= min_hits) for a hypergeometric distribution."""
    if min_hits <= 0:
        return 1.0
    if min_hits > successes or min_hits > draws:
        return 0.0
    total_ways = math.comb(population, draws)
    if total_ways == 0:
        return 0.0
    max_hits = min(successes, draws)
    ways = sum(
        math.comb(successes, k) * math.comb(population - successes, draws - k)
        for k in range(min_hits, max_hits + 1)
    )
    return ways / total_ways


def hypergeom_range(population: int, successes: int, draws: int, low: int, high: int) -> float:
    """Exact probability P(low <= X <= high) for a hypergeometric distribution."""
    total_ways = math.comb(population, draws)
    if total_ways == 0:
        return 0.0
    lo = max(0, low)
    hi = min(successes, draws, high)
    if lo > hi:
        return 0.0
    ways = sum(
        math.comb(successes, k) * math.comb(population - successes, draws - k)
        for k in range(lo, hi + 1)
    )
    return ways / total_ways


def analyze_deck(
    commanders: list[tuple[str, int]],
    mainboard: list[tuple[str, int]],
    card_db: dict[str, dict[str, Any]],
    include_commander: bool = False,
) -> dict[str, Any]:
    """Compute mana curve, type breakdown, color pips vs land sources, and probabilities."""
    entries = list(mainboard)
    if include_commander:
        entries = list(commanders) + entries

    mainboard_count = sum(qty for _, qty in mainboard)
    commander_count = sum(qty for _, qty in commanders)
    analyzed_count = sum(qty for _, qty in entries)

    lands_count = 0
    nonlands_count = 0
    nonland_cmcs: list[float] = []
    all_cmcs: list[float] = []
    curve_buckets: Counter[str] = Counter()
    type_counts: Counter[str] = Counter()
    pip_totals: dict[str, float] = {c: 0.0 for c in COLORS}
    land_sources: dict[str, int] = {c: 0 for c in COLORS}
    missing_cards: list[str] = []

    for name, qty in entries:
        card = card_db.get(name.lower()) or card_db.get(lookup_name(name).lower())
        if not card:
            missing_cards.append(name)
            continue

        type_line = get_card_field(card, "type_line", "")
        cmc = float(card.get("cmc", 0.0))
        mana_cost = get_card_field(card, "mana_cost", "")
        produced = card.get("produced_mana") or []

        is_land = "Land" in type_line.split(" // ")[0]
        if is_land:
            lands_count += qty
            all_cmcs.extend([0.0] * qty)
            for color in COLORS:
                if color in produced:
                    land_sources[color] += qty
        else:
            nonlands_count += qty
            nonland_cmcs.extend([cmc] * qty)
            all_cmcs.extend([cmc] * qty)

            bucket = "7+" if int(cmc) >= 7 else str(int(cmc))
            curve_buckets[bucket] += qty
            type_counts[primary_type(type_line)] += qty

            pips = count_colored_pips(mana_cost)
            for color in COLORS:
                pip_totals[color] += pips[color] * qty

    avg_cmc_nonland = statistics.mean(nonland_cmcs) if nonland_cmcs else 0.0
    avg_cmc_all = statistics.mean(all_cmcs) if all_cmcs else 0.0
    median_cmc = statistics.median(nonland_cmcs) if nonland_cmcs else 0.0

    ordered_buckets = ["0", "1", "2", "3", "4", "5", "6", "7+"]
    curve = {b: curve_buckets.get(b, 0) for b in ordered_buckets}

    early_le2 = sum(1 for c in nonland_cmcs if c <= 2)
    early_le3 = sum(1 for c in nonland_cmcs if c <= 3)

    probs = {}
    if mainboard_count >= 7:
        pop = analyzed_count
        probs = {
            "hand_0_1_lands": hypergeom_range(pop, lands_count, 7, 0, 1),
            "hand_2_4_lands": hypergeom_range(pop, lands_count, 7, 2, 4),
            "hand_5_plus_lands": hypergeom_ge(pop, lands_count, 7, 5),
            "hand_early_cmc_le_2": hypergeom_ge(pop, early_le2, 7, 1),
            "hand_early_cmc_le_3": hypergeom_ge(pop, early_le3, 7, 1),
            "turn3_3_plus_lands": hypergeom_ge(pop, lands_count, 9, 3),
            "turn4_4_plus_lands": hypergeom_ge(pop, lands_count, 10, 4),
        }

    return {
        "commanders": [name for name, _ in commanders],
        "commander_count": commander_count,
        "mainboard_count": mainboard_count,
        "analyzed_count": analyzed_count,
        "lands_count": lands_count,
        "nonlands_count": nonlands_count,
        "land_ratio": (lands_count / analyzed_count) if analyzed_count else 0.0,
        "avg_cmc_nonland": avg_cmc_nonland,
        "avg_cmc_all": avg_cmc_all,
        "median_cmc_nonland": median_cmc,
        "curve": curve,
        "type_counts": dict(type_counts.most_common()),
        "pip_totals": pip_totals,
        "land_sources": land_sources,
        "probabilities": probs,
        "missing_cards": missing_cards,
    }


def format_markdown(stats: dict[str, Any]) -> str:
    """Format analysis stats as a clean Markdown report."""
    lines: list[str] = []
    cmd_str = ", ".join(stats["commanders"]) if stats["commanders"] else "N/A"
    lines.append(f"# Análisis de Curva de Maná — {cmd_str}")
    lines.append("")
    lines.append("## Resumen del mazo")
    lines.append(f"- **Comandante(s)**: {cmd_str} ({stats['commander_count']})")
    lines.append(f"- **Cartas analizadas**: {stats['analyzed_count']} (Mainboard: {stats['mainboard_count']})")
    lines.append(f"- **Tierras**: {stats['lands_count']} ({stats['land_ratio']:.1%})")
    lines.append(f"- **Hechizos (no-tierras)**: {stats['nonlands_count']}")
    lines.append(f"- **CMC medio (sin tierras)**: {stats['avg_cmc_nonland']:.2f}")
    lines.append(f"- **CMC medio (con tierras)**: {stats['avg_cmc_all']:.2f}")
    lines.append(f"- **CMC mediana (sin tierras)**: {stats['median_cmc_nonland']:.1f}")
    lines.append("")

    lines.append("## Curva de maná (hechizos)")
    nonlands = stats["nonlands_count"] or 1
    max_bucket = max(stats["curve"].values()) if stats["curve"] else 1
    max_bucket = max(max_bucket, 1)
    for bucket, count in stats["curve"].items():
        pct = count / nonlands
        bar = "█" * round((count / max_bucket) * 20)
        lines.append(f"- **CMC {bucket:>2}**: {count:>2} ({pct:>5.1%}) {bar}")
    lines.append("")

    lines.append("## Desglose por tipo (no-tierras)")
    for card_type, count in stats["type_counts"].items():
        lines.append(f"- **{card_type}**: {count}")
    lines.append("")

    lines.append("## Equilibrio de colores (Pips vs. Tierras)")
    total_pips = sum(stats["pip_totals"].values())
    total_sources = sum(stats["land_sources"].values())
    for color in COLORS:
        pips = stats["pip_totals"][color]
        sources = stats["land_sources"][color]
        if pips == 0 and sources == 0:
            continue
        pip_pct = (pips / total_pips) if total_pips else 0.0
        src_pct = (sources / total_sources) if total_sources else 0.0
        lines.append(
            f"- **{COLOR_NAMES[color]} ({color})**: {pips:g} pips ({pip_pct:.1%}) | {sources} fuentes en tierras ({src_pct:.1%})"
        )
    lines.append("")

    if stats["probabilities"]:
        p = stats["probabilities"]
        lines.append("## Probabilidades hipergeométricas exactas (sin mulligan)")
        lines.append(f"- **Mano inicial (7 cartas) con 2–4 tierras**: {p['hand_2_4_lands']:.1%}")
        lines.append(f"- **Mano inicial con 0–1 tierras (mana screw)**: {p['hand_0_1_lands']:.1%}")
        lines.append(f"- **Mano inicial con 5+ tierras (mana flood)**: {p['hand_5_plus_lands']:.1%}")
        lines.append(f"- **Mano inicial con ≥1 jugada de CMC ≤ 2**: {p['hand_early_cmc_le_2']:.1%}")
        lines.append(f"- **Mano inicial con ≥1 jugada de CMC ≤ 3**: {p['hand_early_cmc_le_3']:.1%}")
        lines.append(f"- **Llegar a ≥3 tierras en turno 3 (9 cartas vistas)**: {p['turn3_3_plus_lands']:.1%}")
        lines.append(f"- **Llegar a ≥4 tierras en turno 4 (10 cartas vistas)**: {p['turn4_4_plus_lands']:.1%}")
        lines.append("")

    if stats["missing_cards"]:
        lines.append("## Cartas no encontradas")
        for name in stats["missing_cards"]:
            lines.append(f"- {name}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze Commander deck mana curve and probabilities.")
    parser.add_argument("decklist", type=Path, help="Path to decklist.txt")
    parser.add_argument("--cards-json", type=Path, help="Optional local JSON file with Scryfall card objects")
    parser.add_argument("--include-commander", action="store_true", help="Include commander in curve stats")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of Markdown")
    args = parser.parse_args()

    if not args.decklist.is_file():
        print(f"Error: decklist not found: {args.decklist}", file=sys.stderr)
        return 1

    commanders, mainboard = parse_decklist(args.decklist)
    all_names = [n for n, _ in commanders] + [n for n, _ in mainboard]

    if args.cards_json:
        card_db = load_cards_json(args.cards_json)
    else:
        try:
            card_db = fetch_cards_scryfall(all_names)
        except urllib.error.URLError as exc:
            print(f"Error fetching from Scryfall: {exc}", file=sys.stderr)
            return 2

    stats = analyze_deck(commanders, mainboard, card_db, include_commander=args.include_commander)
    if args.json:
        print(json.dumps(stats, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(stats))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
