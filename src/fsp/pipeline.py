"""Pipeline complet : données -> nettoyage -> scoring -> exports CSV pour Power BI."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import etl, scoring
from .config import ROOT, load_config
from .data_generation import generate_dataset


def run(config_path: str | None = None, source: str = "synthetic") -> dict[str, pd.DataFrame]:
    cfg = load_config(config_path)
    raw_dir = ROOT / cfg["paths"]["raw"]
    out_dir = ROOT / cfg["paths"]["processed"]
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Ingestion
    if source == "synthetic":
        players, stats = generate_dataset(cfg["synthetic"]["n_players"], cfg["season"], cfg["seed"])
    elif source == "csv":
        players = pd.read_csv(raw_dir / "players.csv")
        stats = pd.read_csv(raw_dir / "player_season_stats.csv")
    else:
        raise ValueError("source doit être 'synthetic' ou 'csv'")

    # 2. Nettoyage + métriques par 90
    df = etl.clean(players, stats, cfg["filters"]["min_minutes"])

    # 3. Scoring, hidden gems, similarité, clusters
    scores, pct_wide = scoring.compute_scores(df)
    gem_cfg = cfg["scouting"]["hidden_gem"]
    scores = scoring.flag_hidden_gems(
        df, scores, gem_cfg["min_score"], gem_cfg["max_age"], gem_cfg["max_value_percentile"]
    )
    clusters = scoring.style_clusters(df, cfg["clustering"]["n_clusters"], cfg["seed"])
    scores = scores.merge(clusters, on="player_id", how="left")

    tables = {
        "dim_player": df[etl.PLAYER_COLS].drop_duplicates("player_id"),
        "fact_player_season": df.drop(columns=[c for c in etl.PLAYER_COLS if c != "player_id"]),
        "fact_scores": scores,
        "radar_long": scoring.radar_long(pct_wide),
        "similar_players": scoring.similar_players(df, cfg["similarity"]["top_n"]),
    }

    # 4. Export (consommé par Power BI)
    for name, table in tables.items():
        table.to_csv(out_dir / f"{name}.csv", index=False, encoding="utf-8")
    return tables


def main() -> None:
    parser = argparse.ArgumentParser(description="Football Scouting Platform - pipeline")
    parser.add_argument("--config", default=None, help="Chemin du fichier config YAML")
    parser.add_argument("--source", choices=["synthetic", "csv"], default="synthetic")
    args = parser.parse_args()

    tables = run(args.config, args.source)
    print("Pipeline terminé. Tables exportées :")
    for name, t in tables.items():
        print(f"  - {name:<20} {len(t):>6} lignes")
    gems = tables["fact_scores"]["is_hidden_gem"].sum()
    print(f"Hidden gems détectés : {gems}")
    print(f"Fichiers dans : {Path('data/processed').resolve()}")


if __name__ == "__main__":
    main()
