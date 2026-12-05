"""Nettoyage, validation et calcul des métriques par 90 minutes."""
from __future__ import annotations

import numpy as np
import pandas as pd

PLAYER_COLS = ["player_id", "player_name", "age", "nationality", "club", "league", "position",
               "preferred_foot", "height_cm", "market_value_m", "contract_end_year"]
STAT_COLS = ["player_id", "season", "minutes", "matches", "goals", "assists", "xg", "xa", "shots",
             "key_passes", "progressive_passes", "passes_attempted", "passes_completed",
             "dribbles_won", "tackles_won", "interceptions", "aerials_won", "pressures",
             "clearances", "progressive_carries", "saves", "shots_on_target_against",
             "goals_conceded", "psxg"]
VALID_POSITIONS = {"GK", "CB", "FB", "DM", "CM", "AM", "W", "ST"}
P90_COLS = ["goals", "assists", "xg", "xa", "shots", "key_passes", "progressive_passes",
            "dribbles_won", "tackles_won", "interceptions", "aerials_won", "pressures",
            "clearances", "progressive_carries", "saves"]


def validate(players: pd.DataFrame, stats: pd.DataFrame) -> None:
    for name, df, cols in [("players", players, PLAYER_COLS), ("stats", stats, STAT_COLS)]:
        missing = set(cols) - set(df.columns)
        if missing:
            raise ValueError(f"Colonnes manquantes dans {name}: {sorted(missing)}")
    bad = set(players["position"]) - VALID_POSITIONS
    if bad:
        raise ValueError(f"Postes invalides: {sorted(bad)} (attendus: {sorted(VALID_POSITIONS)})")


def clean(players: pd.DataFrame, stats: pd.DataFrame, min_minutes: int) -> pd.DataFrame:
    """Retourne une table joueur-saison propre, avec métriques par 90 minutes."""
    validate(players, stats)
    players = players[PLAYER_COLS].drop_duplicates("player_id")
    stats = stats[STAT_COLS].drop_duplicates(["player_id", "season"])
    stats = stats[stats["minutes"] >= min_minutes].copy()

    n90 = stats["minutes"] / 90
    for c in P90_COLS:
        stats[f"{c}_p90"] = (stats[c] / n90).round(3)
    stats["pass_pct"] = np.where(
        stats["passes_attempted"] > 0, stats["passes_completed"] / stats["passes_attempted"] * 100, 0
    ).round(1)
    stats["save_pct"] = np.where(
        stats["shots_on_target_against"] > 0,
        stats["saves"] / stats["shots_on_target_against"] * 100, 0,
    ).round(1)
    stats["goals_prevented_p90"] = ((stats["psxg"] - stats["goals_conceded"]) / n90).round(3)
    stats["goals_minus_xg_p90"] = ((stats["goals"] - stats["xg"]) / n90).round(3)

    return stats.merge(players, on="player_id", how="inner")
