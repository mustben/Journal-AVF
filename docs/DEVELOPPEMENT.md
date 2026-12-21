# Développement et passation

## Architecture

| Partie | Emplacement / rôle |
| --- | --- |
| Interface et logique | `app/index.html` : HTML/CSS/JS embarqués, aucune dépendance réseau, états, agrégats, rendu d’impression et chiffrement Web Crypto. |
| Android | `android/src/local/journalavf/MainActivity.java` : WebView, document servi depuis l’APK à `https://appassets.androidplatform.net/index.html` (origine locale, pas une requête Internet), stockage privé, sélecteur système et impression. |
| Widgets | `JournalWidget.java` et ressources `journal_widget.xml` : vue statique, action locale ouvrant l’écran de saisie. `CrisisWidget.java` et `crisis_widget.xml` : vue statique qui ouvre `CrisisStart`, activité invisible et non exportée. Elle note l’heure de l’appui puis ouvre `MainActivity`, qui appelle `window.startFromWidget(heure)`. Une intention `START_CRISIS` envoyée par une autre app ne fait qu’ouvrir la saisie. |
| Distribution | `tools/build_android.py` : ressources, Java, DEX, alignement, signature et vérification. Pas de Gradle ni de clé de service web requis. |

Le navigateur utilise `localStorage` sous `journal-avf-v1` et un verrou par origine ; Android utilise les préférences privées `avf-journal` (`records`) via le pont JavaScript. Le format historique est un tableau de fiches. Lorsqu’il y a des jours calmes, la 0.3 écrit un objet `{version: 2, records, calm}`. La 0.3 lit les deux formats. Une crise et un jour calme ne peuvent pas coexister pour la même date locale de début ; le retrait d’une crise ne rétablit pas un jour calme supprimé. Les sauvegardes `.avf` utilisent AES-GCM et une clé dérivée de la phrase de passe par PBKDF2 ; l’import fusionne sans doublonner les fiches par identifiant et privilégie les crises quand un jour calme est en conflit. La 0.2 ne sait pas lire un journal/sauvegarde incluant le nouvel objet : un checkout Git ne constitue pas un rollback des données.

### Format 3 depuis la 0.5.0

Le format `{version:3, records, calm, treatments:{library,doses}}` est utilisé dès qu’il existe au moins un favori ou une prise. Les anciens formats sont conservés sans traitement structuré. Les prises mémorisent le nom et le type tels que saisis, jamais une référence obligatoire au favori. Le champ `link` contient l’identifiant d’une crise ou une chaîne vide. La fusion conserve les objets locaux de même identifiant dans chaque collection. La préférence visuelle locale est indépendante de la sauvegarde. Le minuteur utilise l’heure de début enregistrée, sans service en arrière-plan.

### Format 4 depuis la 0.6.0

La présence de rendez-vous ajoute `visits` au format 3, avec `version:4`. Une fiche contient `id`, `when` (millisecondes), `title`, `questions` et `observations`. Sans rendez-vous, conserver le format compatible le plus ancien. L’aperçu de restauration compare les champs validés par identifiant et par collection. Les choix sont temporaires. Vérifier le journal de départ et écrire les collections ensemble à la confirmation.

Sur Android, `pdf-options` ne mémorise que les indicateurs graphiques (1), calendrier (2) et présentation compacte (4). Le navigateur utilise une clé distincte de celle du journal. Les sélections sensibles sont vidées en quittant le PDF et à la fin de l’impression. Attendre `PrintDocumentAdapter.onFinish` sur Android, car plusieurs écritures du même document sont possibles après l’aperçu.

### Tags et favoris depuis la 0.7.0

Les formats 3 et 4 acceptent deux champs facultatifs. `pin` est la position du favori épinglé dans son groupe. `favoriteId` rattache une prise à un favori. Le nom et le type au moment de la saisie restent dans la prise. Les anciennes prises sans référence sont rapprochées par nom et type. Les anciennes versions peuvent ignorer ces champs et les perdre à la réécriture.

`quickAdd` écrit immédiatement une prise liée à la crise active. La fiche modifie une copie des prises associées. `collectDoses` rassemble les prises à sauvegarder avec la fiche en une seule écriture. Les données de la fiche en cours d’édition sont abandonnées si l’utilisateur quitte sans enregistrer. L’analyse suit les noms historiques, même après renommage.

## Construire une version Android

Installer Python 3.9+, un JDK 17 et les paquets Android SDK `platforms;android-35` et `build-tools;35.0.0` ; `platform-tools` et un émulateur servent aux tests. Depuis la racine :

```text
python tools/build_android.py --sdk <dossier-sdk> --java <dossier-jdk>
```

Le script produit `dist/Journal-AVF.apk`, vérifie l’alignement et la signature. La clé de production existante et son fichier de phrase secrète doivent rester hors dépôt ; l’emplacement par défaut est `~/.journal-avf-signing/`. Ne pas exposer leur contenu. Le script refuse une clé absente ou incomplète. Seule l’option explicite `--create-key` crée une nouvelle paire dans un répertoire sans identifiants. Le nouveau binaire ne peut pas mettre à jour l’APK déjà installé s’il est signé par une autre clé. Incrémenter `versionCode` et `versionName` dans le manifeste pour la prochaine sortie, ainsi que le texte de `#app-version` dans `app/index.html` : le script refuse de construire si ce texte diffère du `versionName`.

## Fiabilité depuis la 0.7.1

Les fiches conservent `startDay`, `startOffset` et, si la fin est connue, `endOffset` en minutes à l’est d’UTC. Pour les anciennes fiches, `estimatedZone` signale une estimation au premier enregistrement. En cas de conflit ambigu, garder la déclaration sans crise en mémoire et compter la journée une seule fois, comme jour avec crise. Les anciennes versions peuvent perdre ces métadonnées à la réécriture.

Le journal accepte 33 000 000 unités UTF-16. La limite du fichier couvre le pire cas UTF-8, le tag AES-GCM, le Base64 et l’enveloppe JSON. Garder les constantes Java et JS synchronisées. La mémoire disponible et les quotas du navigateur peuvent limiter les volumes réels. Le format de secours `rescue-1` chiffre les unités UTF-16LE brutes avec une donnée authentifiée distincte. Sa lecture ne déclenche aucune fusion.

## Tester avant de livrer

- Chromium : copier l’HTML et **remplacer la clé `journal-avf-v1` par `journal-avf-smoke-only`**. Un autre chemin `file://` ne suffit pas à isoler le stockage. Charger le JS du scénario dans la console (ou via un test CDP). `verifyV3()` dans `tests/consultation.js` couvre les comptages, l’annexe, les notes et les sauvegardes. `tests/smoke.js` couvre l’essentiel ; utiliser les étapes `start`, `end`, `report`, `backup`, `conflict`, avec rechargement après `start` puis `end`, et réinitialiser l’espace de recette après `conflict`. Les scénarios `legacy` et `midnight` de `tests/suivi.js` remplacent les données de l’espace de recette. `verifyHistory()` dans `tests/history.js` remplace aussi ces données : il vérifie l’affichage par lots de 30, l’avertissement à 90 % et le refus explicite au-delà de 10 000 crises, puis vide le journal de recette.
- Android : installer la dépendance Python `websockets` dans l’environnement de test. Utiliser uniquement un **émulateur jetable**, qui sera vidé pour ce paquet. Consulter `python tests/android_launch.py --help`. Exemple :

```text
python tests/android_launch.py --adb <adb> --serial emulator-5554 --apk dist/Journal-AVF.apk --upgrade-from dist/Journal-AVF-v0.8.0.apk --critical --history --v7 --v6 --v5 --v4 --details --navigation --v3 --widget-crisis
```

  Pour la 0.3 : vérifier aussi dans le lanceur que le widget est ajoutable et cliquable. Dans l’aperçu Android, choisir **Enregistrer au format PDF**, puis ouvrir le fichier réellement généré : première page A4, annexe distincte si demandée, aucun contenu caché réintroduit, notes longues complètes. Ne pas confondre réussite Chromium et validation Android.

Le scénario `--v4` charge `tests/calendar.js` dans la WebView jetable et rétablit la fiche initiale avant le test du widget. Vérifier également l’export puis l’import via les deux sélecteurs sur téléphone de test, notamment avec un fournisseur qui refuse la relecture. Le contrôle automatique de l’export compare les octets chiffrés après fermeture du flux d’écriture.

Le scénario `--v5` exécute `tests/treatments.js`, force un redémarrage pour vérifier les prises, puis retire les données de traitement fictives avant le contrôle du widget. Les tests de sauvegarde WebView injectent le fichier dans le champ d’import. Contrôler séparément le sélecteur système et le PDF final avant diffusion.

Le scénario `--v6` charge `tests/visits.js`. Vérifier également le fichier PDF enregistré sur Android avec une question fictive sélectionnée, une observation exclue, le partage des traitements et une annexe. Vérifier la réinitialisation des cases sensibles et la persistance des options de présentation après un arrêt forcé.

Le scénario `--v7` prépare trois favoris fictifs sur la 0.6.0 avant la mise à jour et charge `tests/tags.js` après celle-ci. Il vérifie les tags, les saisies rapides, les brouillons, les favoris, le chiffrement et les statistiques. Après un arrêt forcé, le test vérifie les liens et l’ordre puis réinitialise les traitements de test avant les scénarios précédents.

Le scénario `--critical` charge `tests/critical.js` et remplace temporairement le journal fictif par un contenu illisible pour vérifier le redémarrage protégé. Pour compléter le test, simuler Europe/Paris le 4 mars 2026 à 23 h 30, déclarer le 5 sans crise, passer à Asia/Tokyo et enregistrer à nouveau. Vérifier le 4 et le 5 après relecture. Tester également une copie de secours avec le sélecteur système.

Le scénario `--history` charge `tests/history.js` dans la WebView jetable, vérifie les lots de 30, l’avertissement à 90 % et le refus au-delà de 10 000 crises, puis rétablit le journal fictif initial et vérifie un redémarrage. Contrôler séparément « Afficher plus » avec TalkBack.

Le scénario `--details` charge `tests/details.js` et `tests/widget.js` dans la WebView jetable. Il vérifie les doublons de prises, l’épingle des favoris archivés, le choix de la crise à garder lors d’une restauration, la clôture en voyage et la conservation des saisies par les widgets, puis rétablit le journal fictif initial.

Le scénario `--navigation` charge `tests/navigation.js`, fait de vrais glissements avec `adb` et vérifie que l’app reste en portrait quand l’écran tourne. Pendant le geste, `beginSlide` remplit l’écran voisin avec `drawPage` et le place à côté en position fixe. Quand le doigt se lève, `settleSlide` appelle `show` tout de suite : l’ancien écran ne fait plus que finir sa sortie. `show` appelle `endSlide`, donc tout autre changement d’écran interrompt proprement le glissement. Remplir un écran avec `drawPage` ne doit pas modifier celui qui est visible. Compléter `swipeLocked` si un nouvel écran contient une saisie ou un choix qui serait perdu en le quittant.

Le scénario `--widget-crisis` vérifie que le widget « Crise en cours » est enregistré et qu’une intention `START_CRISIS` venue de l’extérieur ne crée aucune crise. Il vérifie aussi que l’activité `CrisisStart` n’est pas exportée. Avec `adb root` (images `google_apis`), il lance `CrisisStart` pour contrôler le début, le second appui, l’annulation et le redémarrage ; sinon il appelle `startFromWidget` dans la WebView. `tests/widget.js` (`verifyWidget()`) couvre la même logique dans Chromium avec le stockage de recette.
