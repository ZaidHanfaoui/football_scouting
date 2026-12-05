"""Scoring de scouting par poste, similarité, clusters de style et "hidden gems"."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler

# Pondérations par poste (chaque ligne somme à 1). À ajuster selon le profil recherché.
WEIGHTS: dict[str, dict[str, float]] = {
    "ST": {"goals_p90": .20, "xg_p90": .25, "shots_p90": .10, "xa_p90": .10,
           "dribbles_won_p90": .10, "aerials_won_p90": .10, "pressures_p90": .15},
    "W": {"xg_p90": .15, "goals_p90": .10, "xa_p90": .20, "key_passes_p90": .15,
          "dribbles_won_p90": .20, "progressive_carries_p90": .20},
    "AM": {"xa_p90": .25, "key_passes_p90": .20, "xg_p90": .15, "progressive_passes_p90": .15,
           "dribbles_won_p90": .10, "pass_pct": .05, "pressures_p90": .10},
    "CM": {"progressive_passes_p90": .25, "progressive_carries_p90": .15, "key_passes_p90": .15,
           "pass_pct": .15, "tackles_won_p90": .10, "interceptions_p90": .10, "pressures_p90": .10},
    "DM": {"tackles_won_p90": .20, "interceptions_p90": .20, "pressures_p90": .15, "pass_pct": .15,
           "progressive_passes_p90": .20, "aerials_won_p90": .10},
    "FB": {"progressive_carries_p90": .20, "key_passes_p90": .15, "xa_p90": .15,
           "tackles_won_p90": .15, "interceptions_p90": .15, "dribbles_won_p90": .10,
           "progressive_passes_p90": .10},
    "CB": {"aerials_won_p90": .20, "clearances_p90": .15, "interceptions_p90": .20,
           "tackles_won_p90": .15, "pass_pct": .15, "progressive_passes_p90": .15},
    "GK": {"save_pct": .35, "goals_prevented_p90": .40, "pass_pct": .10,
           "progressive_passes_p90": .15},
}

LABELS = {
    "goals_p90": "Buts/90", "xg_p90": "xG/90", "xa_p90": "xA/90", "shots_p90": "Tirs/90",
    "key_passes_p90": "Passes clés/90", "progressive_passes_p90": "Passes prog./90",
    "progressive_carries_p90": "Conduites prog./90", "dribbles_won_p90": "Dribbles réussis/90",
    "tackles_won_p90": "Tacles gagnés/90", "interceptions_p90": "Interceptions/90",
    "aerials_won_p90": "Duels aériens/90", "pressures_p90": "Pressings/90",
    "clearances_p90": "Dégagements/90", "pass_pct": "% passes réussies",
    "save_pct": "% arrêts", "goals_prevented_p90": "Buts évités/90",
}


def all_features() -> list[str]:
    return sorted({f for w in WEIGHTS.values() for f in w})


def compute_scores(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Percentiles par poste -> score de scouting (0-100).

    Retourne (scores, percentiles_wide).
    """
    feats = all_features()
    pct = df.groupby("position")[feats].rank(pct=True) * 100
    pct.columns = [f"{c}_pct" for c in feats]
    pct = pct.round(1)

    scores = df[["player_id", "position"]].copy()
    scores["scouting_score"] = 0.0
    for pos, weights in WEIGHTS.items():
        m = df["position"] == pos
        scores.loc[m, "scouting_score"] = sum(pct.loc[m, f"{f}_pct"] * w for f, w in weights.items())
    scores["scouting_score"] = scores["scouting_score"].round(1)
    scores["score_rank_in_position"] = (
        scores.groupby("position")["scouting_score"].rank(ascending=False, method="min").astype(int)
    )
    return scores.drop(columns="position"), pd.concat([df[["player_id", "position"]], pct], axis=1)


def flag_hidden_gems(df: pd.DataFrame, scores: pd.DataFrame, min_score: float, max_age: int,
                     max_value_percentile: float) -> pd.DataFrame:
    """Joueurs performants, jeunes et relativement peu chers pour leur poste."""
    out = scores.merge(df[["player_id", "position", "age", "market_value_m"]], on="player_id")
    value_pct = out.groupby("position")["market_value_m"].rank(pct=True)
    out["value_for_money"] = (out["scouting_score"] / out["market_value_m"]).round(2)
    out["is_hidden_gem"] = (
        (out["scouting_score"] >= min_score) & (out["age"] <= max_age)
        & (value_pct <= max_value_percentile)
    )
    return out[["player_id", "scouting_score", "score_rank_in_position",
                "value_for_money", "is_hidden_gem"]]


def radar_long(pct_wide: pd.DataFrame) -> pd.DataFrame:
    """Format long (player_id, metric, percentile) pour les radars Power BI."""
    parts = []
    for pos, weights in WEIGHTS.items():
        sub = pct_wide[pct_wide["position"] == pos]
        for i, f in enumerate(weights, 1):
            parts.append(pd.DataFrame({
                "player_id": sub["player_id"], "metric": LABELS[f],
                "metric_order": i, "percentile": sub[f"{f}_pct"],
            }))
    return pd.concat(parts, ignore_index=True)


def similar_players(df: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    """Top-N joueurs les plus proches (similarité cosinus) au sein du même poste."""
    rows = []
    for pos, weights in WEIGHTS.items():
        sub = df[df["position"] == pos].reset_index(drop=True)
        if len(sub) < 2:
            continue
        X = StandardScaler().fit_transform(sub[list(weights)])
        X = X * np.sqrt(np.array(list(weights.values())))
        sim = cosine_similarity(X)
        np.fill_diagonal(sim, -np.inf)
        k = min(top_n, len(sub) - 1)
        idx = np.argsort(-sim, axis=1)[:, :k]
        for i in range(len(sub)):
            for rank, j in enumerate(idx[i], 1):
                rows.append((sub.at[i, "player_id"], sub.at[j, "player_id"], rank,
                             round(float(sim[i, j]), 4)))
    return pd.DataFrame(rows, columns=["player_id", "similar_player_id", "rank", "similarity"])


def style_clusters(df: pd.DataFrame, n_clusters: int = 3, seed: int = 42) -> pd.DataFrame:
    """Clusters de style de jeu (KMeans) + projection PCA 2D par poste."""
    parts = []
    for pos, weights in WEIGHTS.items():
        sub = df[df["position"] == pos].reset_index(drop=True)
        if len(sub) < 3:
            continue
        X = StandardScaler().fit_transform(sub[list(weights)])
        k = min(n_clusters, len(sub))
        labels = KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(X)
        xy = PCA(n_components=2, random_state=seed).fit_transform(X)
        parts.append(pd.DataFrame({
            "player_id": sub["player_id"],
            "style_cluster": [f"{pos}-{lab + 1}" for lab in labels],
            "pca_x": xy[:, 0].round(3), "pca_y": xy[:, 1].round(3),
        }))
    return pd.concat(parts, ignore_index=True)
