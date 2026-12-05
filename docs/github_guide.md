# Intégrer le projet dans GitHub

## 1. Prérequis
- Compte GitHub, Git installé (`git --version`).
- Identité Git : `git config --global user.name "Votre Nom"` et `git config --global user.email "vous@exemple.com"`.

## 2. Initialiser le dépôt local
```bash
cd football-scouting-platform
git init -b main
git add .
git status                      # vérifier qu'aucun fichier sensible/volumineux n'est inclus
git commit -m "feat: initial commit - football analytics & scouting platform"
```

## 3. Créer le dépôt distant et pousser
**Option A — GitHub CLI**
```bash
gh auth login
gh repo create football-scouting-platform --public --source=. --remote=origin --push
```
**Option B — Interface web**
1. github.com > **New repository** > nom `football-scouting-platform` (sans README/.gitignore, déjà présents).
2. Puis :
```bash
git remote add origin https://github.com/<votre-user>/football-scouting-platform.git
git push -u origin main
```
(Authentification : Personal Access Token ou SSH ; mot de passe de compte non accepté.)

## 4. Workflow de travail recommandé
```bash
git switch -c feature/ajout-metriques-gardiens
# ... modifications ...
pytest -q && ruff check src tests
git add -A && git commit -m "feat(scoring): métriques avancées gardiens"
git push -u origin feature/ajout-metriques-gardiens
```
Ouvrir une **Pull Request** vers `main` : la CI (`.github/workflows/ci.yml`) lance lint + tests + pipeline
sur Python 3.10-3.12. Convention de messages : `feat:`, `fix:`, `docs:`, `test:`, `chore:`.

## 5. Protéger `main` (Settings > Branches > Add rule)
Exiger une PR et le succès du check `test` avant fusion.

## 6. Power BI dans le dépôt
- Dossier `powerbi/` : `theme.json`, `measures.dax`, `power_query.m` (versionnables tels quels).
- Ajouter votre rapport : `powerbi/football_scouting.pbix` (+ **Git LFS** si > 50 Mo :
  `git lfs install && git lfs track "*.pbix"` puis commiter `.gitattributes`).
- Ou, mieux, enregistrer en **.pbip** (cf. `powerbi_guide.md` §7).
- Ajouter des captures dans `docs/img/` et les référencer dans le README.

## 7. Soigner la vitrine du dépôt
- **About** : description, topics (`football-analytics`, `scouting`, `power-bi`, `python`, `data-analysis`).
- Badge CI dans le README :
  `![CI](https://github.com/<user>/football-scouting-platform/actions/workflows/ci.yml/badge.svg)`
- **Release** : `git tag v1.0.0 && git push --tags`, puis *Releases > Draft a new release*.
- Épingler le dépôt sur votre profil.

## 8. Données et licences
Ne commitez jamais de données sous licence restrictive (Opta, Wyscout, FBref scrapé…). `data/raw/` est
ignoré par `.gitignore` ; documentez plutôt comment les obtenir. Les données de `data/processed/` fournies
ici sont **synthétiques** et peuvent être versionnées.
