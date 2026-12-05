"""Génération d'un jeu de données SYNTHÉTIQUE (aucune donnée réelle).

Permet d'exécuter toute la plateforme hors-ligne. Pour utiliser de vraies données
(FBref, StatsBomb, Wyscout...), fournir deux CSV respectant docs/data_dictionary.md
dans data/raw/ et lancer `fsp-pipeline --source csv`.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

POSITION_SHARE = {
    "GK": 0.08, "CB": 0.16, "FB": 0.14, "DM": 0.10,
    "CM": 0.14, "AM": 0.10, "W": 0.14, "ST": 0.14,
}

LEAGUES = {  # facteur de "force" du championnat (impacte la valeur marchande)
    "Premier League": 1.0, "La Liga": 0.85, "Serie A": 0.8, "Bundesliga": 0.8,
    "Ligue 1": 0.65, "Eredivisie": 0.4, "Primeira Liga": 0.4, "Botola Pro": 0.1,
}

FIRST = ["Adam", "Luca", "Mateo", "Noah", "Yassine", "Karim", "Leo", "Hugo", "Ivan", "Omar",
         "Samuel", "Tiago", "Jonas", "Enzo", "Rayan", "Diego", "Marco", "Felix", "Amine", "Victor"]
LAST = ["Moreau", "Silva", "Rossi", "Haddad", "Novak", "Garcia", "Berg", "Costa", "Benali",
        "Keller", "Duarte", "Petrov", "Lambert", "Ferreira", "Mansour", "Jansen", "Ortiz",
        "Fontaine", "Yilmaz", "Okafor"]
NATIONALITIES = ["France", "Spain", "Italy", "Germany", "Brazil", "Morocco", "Portugal",
                 "Netherlands", "Argentina", "Senegal", "England", "Belgium"]
HEIGHT = {"GK": 190, "CB": 187, "FB": 177, "DM": 181, "CM": 178, "AM": 176, "W": 174, "ST": 182}

# Moyennes par 90 minutes d'un joueur "moyen" à chaque poste
_ZERO = {
    "goals": 0, "assists": 0, "xg": 0, "xa": 0, "shots": 0, "key_passes": 0,
    "progressive_passes": 0, "passes_attempted": 0, "dribbles_won": 0, "tackles_won": 0,
    "interceptions": 0, "aerials_won": 0, "pressures": 0, "clearances": 0,
    "progressive_carries": 0,
}


def _b(**kw):
    return {**_ZERO, **kw}


BASE = {
    "ST": _b(goals=.42, assists=.12, xg=.46, xa=.10, shots=2.9, key_passes=.9, progressive_passes=2.2,
             passes_attempted=24, dribbles_won=.9, tackles_won=.5, interceptions=.3, aerials_won=2.2,
             pressures=8.0, clearances=.3, progressive_carries=1.2),
    "W": _b(goals=.25, assists=.20, xg=.28, xa=.22, shots=2.4, key_passes=1.8, progressive_passes=3.0,
            passes_attempted=33, dribbles_won=2.3, tackles_won=.9, interceptions=.5, aerials_won=.6,
            pressures=9.0, clearances=.3, progressive_carries=3.8),
    "AM": _b(goals=.22, assists=.22, xg=.24, xa=.25, shots=2.0, key_passes=2.2, progressive_passes=5.0,
             passes_attempted=48, dribbles_won=1.6, tackles_won=1.0, interceptions=.6, aerials_won=.6,
             pressures=10.0, clearances=.3, progressive_carries=3.0),
    "CM": _b(goals=.09, assists=.11, xg=.09, xa=.12, shots=1.1, key_passes=1.4, progressive_passes=6.5,
             passes_attempted=62, dribbles_won=1.0, tackles_won=1.9, interceptions=1.2, aerials_won=1.1,
             pressures=12.0, clearances=.8, progressive_carries=2.2),
    "DM": _b(goals=.04, assists=.06, xg=.05, xa=.06, shots=.6, key_passes=.7, progressive_passes=6.0,
             passes_attempted=66, dribbles_won=.5, tackles_won=2.5, interceptions=1.8, aerials_won=1.8,
             pressures=12.5, clearances=1.5, progressive_carries=1.3),
    "FB": _b(goals=.04, assists=.12, xg=.05, xa=.13, shots=.7, key_passes=1.3, progressive_passes=5.0,
             passes_attempted=50, dribbles_won=1.2, tackles_won=2.1, interceptions=1.4, aerials_won=1.0,
             pressures=10.5, clearances=2.0, progressive_carries=3.0),
    "CB": _b(goals=.05, assists=.03, xg=.05, xa=.03, shots=.5, key_passes=.3, progressive_passes=5.5,
             passes_attempted=60, dribbles_won=.3, tackles_won=1.4, interceptions=1.6, aerials_won=3.6,
             pressures=6.0, clearances=4.2, progressive_carries=1.0),
    "GK": _b(progressive_passes=2.5, passes_attempted=30),
}
PASS_PCT = {"ST": 76, "W": 78, "AM": 82, "CM": 87, "DM": 88, "FB": 83, "CB": 90, "GK": 72}
DEFENSIVE = {"tackles_won", "interceptions", "aerials_won", "pressures", "clearances"}


def generate_players(n: int, rng: np.random.Generator) -> pd.DataFrame:
    positions = rng.choice(list(POSITION_SHARE), size=n, p=list(POSITION_SHARE.values()))
    league = rng.choice(list(LEAGUES), size=n)
    age = np.clip(rng.normal(25.5, 4.2, n).round(), 17, 38).astype(int)
    quality = rng.normal(0, 1, n)  # niveau latent (jamais exporté)

    league_f = np.array([LEAGUES[x] for x in league])
    base = np.exp(1.2 + 0.55 * quality + 0.35 * league_f)
    age_f = np.exp(-0.08 * np.maximum(age - 24, 0)) * (1 + 0.04 * np.maximum(24 - age, 0))
    value = np.clip(base * age_f * rng.lognormal(0, 0.35, n), 0.2, 150).round(1)

    clubs = [f"{lg[:3].upper()} Club {rng.integers(1, 9):02d}" for lg in league]
    return pd.DataFrame({
        "player_id": [f"P{i:04d}" for i in range(1, n + 1)],
        "player_name": [f"{rng.choice(FIRST)} {rng.choice(LAST)}" for _ in range(n)],
        "age": age,
        "nationality": rng.choice(NATIONALITIES, n),
        "club": clubs,
        "league": league,
        "position": positions,
        "preferred_foot": rng.choice(["Right", "Left", "Both"], n, p=[.7, .22, .08]),
        "height_cm": np.clip(rng.normal([HEIGHT[p] for p in positions], 5), 160, 205).round().astype(int),
        "market_value_m": value,
        "contract_end_year": 2026 + rng.integers(0, 6, n),
        "latent_quality": quality,
    })


def generate_season_stats(players: pd.DataFrame, season: str, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for p in players.itertuples():
        q = p.latent_quality
        minutes = int(np.clip(rng.normal(1900, 800), 90, 3420))
        n90 = minutes / 90
        matches = max(1, round(minutes / rng.uniform(70, 88)))
        f_off = float(np.clip(1 + 0.18 * q + rng.normal(0, 0.10), 0.4, 1.9))
        f_def = float(np.clip(1 + 0.10 * q + rng.normal(0, 0.10), 0.5, 1.6))
        base = BASE[p.position]

        def stat(name, base=base, n90=n90, f_off=f_off, f_def=f_def):
            f = f_def if name in DEFENSIVE else f_off
            return base[name] * f * rng.lognormal(0, 0.15) * n90

        xg, xa = stat("xg"), stat("xa")
        passes = int(rng.poisson(stat("passes_attempted")))
        pct = float(np.clip(PASS_PCT[p.position] + 2 * q + rng.normal(0, 2), 55, 97))
        row = {
            "player_id": p.player_id, "season": season, "minutes": minutes, "matches": matches,
            "goals": int(rng.poisson(max(xg, 0) * rng.normal(1, 0.12))),
            "assists": int(rng.poisson(max(xa, 0) * rng.normal(1, 0.12))),
            "xg": round(xg, 2), "xa": round(xa, 2),
            "passes_attempted": passes, "passes_completed": round(passes * pct / 100),
        }
        for c in ["shots", "key_passes", "progressive_passes", "dribbles_won", "tackles_won",
                  "interceptions", "aerials_won", "pressures", "clearances", "progressive_carries"]:
            row[c] = int(rng.poisson(stat(c)))

        if p.position == "GK":
            sot = int(rng.poisson(4.0 * n90 * rng.uniform(0.85, 1.15)))
            save_p = float(np.clip(0.70 + 0.03 * q + rng.normal(0, 0.02), 0.55, 0.85))
            saves = int(rng.binomial(sot, save_p))
            row.update(saves=saves, shots_on_target_against=sot, goals_conceded=sot - saves,
                       psxg=round(sot * 0.30 * rng.normal(1, 0.05), 2))
        else:
            row.update(saves=0, shots_on_target_against=0, goals_conceded=0, psxg=0.0)
        rows.append(row)
    return pd.DataFrame(rows)


def generate_dataset(n_players: int, season: str, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    players = generate_players(n_players, rng)
    stats = generate_season_stats(players, season, rng)
    return players.drop(columns="latent_quality"), stats
