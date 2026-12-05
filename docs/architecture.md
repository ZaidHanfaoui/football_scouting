# Architecture & méthodologie

```
Sources (CSV / API / synthétique)
        │
        ▼
 src/fsp/data_generation.py  ──►  players, stats (bruts)
        │
        ▼
 src/fsp/etl.py        validation, filtre minutes, métriques par 90
        │
        ▼
 src/fsp/scoring.py    percentiles par poste → score, hidden gems,
                       similarité cosinus, clusters KMeans + PCA, radar
        │
        ▼
 data/processed/*.csv  (modèle en étoile)
        │
        ▼
 Power BI (Power Query → modèle → DAX → rapport 4 pages)
```

## Méthodologie du score de scouting

1. **Normalisation par 90 minutes** : permet de comparer des joueurs au temps de jeu différent.
   Seuil par défaut : 900 minutes (≈ 10 matchs) pour limiter le bruit statistique.
2. **Percentile par poste** : chaque métrique est classée (0-100) *au sein du même poste*, car un
   défenseur central et un ailier ne se comparent pas sur les mêmes volumes.
3. **Score pondéré** : somme des percentiles × poids du poste (`scoring.WEIGHTS`, chaque poste somme à 1).
4. **Hidden gem** : score ≥ 70, âge ≤ 24 ans, valeur marchande ≤ 60e percentile du poste
   (paramétrable dans `config/config.yaml`).
5. **Joueurs similaires** : distance cosinus sur les métriques du poste, standardisées puis pondérées.
6. **Style de jeu** : KMeans (k=3 par poste) sur les mêmes métriques ; PCA 2D pour la visualisation.

## Limites (à mentionner dans un rapport ou un entretien)
- Données **synthétiques** par défaut : les conclusions n'ont pas de valeur sportive réelle.
- Les percentiles ne tiennent pas compte de la force du championnat ni du contexte tactique.
- Les pondérations sont des choix d'analyste, pas des paramètres appris.
- Un échantillon d'une saison est instable : privilégier plusieurs saisons pour de vraies décisions.

## Pistes d'évolution
Ajustement par force de championnat, modèle xG maison, suivi multi-saisons, ingestion API,
app Streamlit, orchestration (Airflow / GitHub Actions planifié), stockage SQL.
