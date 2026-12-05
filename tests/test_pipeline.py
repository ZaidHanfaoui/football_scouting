import numpy as np
import pytest

from fsp import etl, scoring
from fsp.data_generation import generate_dataset


@pytest.fixture(scope="module")
def df():
    players, stats = generate_dataset(300, "2025/26", 1)
    return etl.clean(players, stats, 900)


def test_weights_sum_to_one():
    for pos, w in scoring.WEIGHTS.items():
        assert abs(sum(w.values()) - 1) < 1e-9, pos


def test_clean_filters_and_no_nan(df):
    assert (df["minutes"] >= 900).all()
    feats = scoring.all_features()
    assert not df[feats].isna().any().any()


def test_invalid_position_rejected():
    players, stats = generate_dataset(30, "2025/26", 1)
    players.loc[0, "position"] = "XX"
    with pytest.raises(ValueError):
        etl.clean(players, stats, 0)


def test_scores_range(df):
    scores, _ = scoring.compute_scores(df)
    assert scores["scouting_score"].between(0, 100).all()
    assert scores["player_id"].is_unique


def test_similarity_excludes_self_and_same_position(df):
    sim = scoring.similar_players(df, 3)
    assert (sim["player_id"] != sim["similar_player_id"]).all()
    pos = df.set_index("player_id")["position"]
    assert (pos[sim["player_id"]].values == pos[sim["similar_player_id"]].values).all()
    assert sim["similarity"].le(1.0 + 1e-9).all()


def test_clusters_and_hidden_gems(df):
    scores, _ = scoring.compute_scores(df)
    gems = scoring.flag_hidden_gems(df, scores, 70, 24, 0.6)
    assert gems["is_hidden_gem"].dtype == bool
    cl = scoring.style_clusters(df, 3, 42)
    assert {"style_cluster", "pca_x", "pca_y"} <= set(cl.columns)
    assert np.isfinite(cl[["pca_x", "pca_y"]].to_numpy()).all()
