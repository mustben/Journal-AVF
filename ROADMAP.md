# Journal AVF — Feuille de route

**Version publiée [v0.7.0](https://github.com/mustben/Journal-AVF/tree/v0.7.0)** · Mise à jour le 13 décembre 2026

La prochaine priorité est de protéger les saisies et de pouvoir récupérer le journal en cas de problème. Les versions ci-dessous sont des objectifs proposés. Leur contenu peut évoluer avec les retours d’utilisation et les tests.

| Étape | Objectif |
| --- | --- |
| [v0.7.1](#v071) | Corriger les risques de perte de données |
| [v0.8.0](#v080) | Garder une saisie rapide et fiable avec plusieurs années de données |
| [v0.9.0](#v090) | Simplifier la maintenance et automatiser les tests |
| [v0.10.0](#v0100) | Enrichir le suivi et la préparation des consultations |
| [v1.0.0](#v100) | Valider la stabilité et préparer la distribution |

**[Ajouter une idée](#idees)** · [Versions livrées](CHANGELOG.md) · [Guide de développement et de test](docs/DEVELOPPEMENT.md)

<a id="v071"></a>
## v0.7.1 — Correctifs critiques

**Développée et testée sur émulateur. Validation sur téléphone et publication en attente.**

### Saisie et dates

- [x] Protéger le bouton de démarrage contre les doubles appuis. Vérifier à 80, 250 et 600 ms que le chronomètre continue et qu’une seule crise existe.
- [x] Refuser les débuts et fins de crise dans le futur lors de la saisie, tout en gardant les anciennes fiches lisibles.
- [x] Demander confirmation pour une durée inhabituellement longue. Ne jamais inventer une heure de fin.
- [x] Conserver la date locale d’origine et le décalage horaire des nouvelles crises. Prévoir le cas des fiches anciennes dont le fuseau est inconnu. Tester un passage de Paris à Tokyo avec une crise à 23 h 30 et le lendemain déclaré sans crise.

### Sauvegarde et récupération

- [x] Permettre un export de secours du contenu brut si le journal est illisible. Protéger la confidentialité du fichier et préserver l’original.
- [x] Demander confirmation de la phrase de passe lors de la création d’une sauvegarde.
- [x] Ajouter une commande pour afficher ou masquer temporairement la phrase de passe.
- [x] Harmoniser les limites de stockage, de chiffrement, d’export et de restauration. Tester un aller-retour avec un gros journal fictif, caractères accentués compris.
- [x] Afficher un message explicite pour chaque refus d’export Android, y compris si un export est déjà en cours.

### Sécurité des tests et des mises à jour

- [x] Faire échouer les tests si le stockage de recette est absent. Supprimer le recours à la clé réelle dans [le scénario de conflit](tests/smoke.js).
- [x] Arrêter la compilation si la clé de signature est absente. Exiger une option explicite pour en créer une nouvelle.

<a id="v080"></a>
## v0.8.0 — Performances et fiabilité

- [ ] Afficher les crises et les prises par lots de 30 avec un bouton « Afficher plus ». Conserver les filtres et calculer les statistiques sur toute la période.
- [ ] Construire les listes uniquement à l’ouverture de leur écran. Mesurer les temps avant et après sur un même émulateur.
- [ ] Sauvegarder les brouillons localement et proposer leur reprise après un retour arrière ou une recréation de l’activité Android.
- [ ] Conserver le dernier état valide et permettre sa récupération sans écraser automatiquement le journal courant.
- [ ] Afficher la date de la dernière sauvegarde vérifiée et le temps écoulé depuis celle-ci.
- [ ] Mémoriser la période d’analyse sans réactiver les options de partage sensibles.
- [ ] Séparer les symptômes des notes libres dans les nouvelles fiches et le PDF. Préserver le texte des anciennes fiches en cas d’ambiguïté.
- [ ] Vérifier les confirmations sur Android et utiliser des dialogues natifs identifiés « Journal AVF ».
- [ ] Aligner les libellés accessibles sur les tags et les dates visibles, puis corriger la hiérarchie des titres.
- [ ] Afficher le numéro de version dans Réglages.
- [ ] Harmoniser les indicateurs de durée ou expliquer clairement la différence entre moyenne et médiane.

<a id="v090"></a>
## v0.9.0 — Maintenance et automatisation

- [ ] Séparer HTML, CSS et JavaScript en sources lisibles, puis assembler une application autonome fonctionnant hors ligne.
- [ ] Retirer les styles inutilisés et isoler les calculs de dates, de fusion et de statistiques pour les tester séparément.
- [ ] Préparer un stockage à écriture atomique. Migrer une copie, contrôler son intégrité et conserver un retour possible à l’état précédent.
- [ ] Documenter les migrations de format et tester la lecture de chaque génération de sauvegarde.
- [ ] Automatiser les scénarios navigateur avec un stockage isolé et remplacer les délais Android fixes par des attentes sur condition.
- [ ] Exécuter les tests automatisés dans GitHub Actions avec des données fictives et sans clé de production.
- [ ] Construire dans un dossier temporaire propre pour exclure les anciennes classes et ressources. Préserver le SDK, le JDK et les émulateurs présents dans `build/`.
- [ ] Nommer automatiquement l’APK selon la version du manifeste et vérifier la reproductibilité de la compilation.
- [ ] Décliner le logo B3 en icône adaptative Android.
- [ ] Préparer la cible Android 35, l’affichage bord à bord et les couleurs des barres système dans chaque thème.
- [ ] Restreindre les scripts autorisés par la WebView et tester l’affichage des textes importés comme texte simple.

<a id="v0100"></a>
## v0.10.0 — Suivi et consultations

- [ ] Déclarer le début et la fin des épisodes de crises et comparer les périodes renseignées.
- [ ] Noter et filtrer les facteurs associés déclarés sans en déduire de causalité.
- [ ] Ajouter un journal du sommeil facultatif.
- [ ] Proposer la période « Depuis la dernière consultation » dans le PDF.
- [ ] Enrichir le résumé avec les crises par jour renseigné, le maximum quotidien, les durées extrêmes, les côtés et les symptômes. Afficher les bases de calcul.
- [ ] Permettre d’inclure les prises associées à chaque fiche dans le PDF avec accord explicite.
- [ ] Exporter les données sélectionnées au format CSV.
- [ ] Proposer des rappels locaux et facultatifs de sauvegarde.
- [ ] Étudier un verrouillage biométrique facultatif compatible avec la saisie rapide.
- [ ] Ajouter des raccourcis par appui long sur l’icône, sans exposer de données personnelles.

<a id="v100"></a>
## v1.0.0 — Validation et distribution

- [ ] Réaliser un audit final de confidentialité, d’accessibilité et de robustesse.
- [ ] Tester plusieurs années fictives, dont 5 000 crises et 10 000 prises. Mesurer l’ouverture, la saisie, la recherche et la sauvegarde.
- [ ] Vérifier les migrations, les changements d’heure et de fuseau, les arrêts forcés et la récupération après écriture interrompue.
- [ ] Vérifier les PDF réellement enregistrés sur plusieurs versions Android et compléter le guide utilisateur.
- [ ] Décider de la licence et de la diffusion des APK avec le propriétaire du dépôt.
- [ ] Si la diffusion est approuvée, joindre l’APK signé et son empreinte SHA-256 à chaque GitHub Release.

<a id="idees"></a>
## Ajouter une idée et tenir la liste à jour

Ajouter une ligne ici lorsqu’une idée n’a pas encore de version cible. Décrire le besoin et un moyen simple de vérifier le résultat. Utiliser uniquement des exemples fictifs, y compris dans les tickets GitHub.

```markdown
- [ ] Fonction proposée — usage attendu. Vérification possible. [Ticket éventuel](URL)
```

1. Déplacer la ligne dans la version visée lorsque la priorité est décidée.
2. Cocher la case après vérification. Pour une mise à jour Android, tester hors ligne par-dessus la version précédente sur un émulateur jetable.
3. À la publication, consigner les changements et les tests réellement exécutés dans le [changelog](CHANGELOG.md), puis retirer les tâches livrées et reclasser celles qui restent.

### Idées et décisions sans version cible

- [ ] Confirmer l’identité Git et l’adresse GitHub de contribution pour les prochains commits, sans réécrire les versions publiées.
- [ ] Étudier des sauvegardes locales automatiques chiffrées avec plusieurs générations récupérables.

**Principes permanents.** Préserver la saisie rapide, le fonctionnement hors ligne sans compte ni télémétrie et la lecture des sauvegardes antérieures. Le widget ne lit, n’affiche et n’écrit aucune donnée de santé. Un jour vide reste inconnu. Les statistiques sont descriptives. Le partage de l’annexe et des notes reste volontaire.
