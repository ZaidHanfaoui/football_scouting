"""Radar de percentiles d'un joueur (PNG), complément Python au rapport Power BI."""
from __future__ import annotations

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .config import ROOT, load_config


def radar(player_id: str, processed_dir=None, out_path=None) -> str:
    cfg = load_config()
    d = processed_dir or ROOT / cfg["paths"]["processed"]
    players = pd.read_csv(f"{d}/dim_player.csv").set_index("player_id")
    r = pd.read_csv(f"{d}/radar_long.csv")
    r = r[r["player_id"] == player_id].sort_values("metric_order")
    if r.empty:
        raise SystemExit(f"Joueur introuvable (ou < minutes minimales): {player_id}")

    labels, values = r["metric"].tolist(), r["percentile"].tolist()
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    values, angles = values + values[:1], angles + angles[:1]

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={"polar": True})
    ax.plot(angles, values, linewidth=2, color="#1f6f4a")
    ax.fill(angles, values, alpha=0.3, color="#1f6f4a")
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 100)
    p = players.loc[player_id]
    ax.set_title(f"{p.player_name} ({p.position}, {p.club})\nPercentiles vs même poste", pad=20)

    out = out_path or ROOT / "docs" / "img" / f"radar_{player_id}.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--player-id", required=True)
    print("Radar sauvegardé :", radar(ap.parse_args().player_id))


if __name__ == "__main__":
    main()
