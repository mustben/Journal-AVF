# Journal des versions

## [Non publié]

## [0.9.0] — 21 décembre 2026

- Nouveau widget Android **Journal AVF · Crise en cours** (« ＋ Crise »). Un appui ouvre l’app et lance le chrono à l’heure de l’appui. Si une crise est déjà en cours, l’app s’ouvre dessus sans rien modifier. Un bouton **Annuler** retire le début. Le widget existant ne change pas. Les widgets ne lisent ni n’affichent aucune donnée ; seule l’app enregistre. Aucune permission ajoutée, format de stockage inchangé.
- Le début passe par une activité invisible non exportée : une autre app ne peut pas créer de crise dans le journal.
- Glisser le doigt vers la gauche ou la droite passe d’un écran à l’autre, dans l’ordre de la barre du bas. L’écran suit le doigt, avec le suivant à côté ; un geste court et lent revient en place. Le geste est ignoré pendant une saisie, une restauration ou un choix de partage, pour ne rien perdre.
- Android : l’app reste en mode portrait.
- Réglages affiche le numéro de version en bas de l’écran. La construction Android s’arrête si ce texte ne correspond pas au `versionName` du manifeste.

### Corrections

- **Annuler** après un début lancé par le widget rétablit aussi la déclaration « aucune crise » du jour.
- Un appui sur un widget conserve la fiche, la prise ou le rendez-vous en cours de saisie. Le widget « Crise en cours » enregistre quand même le début.
- Android : après un échec d’écriture, l’app affiche « Impossible d’enregistrer » et peut enregistrer à nouveau dès que le stockage le permet. Auparavant, elle signalait à tort un changement dans une autre fenêtre et refusait tout jusqu’au redémarrage.
- Fiche de crise : déplacer une prise à l’heure d’une autre prise du même traitement demande toujours confirmation. Un doublon déjà accepté ne redemande rien.
- Réordonner ou épingler un favori ne retire plus l’épingle des favoris archivés du même type.
- Restauration avec deux crises en cours : le choix de la crise à garder n’est plus effacé quand un autre choix change.
- En voyage, le changement de fuseau ne compte plus comme un changement de jour : une crise courte se termine directement.

### Tests et documentation

- Nouveau scénario `tests/details.js`, lancé par `tests/android_launch.py --details`.
- Nouveau scénario `tests/navigation.js`, lancé par `tests/android_launch.py --navigation`.
- Feuille de route : le chantier de maintenance prévu en 0.9.0 passe en 0.10.0.

### Vérifications de la version 0.9.0 (21 décembre 2026)

- `tools/build_android.py` : APK 0.9.0 (`versionCode` 11) construit, aucune permission, même certificat de signature que la 0.8.0.
- Edge sans interface, stockage de recette, données fictives : `verifyWidget()`, `verifyDetails()`, `verifyHistory()` et `verifyNavigation()` réussis.
- Deux émulateurs jetables Android 14, mode avion, mise à jour par-dessus la 0.8.0 : `tests/android_launch.py` réussi avec `--v7 --v6 --v5 --v4` sur l’un et `--critical --history --details --navigation --v3 --widget-crisis` sur l’autre. De vrais glissements, droits et légèrement en biais, changent d’écran ; l’app reste en portrait après une rotation. Le numéro affiché correspond à la version installée.
- Glissements suivis au doigt, sur les mêmes émulateurs avec 600 crises fictives : la plupart des images en 17 ms, 33 ms au plus, sauf une à 100 ms au tout premier geste. La position de la barre du bas ne change pas.
- Téléphone réel : une première construction de la 0.9.0, sans les glissements ni le mode portrait, a été installée et validée par l’utilisateur. Une deuxième, avec un changement d’écran seulement à la fin du geste, fonctionnait mais saccadait et la barre du bas tremblait vers la droite ; ce tremblement n’a pas été reproduit sur émulateur.
- Glissements suivis au doigt : essayés sur téléphone par l’utilisateur, qui les trouve fluides.
- Non testé : TalkBack.

### Vérifications du 21 décembre 2026 (corrections après relecture)

- Edge sans interface, stockage de recette, données fictives : `verifyWidget()` complété (déclaration du jour rétablie, saisies conservées) et `verifyHistory()` réussis. Le nouveau `verifyWidget()` échoue sur l’ancien code, comme attendu.
- Émulateur jetable Android 14, mode avion : `tests/android_launch.py --upgrade-from dist/Journal-AVF-v0.8.0.apk --critical --history --v7 --v6 --v5 --v4 --v3 --widget-crisis` réussi.
- Même émulateur, dossier des préférences rendu non inscriptible : échec signalé correctement, journal intact, enregistrement de nouveau possible ensuite et conservé après redémarrage.
- Défauts mineurs : `verifyDetails()` réussi dans Edge ; il échoue si l’une des quatre corrections est retirée. Suite Android ci-dessus relancée avec `--details` sur l’APK final : réussie.
- Téléphone réel, essai manuel de l’utilisateur sur l’APK final : un appui sur le widget « Crise en cours » pendant une saisie conserve la fiche, démarre la crise, et **Annuler** la retire.

### Vérifications du 21 décembre 2026 (widget de crise)

- Chromium (navigateur intégré), stockage de recette `journal-avf-smoke-only`, données fictives : `verifyWidget()` de `tests/widget.js` réussi (début à l’heure de l’appui, second appui sans effet, annulation, annulation refusée après modification, heure invalide ou trop ancienne, double appel, stockage bloqué).
- `tools/build_android.py` : APK construit, signature v2/v3 vérifiée.
- Émulateur jetable Android 14 (`google_apis`), mode avion, données fictives : `tests/android_launch.py --upgrade-from dist/Journal-AVF-v0.8.0.apk --critical --history --v7 --v6 --v5 --v4 --v3 --widget-crisis` réussi, dont le lancement réel de `CrisisStart` via `adb root`.
- Sur le même émulateur : widget posé depuis le sélecteur du lanceur. Un vrai appui app fermée démarre la crise avec le message et **Annuler**. Un second appui, app en arrière-plan, affiche « Crise déjà en cours. » sans rien modifier.
- Non testés : TalkBack sur le widget, autres lanceurs que ceux de l’émulateur et du téléphone de l’utilisateur.

### Vérifications du 17 décembre 2026

- `tools/build_android.py` refuse de construire avec un manifeste temporairement passé en 0.8.1, puis construit normalement une fois le manifeste rétabli.
- Émulateur jetable, mode avion, données fictives : `tests/android_launch.py --upgrade-from dist/Journal-AVF-v0.8.0.apk --critical --history --v7 --v6 --v5 --v4 --v3` réussi. Après la mise à jour, le lanceur vérifie que le texte affiché correspond au `versionName` installé.
- Ligne de version contrôlée à l’écran dans les thèmes ambre et clair.
- Non testés : téléphone réel, TalkBack, thème noir AMOLED et texte agrandi.

## [0.8.0] — 17 décembre 2026

- Version testée et validée par l’utilisateur.

- Historique des crises et des prises affiché par lots de 30 avec un bouton « Afficher plus ». La recherche, les filtres et les statistiques portent toujours sur toutes les fiches. Le focus passe à la première fiche ajoutée.
- Message explicite lorsqu’une limite du journal est atteinte (10 000 crises, 20 000 prises, favoris ou jours sans crise, 10 000 rendez-vous), au lieu de « Impossible d’enregistrer ». Avertissement sur l’écran Suivi à partir de 90 % d’une limite. Limites et format de stockage inchangés, pour rester lisibles par les versions précédentes.
- Nouveau scénario `tests/history.js` avec des fiches fictives.

### Vérifications du 16 décembre 2026

- Chromium (Playwright), stockage de recette `journal-avf-smoke-only`, données fictives. `tests/history.js` réussi ; il échoue sur la 0.7.1 comme attendu. `tests/smoke.js` (5 étapes), `suivi` (`legacy`, `midnight`), `verifyV3` et `verifyV4` réussis, résultats identiques à la 0.7.1 pour les autres scénarios lancés hors du lanceur Android.
- Avec 10 000 crises fictives, la saisie rapide est refusée avec le message de limite et le journal reste identique après rechargement.
- Mesure avec processeur ralenti six fois : pour 10 000 crises, ouverture de 977 à 683 ms, page de 40 979 à 1 102 éléments, retour à Suivi de 360 à 42 ms.
- Non testé : APK, mise à jour Android par-dessus la 0.7.1, lecteur d’écran réel.

### Vérifications Android du 17 décembre 2026

- APK construit avec `tools/build_android.py` et la clé existante ; certificat identique à celui de la 0.7.1. Ces essais ont utilisé le manifeste non incrémenté (`versionCode` 9).
- Émulateur jetable Android 14 (x86_64, Google APIs), mode avion, données fictives. `tests/android_launch.py --upgrade-from dist/Journal-AVF-v0.7.1.apk --critical --v7 --v6 --v5 --v4 --v3` réussi : la 0.7.1 est installée, puis le nouvel APK par-dessus, et la fiche existante est conservée.
- `verifyHistory()` de `tests/history.js` réussi dans la WebView jetable, d’abord via un script temporaire hors dépôt, puis avec la nouvelle option `--history` de `tests/android_launch.py`. La série complète `--upgrade-from dist/Journal-AVF-v0.7.1.apk --critical --history --v7 --v6 --v5 --v4 --v3` réussit ; le journal fictif est rétabli avant `--v3`.
- Vérification à la main avec 45 crises et 40 prises fictives. Dans Calendrier et dans Prises, un vrai appui sur « Afficher plus » affiche les fiches 31 à 45 et les prises 31 à 40, puis masque le bouton. Le focus passe au premier élément ajouté. Le bouton est exposé à l’accessibilité comme « Button », avec le libellé « Afficher plus · 30 fiches sur 45 ».
- Testé et approuvé par l’utilisateur sur son téléphone le 17 décembre 2026.
- Non testé : écoute réelle avec TalkBack. TalkBack est présent sur l’émulateur, mais le double appui ne peut pas être simulé, l’émulateur n’a pas de son et ses captures système sont vides. Aussi non testés par Claude : export et import via le sélecteur système, PDF enregistré.

### Vérifications de l’APK 0.8.0 du 17 décembre 2026

- `versionCode` 10 et `versionName` 0.8.0. APK signé avec la clé existante, vérifié en v2 et v3, certificat identique à celui de la 0.7.1. Aucune permission déclarée.
- Émulateur jetable, mode avion, données fictives : `tests/android_launch.py --apk dist/Journal-AVF-v0.8.0.apk --upgrade-from dist/Journal-AVF-v0.7.1.apk --critical --history --v7 --v6 --v5 --v4 --v3` réussi. La 0.8.0 est installée par-dessus la 0.7.1 et la fiche existante est conservée.
- Testé et validé par l’utilisateur sur son téléphone le 17 décembre 2026.
- Non testés par Claude sur cet APK : TalkBack, sélecteur système et PDF enregistré.

## [0.7.1] — 13 décembre 2026

- Version testée et validée par l’utilisateur.

- Chronomètre protégé contre les doubles appuis, refus des heures futures et confirmation des durées longues. Conservation du jour local en voyage et traitement des dates anciennes incertaines.
- Double saisie de la phrase de passe, affichage temporaire et copie chiffrée en lecture seule si le journal est illisible.
- Limites d’export harmonisées, vérification Android par blocs et messages de refus explicites.
- Isolation du stockage de recette et arrêt de la compilation en l’absence de clé de signature.

### Vérifications du 13 décembre 2026

- APK signé et vérifié en v2 et v3. Mise à jour hors ligne sur émulateur jetable depuis la 0.7.0 avec conservation de la crise et des favoris. Scénarios Android `--critical --v7 --v6 --v5 --v4 --v3` réussis, dont les appuis à 80, 250 et 600 ms, le widget et la demande d’aperçu PDF.
- Changement de fuseau simulé de Paris à Tokyo. Aller-retour chiffré de 2 700 fiches fictives accentuées. Export Android de 7 959 699 octets relu et vérifié. Refus observés pour un nom invalide et un export concurrent.
- Journal fictif illisible après redémarrage, copie de secours exportée puis déchiffrée en lecture seule sans modifier l’original. Refus sans clé de signature et contrôle sous Node du scénario de conflit sans stockage de recette.
- La limite maximale théorique de stockage n’a pas été testée.

### Documentation

- Ajout de la [feuille de route](ROADMAP.md) et d’un lien depuis le README. Documentation uniquement, sans changement de l’APK.

## [0.7.0] — 13 décembre 2026

- Version testée et validée par l’utilisateur.

- Tags depuis les favoris dans la fiche et sous le chronomètre. Enregistrement immédiat pendant une crise avec annulation et confirmation en cas de saisie rapprochée du même traitement.
- Prises multiples, modification des heures, quantités, unités et observations, retrait et saisie libre. La fiche enregistre les prises en même temps que la crise. Quantités vides par défaut.
- Favoris épinglés et réordonnables par type, tri des autres par fréquence, nom historique conservé. Nouveaux compteurs de prises, de jours et de crises liées.
- Tests exécutés sur émulateur Android 14 en mode avion, données fictives. Mise à jour par-dessus la 0.6.0 avec crise active et favoris, persistance après arrêt forcé, saisie rapide et répétée, annulation, modification et archivage, classement, édition rétroactive, chiffrement et restauration, statistiques et confidentialité de l’aperçu. Calendrier, carnet, conflits et raccourci du widget vérifiés. Signature et alignement contrôlés. Impression Android déclenchée, fichier PDF final non relu sur cette version.

## [0.6.0] — 12 décembre 2026

- Version testée et validée par l’utilisateur.

- Analyse regroupe Statistiques, Consultations et PDF. Carnet de rendez-vous, questions et observations. Nouveau format 4 en présence du carnet.
- PDF avec graphiques, calendrier et mise en page mémorisés. Annexe, traitements, notes et rubriques des rendez-vous sélectionnés indépendamment pour chaque export.
- Aperçu avant restauration, dédoublonnage par identifiant, comparaison et choix par fiche, gestion de deux crises ouvertes et annulation avant confirmation.
- Icône B3 au trait ambre, démarrage et widget assortis, transitions respectant la réduction des animations.
- Tests sur émulateur Android 14 en mode avion, données fictives. Installation par-dessus la 0.5.0, saisie rapide, arrêts forcés, calendrier, traitements, carnet, chiffrement et restauration, conflits mixtes et annulation, routage du widget. Import d’un fichier fictif 0.4.0 en conservant le carnet. Présentation compacte et calendrier conservés après arrêt forcé, notes décochées.
- Signature et alignement vérifiés. PDF Android de deux pages A4 relu et rendu visuellement. Questions, traitements et annexe inclus, observations, intitulé du rendez-vous et notes exclus.

## [0.5.0] — 12 décembre 2026

- Version testée et validée par l’utilisateur.

- Historique des prises de crise et de fond, favoris modifiables et archivables, liens facultatifs, délai et soulagement déclarés. Nouveau format de sauvegarde 3 avec lecture des versions précédentes.
- Comparaison à la période précédente, graphiques par jour, tranche de sept jours ou mois, intensité, durée médiane, jours de semaine, côtés, symptômes et prises. Vue annuelle indépendante des bornes du graphique.
- Cinq onglets, chronomètre, saisie rapide d’une prise, recherche et filtres, trois thèmes, texte agrandi, annulation de suppression pendant 15 secondes.
- Android 14 en mode avion sur émulateur jetable, données fictives. Tests passés : mise à jour 0.4.0 vers 0.5.0, arrêts forcés, calendrier, saisie, notes historiques, changement de jour, traitements multiples, archivage, annulation, recherche, couverture et médiane, annexe facultative, raccourci du widget et demande d’impression. Restauration d’un fichier chiffré 0.4.0 et double import chiffré du nouveau format via injection dans le champ fichier. Signature et alignement vérifiés. PDF final non vérifié sur l’émulateur.

## [0.4.0] — 12 décembre 2026

- Calendrier mensuel, filtrage des fiches et états des jours. Périodes prédéfinies et personnalisées, durée cumulée et répartition horaire à l’écran.
- Vérification manuelle des crises ouvertes depuis quatre heures ou depuis la veille, clôture sans durée possible. Format de stockage inchangé.
- Android (versionCode 5) relit et compare les octets après export chiffré.
- Vérifié sur émulateur Android 14 en mode avion avec données fictives : installation par-dessus la 0.3.0, saisie rapide et arrêt forcé, calendrier et année bissextile, statistiques, clôture sans fin, raccourci du widget, demande d’impression, tests de consultation et d’annexe. Export via le sélecteur système puis restauration du fichier via le champ d’import alimenté par le test. Signature et alignement vérifiés. PDF final et téléphone physique non contrôlés pour cette version.

## Après la 0.3.0

- Documentation d’utilisation, de reprise technique et de préparation à une éventuelle publication sur GitHub. Aucun changement de l’APK `v0.3.0`.

## [0.3.0] — commit `a155633`

- État des journées : crise notée, aucune crise déclarée ou journée non renseignée ; saisie rétroactive des jours calmes.
- Synthèse A4 en noir et blanc : couverture du journal, durée médiane, intensité moyenne et histogramme des heures de début. Annexe facultative ; symptômes et notes libres exclus par défaut, non tronqués si inclus.
- Widget Android statique ouvrant le suivi rapide sans afficher ni modifier le journal.
- Vérifié : tests navigateur sur données fictives ; démarrage hors ligne, mise à niveau de `0.2.0` avec une crise déjà enregistrée, ajout et clic du widget, génération et relecture d’un PDF A4 avec annexe sur émulateur Android 14. Pas de validation sur téléphone physique consignée dans le dépôt.

## [0.2.0] — commit `2f7ff5a`

- Interface sombre et orange, tableau de bord sur sept jours, historique par cartes, saisie par boutons et navigation inférieure.
- Vérifié : tests navigateur et mise à jour par-dessus `0.1.1` sur émulateur avec conservation d’une crise.

## [0.1.1] — commit `891cf5a`

- Correction du démarrage dans Android WebView ; la page est servie depuis l’APK sous une origine locale stable.
- Écriture dans le stockage natif privé avant de confirmer l’enregistrement ; test d’arrêt forcé sur émulateur.

## [0.1.0] — commit `6ad41c5`

- Première version Android : saisie rapide, historique, résumé imprimable et sauvegarde chiffrée locale. La maquette d’origine est également conservée dans Git.
