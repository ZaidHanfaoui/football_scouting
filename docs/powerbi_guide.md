# Guide Power BI

> Le fichier `.pbix` est un binaire qui ne se génère pas depuis Python : suivez ce guide pour le
> construire en ~45 min à partir des CSV de `data/processed/`.

## 1. Préparer les données
```bash
pip install -e ".[dev]"
fsp-pipeline            # génère data/processed/*.csv
```

## 2. Importer dans Power BI Desktop
1. **Accueil > Transformer les données > Gérer les paramètres > Nouveau** : `DataPath` (texte) =
   chemin absolu de `data/processed`.
2. Créer une requête par CSV avec `powerbi/power_query.m` (5 tables).
3. Vérifier les types (voir commentaires du fichier), puis **Fermer et appliquer**.
4. **Affichage > Thèmes > Parcourir** : importer `powerbi/theme.json`.

## 3. Modèle en étoile (vue Modèle)

| De (1) | Vers (*) | Statut |
|---|---|---|
| `dim_player[player_id]` | `fact_player_season[player_id]` | Active |
| `dim_player[player_id]` | `fact_scores[player_id]` | Active |
| `dim_player[player_id]` | `radar_long[player_id]` | Active |
| `dim_player[player_id]` | `similar_players[player_id]` | Active |
| `dim_player[player_id]` | `similar_players[similar_player_id]` | **Inactive** (via `USERELATIONSHIP`) |

Direction du filtre : unique (dim → faits). Masquer les colonnes techniques (`player_id` des faits).

## 4. Mesures
Créer une table vide `_Measures` et coller le contenu de `powerbi/measures.dax`.
Ajouter aussi la table déconnectée `Metric Selector` (commentaire dans le fichier) pour la métrique dynamique.

## 5. Pages du rapport

**Page 1 — Vue d'ensemble**
Cartes : `Players`, `Avg Age`, `Avg Scouting Score`, `Hidden Gems`, `Total Market Value (M€)`.
Segments : ligue, club, poste, tranche d'âge. Histogramme du score par poste ; nuage de points
valeur marchande (X) × score (Y), couleur = poste.

**Page 2 — Shortlist / Hidden gems**
Tableau (joueur, club, poste, âge, valeur, score, `Value For Money`) filtré sur `is_hidden_gem = True`,
tri par score. Mise en forme conditionnelle (barres de données) sur le score. Info-bulle de rapport avec le radar.

**Page 3 — Profil joueur (drill-through)**
Page cachée avec drill-through sur `dim_player[player_name]`. Radar des percentiles :
Power BI n'a pas de radar natif → visuel **Radar Chart** (AppSource) ou **Deneb** (Vega-Lite).
Axe = `radar_long[metric]` (trié par `metric_order`), valeur = `Radar Percentile`.
À côté : `Goals per 90`, `xG per 90`, `Goals - xG`, `Pass Completion %`.

**Page 4 — Joueurs similaires & styles**
Sélection d'un joueur (segment) → tableau `similar_players` (nom via `Similar Player Name`, `Similarity`).
Nuage `pca_x` × `pca_y` coloré par `style_cluster`, filtré par poste.

## 6. Bonnes pratiques
- Un segment de **poste** doit toujours être visible : les comparaisons inter-postes n'ont pas de sens.
- Fixer des signets (« Vue scouting », « Vue direction sportive »).
- Publier sur Power BI Service pour partager ; actualisation planifiée via passerelle si les CSV sont locaux.
- Exporter 3 captures d'écran dans `docs/img/` pour le README.

## 7. Versionner le rapport avec Git
- Simple : commiter le `.pbix` (binaire, pas de diff lisible, garder < 100 Mo). Activer **Git LFS** au-delà.
- Recommandé : **Projet Power BI (.pbip)** — *Fichier > Options > Fonctionnalités d'évaluation > Enregistrer
  en tant que projet Power BI*. Le rapport est alors décomposé en fichiers texte (PBIR / TMDL) avec des diffs lisibles.
