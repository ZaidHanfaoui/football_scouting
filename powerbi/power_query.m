// =====================================================================
// Power Query (M) - Chargement des CSV générés par le pipeline Python
// 1) Accueil > Transformer les données > Gérer les paramètres > Nouveau
//    Nom : DataPath   Type : Texte
//    Valeur : C:\chemin\vers\football-scouting-platform\data\processed
// 2) Pour chaque table, nouvelle requête vide > Éditeur avancé > coller et changer le nom du fichier
// =====================================================================

let
    Source   = Csv.Document(
                   File.Contents(DataPath & "\dim_player.csv"),
                   [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers  = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Headers, {
                   {"age", Int64.Type}, {"height_cm", Int64.Type},
                   {"market_value_m", type number}, {"contract_end_year", Int64.Type}})
in
    Typed

// Autres tables : fact_player_season.csv, fact_scores.csv, radar_long.csv, similar_players.csv
// Astuce : Table.TransformColumnTypes pour fact_scores -> is_hidden_gem en type logique (True/False),
// scouting_score / value_for_money / pca_x / pca_y en nombre décimal.
