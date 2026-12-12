# Développement et passation

## Architecture

| Partie | Emplacement / rôle |
| --- | --- |
| Interface et logique | `app/index.html` : HTML/CSS/JS embarqués, aucune dépendance réseau, états, agrégats, rendu d’impression et chiffrement Web Crypto. |
| Android | `android/src/local/journalavf/MainActivity.java` : WebView, document servi depuis l’APK à `https://appassets.androidplatform.net/index.html` (origine locale, pas une requête Internet), stockage privé, sélecteur système et impression. |
| Widget | `JournalWidget.java` et ressources `journal_widget.xml` : vue statique, action locale ouvrant l’écran de saisie. |
| Distribution | `tools/build_android.py` : ressources, Java, DEX, alignement, signature et vérification. Pas de Gradle ni de clé de service web requis. |

Le navigateur utilise `localStorage` sous `journal-avf-v1` et un verrou par origine ; Android utilise les préférences privées `avf-journal` (`records`) via le pont JavaScript. Le format historique est un tableau de fiches. Lorsqu’il y a des jours calmes, la 0.3 écrit un objet `{version: 2, records, calm}`. La 0.3 lit les deux formats. Une crise et un jour calme ne peuvent pas coexister pour la même date locale de début ; le retrait d’une crise ne rétablit pas un jour calme supprimé. Les sauvegardes `.avf` utilisent AES-GCM et une clé dérivée de la phrase de passe par PBKDF2 ; l’import fusionne sans doublonner les fiches par identifiant et privilégie les crises quand un jour calme est en conflit. La 0.2 ne sait pas lire un journal/sauvegarde incluant le nouvel objet : un checkout Git ne constitue pas un rollback des données.

## Construire une version Android

Installer Python 3.9+, un JDK 17 et les paquets Android SDK `platforms;android-35` et `build-tools;35.0.0` ; `platform-tools` et un émulateur servent aux tests. Depuis la racine :

```text
python tools/build_android.py --sdk <dossier-sdk> --java <dossier-jdk>
```

Le script produit `dist/Journal-AVF.apk`, vérifie l’alignement et la signature. La clé de production existante et son fichier de phrase secrète doivent rester hors dépôt ; l’emplacement par défaut est `~/.journal-avf-signing/`. Ne pas exposer leur contenu. Un environnement vierge crée une nouvelle clé : ce binaire ne peut pas mettre à jour l’APK déjà installé s’il est signé par une autre clé. Incrémenter `versionCode` et `versionName` dans le manifeste pour la prochaine sortie.

## Tester avant de livrer

- Chromium : copier l’HTML et **remplacer la clé `journal-avf-v1` par une clé réservée aux tests**. Un autre chemin `file://` ne suffit pas à isoler le stockage. Charger le JS du scénario dans la console (ou via un test CDP). `verifyV3()` dans `tests/consultation.js` couvre les comptages, l’annexe, les notes et les sauvegardes. `tests/smoke.js` couvre l’essentiel ; utiliser les étapes `start`, `end`, `report`, `backup`, `conflict`, avec rechargement après `start` puis `end`, et réinitialiser l’espace de recette après `conflict`. Les scénarios `legacy` et `midnight` de `tests/suivi.js` remplacent les données de l’espace de recette.
- Android : installer la dépendance Python `websockets` dans l’environnement de test. Utiliser uniquement un **émulateur jetable**, qui sera vidé pour ce paquet. Consulter `python tests/android_launch.py --help`. Exemple :

```text
python tests/android_launch.py --adb <adb> --serial emulator-5554 --apk dist/Journal-AVF.apk --upgrade-from dist/Journal-AVF-v0.3.0.apk --v4 --v3
```

  Pour la 0.3 : vérifier aussi dans le lanceur que le widget est ajoutable et cliquable. Dans l’aperçu Android, choisir **Enregistrer au format PDF**, puis ouvrir le fichier réellement généré : première page A4, annexe distincte si demandée, aucun contenu caché réintroduit, notes longues complètes. Ne pas confondre réussite Chromium et validation Android.

Le scénario `--v4` charge `tests/calendar.js` dans la WebView jetable et rétablit la fiche initiale avant le test du widget. Vérifier également l’export puis l’import via les deux sélecteurs sur téléphone de test, notamment avec un fournisseur qui refuse la relecture. Le contrôle automatique de l’export compare les octets chiffrés après fermeture du flux d’écriture.
