# Préparer une publication GitHub

Le dépôt distant `origin` est [mustben/Journal-AVF](https://github.com/mustben/Journal-AVF). La branche de référence est `main`. Le tag `v0.5.0` identifie la version testée. Toute nouvelle publication nécessite un accord explicite.

## Contrôles préalables

- Vérifier les fichiers **et l’historique** des références destinées à être poussées : aucun export de consultation, donnée réelle, capture personnelle, `.avf`, `.env`, fichier de clé ou APK non décidé. Ne jamais utiliser un lien de dépôt contenant un jeton.
- Vérifier les adresses des auteurs/committers et des tags (`git log --all --format="%an <%ae> | %cn <%ce>"`, `git for-each-ref --format="%(refname:short) %(taggeremail)" refs/tags`). Configurer son adresse `noreply` officielle GitHub pour les futurs commits si l’on veut garder son adresse privée. Ne pas réécrire l’historique existant automatiquement.
- Vérifier les droits sur le code et les ressources avant publication. Aucune licence n’a été choisie : ne pas ajouter de licence open source au nom du propriétaire sans décision explicite.
- Aucun APK ni secret de signature ne doit être commité. Si une release binaire est souhaitée, joindre l’APK signé séparément après validation ; garder la clé existante hors Git et hors GitHub.

## Publier une version approuvée

Vérifier la destination avec `git remote -v`, puis contrôler les commits à envoyer et la disponibilité du nouveau tag. Après intégration locale sur `main`, envoyer ensemble la branche et le nouveau tag. Exemple pour la version 0.5.0 uniquement.

```bash
git push --atomic origin main refs/tags/v0.5.0
git ls-remote origin refs/heads/main refs/tags/v0.5.0
```

Ne pas utiliser `--all`, `--mirror` ou `--force`. Ne jamais déplacer un tag existant.
