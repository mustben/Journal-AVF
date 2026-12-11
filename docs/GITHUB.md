# Préparer une publication GitHub

Le projet est local. Ce guide n’autorise pas à le publier. Commencer de préférence par un dépôt **privé**, vide (sans README ou licence générés automatiquement), puis décider séparément d’une éventuelle ouverture publique.

## Contrôles préalables

- Vérifier les fichiers **et l’historique** des références destinées à être poussées : aucun export de consultation, donnée réelle, capture personnelle, `.avf`, `.env`, fichier de clé ou APK non décidé. Ne jamais utiliser un lien de dépôt contenant un jeton.
- Vérifier les adresses des auteurs/committers et des tags (`git log --all --format="%an <%ae> | %cn <%ce>"`, `git for-each-ref --format="%(refname:short) %(taggeremail)" refs/tags`). Configurer son adresse `noreply` officielle GitHub pour les futurs commits si l’on veut garder son adresse privée. Ne pas réécrire l’historique existant automatiquement.
- Vérifier les droits sur le code et les ressources avant publication. Aucune licence n’a été choisie : ne pas ajouter de licence open source au nom du propriétaire sans décision explicite.
- Aucun APK ni secret de signature ne doit être commité. Si une release binaire est souhaitée, joindre l’APK signé séparément après validation ; garder la clé existante hors Git et hors GitHub.

## Publier explicitement la branche de reprise

Après avoir créé le dépôt privé et vérifié son propriétaire, exécuter depuis la racine, en remplaçant `VOTRE-COMPTE` par le bon compte. Ces commandes sont des exemples et n’ont pas été exécutées :

```bash
git status --short --branch
git remote -v
git remote add origin https://github.com/VOTRE-COMPTE/Journal-AVF.git
git push -u origin main
git push origin tag v0.3.0
```

Si `origin` existe déjà, vérifier sa destination avant toute action plutôt que de l’écraser. Ne pas utiliser `--all`, `--mirror` ou `--force` pour publier. Sur GitHub, vérifier que les bons fichiers sont visibles sur `main` et que cette branche est la branche par défaut. Le tag `v0.3.0` pointe sur le code livré ; la documentation de passation est sur `main`, dans des commits ultérieurs.
