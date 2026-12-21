# Reprendre Journal AVF

1. Ouvrir la racine du dépôt. Exécuter `git status --short --branch` et `git log --all --oneline --decorate -12` ; ne pas supposer que `main` contient la dernière version.
2. Lire [README.md](README.md), [CHANGELOG.md](CHANGELOG.md) et [docs/DEVELOPPEMENT.md](docs/DEVELOPPEMENT.md). Partir de `main`, qui contient la `v0.8.0`. Utiliser le tag `v0.8.0` pour retrouver exactement le code de l’APK livré.
3. Travailler sur une branche dédiée. Préserver les changements déjà présents, ne pas réécrire les tags, et ne pas fusionner vers `main` ni pousser ou publier sans accord explicite. Mettre à jour le changelog et noter les tests réellement exécutés.

## Invariants

- Journal personnel, hors ligne, sans compte ni télémétrie. Ne pas ajouter de permission Internet. Les widgets n’affichent et n’écrivent aucune donnée de santé ; le widget « Crise en cours » ouvre seulement l’app, qui enregistre le début.
- Préserver la saisie rapide et la lecture des données et sauvegardes des versions antérieures. Tester les mises à jour **par-dessus** l’ancienne version, hors ligne, sur un émulateur jetable. Ne pas changer l’identifiant `local.journalavf`, l’origine WebView ou la clé de signature sans plan explicite.
- Un jour non renseigné n’est jamais un jour confirmé sans crise. Ne pas interpréter le journal comme un diagnostic ou une mesure d’efficacité clinique. Le partage de l’annexe et des notes est volontaire.
- Utiliser uniquement des données fictives pour tester, documenter ou déléguer. Ne pas ajouter à Git ni envoyer à un prestataire des fiches, captures personnelles, sauvegardes, PDF de consultation ou secrets. Si délégation à DeepSeek demandée pour ce projet, utiliser son API native (`api.deepseek.com`), pas OpenRouter ; aucune clé n’est requise pour construire ou utiliser l’app.
