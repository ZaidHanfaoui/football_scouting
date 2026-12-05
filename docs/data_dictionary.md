# Dictionnaire de données

## Entrées (mode `--source csv`, dossier `data/raw/`)

### `players.csv` — 1 ligne par joueur
| Colonne | Type | Description |
|---|---|---|
| player_id | texte | Identifiant unique |
| player_name | texte | Nom |
| age | entier | Âge |
| nationality | texte | Nationalité |
| club, league | texte | Club et championnat |
| position | texte | `GK, CB, FB, DM, CM, AM, W, ST` |
| preferred_foot | texte | Right / Left / Both |
| height_cm | entier | Taille |
| market_value_m | décimal | Valeur marchande en M€ |
| contract_end_year | entier | Année de fin de contrat |

### `player_season_stats.csv` — 1 ligne par joueur et par saison (totaux de saison)
`player_id, season, minutes, matches, goals, assists, xg, xa, shots, key_passes, progressive_passes,
passes_attempted, passes_completed, dribbles_won, tackles_won, interceptions, aerials_won, pressures,
clearances, progressive_carries, saves, shots_on_target_against, goals_conceded, psxg`
(les colonnes gardien valent 0 pour les joueurs de champ).

> Si votre source (FBref, StatsBomb, Wyscout…) nomme les colonnes autrement, ajoutez une étape de
> renommage dans `pipeline.py` avant `etl.clean`. Vérifiez les conditions d'utilisation de la source.

## Sorties (`data/processed/`, consommées par Power BI)

| Table | Grain | Contenu |
|---|---|---|
| `dim_player` | joueur | Attributs descriptifs |
| `fact_player_season` | joueur × saison | Totaux + métriques `_p90`, `pass_pct`, `save_pct`, `goals_prevented_p90`, `goals_minus_xg_p90` |
| `fact_scores` | joueur | `scouting_score` (0-100), `score_rank_in_position`, `value_for_money`, `is_hidden_gem`, `style_cluster`, `pca_x`, `pca_y` |
| `radar_long` | joueur × métrique | `metric`, `metric_order`, `percentile` (vs même poste) |
| `similar_players` | joueur × voisin | `similar_player_id`, `rank` (1 = plus proche), `similarity` (cosinus) |
