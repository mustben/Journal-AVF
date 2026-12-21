# Journal AVF

Journal personnel hors ligne pour noter des crises d’algie vasculaire de la face et préparer une consultation. Il ne pose pas de diagnostic et ne propose pas de traitement.

**Version de référence [v0.9.0](https://github.com/mustben/Journal-AVF/tree/v0.9.0)** sur `main`. La version précédente reste disponible au tag `v0.8.0`.

- [Feuille de route — priorités, tâches restantes et nouvelles idées](ROADMAP.md)
- [Historique des versions](CHANGELOG.md)
- [Reprendre le projet avec une autre IA](AGENTS.md)
- [Architecture, compilation et tests](docs/DEVELOPPEMENT.md)
- [Préparer une publication GitHub](docs/GITHUB.md)

## Installer la version 0.9.0

Faire une sauvegarde chiffrée avant la mise à jour et la conserver. Installer `dist/Journal-AVF-v0.9.0.apk` par-dessus l’ancienne version. Une sauvegarde qui contient des rendez-vous nécessite la 0.6.0 ou une version ultérieure.

- **Widget « Crise en cours »** — Un appui sur « ＋ Crise » ouvre l’app et lance le chrono. « Annuler » retire un début lancé par erreur et rétablit la déclaration « aucune crise » du jour.
- **Saisie en cours** — Un appui sur un widget ne ferme plus la fiche, la prise ou le rendez-vous en cours de saisie. Enregistre-les avant de quitter l’écran.

- **Navigation** — Glisse le doigt vers la gauche ou la droite pour changer d’écran : Suivi, Calendrier, Prises, Analyse, Réglages. Pendant une saisie, une restauration ou un choix de partage, utilise les boutons. Sur Android, l’app reste en mode portrait.

- **Historique** — Calendrier et Prises affichent 30 fiches à la fois. « Afficher plus » ajoute les 30 suivantes. La recherche, les filtres et les statistiques portent toujours sur tout le journal.
- **Limites du journal** — Suivi prévient à partir de 90 % d’une limite (10 000 crises, 20 000 prises, favoris ou jours sans crise, 10 000 rendez-vous). Une fois la limite atteinte, un message l’indique et le journal n’est pas modifié.

- **Chronomètre** — Le bouton ignore les appuis pendant les trois premières secondes et demande confirmation avant une minute. Après quatre heures ou un changement de jour, indique la fin ou choisis la clôture sans heure.
- **Dates** — La saisie refuse les heures futures et demande confirmation à partir de quatre heures de durée. Une nouvelle crise garde sa date locale de début en voyage. Vérifie les anciennes fiches dont le fuseau est inconnu.
- **Sauvegardes** — Saisis deux fois la phrase pour créer le fichier, une seule pour le lire. Tu peux l’afficher pendant 20 secondes. Conserve-la séparément.
- **Journal illisible** — Si le contenu reste accessible, ouvre les sauvegardes depuis l’alerte et exporte une copie de secours chiffrée. Conserve l’original. « Examiner la sauvegarde » permet de lire cette copie depuis la 0.7.1, sans réparer ni remplacer le journal.

- **Analyse → Consultations** permet d’ajouter un rendez-vous passé ou futur, de préparer des questions puis de consigner des observations. Déplier la fiche pour la modifier ou la supprimer.
- **Analyse → PDF** conserve les préférences de présentation (graphiques, calendrier et mise en page). Choisir les données sensibles à chaque export. Les prises sont incluses par date de prise, les textes de traitement et de soulagement par date de début de crise. Les symptômes et notes des crises et l’annexe ont leurs propres cases. Pour le carnet, sélectionner les rendez-vous indépendamment de la période puis les rubriques souhaitées. Vérifier l’aperçu avant d’imprimer. Pour une période de plus de 3 660 jours, désactiver le calendrier ou fractionner le rapport.
- **Réglages → Examiner la sauvegarde** indique les ajouts, les éléments identiques et les conflits. Choisir la version du téléphone ou du fichier pour chaque conflit. Si deux crises restent ouvertes, choisir celle à conserver en cours. L’autre garde une durée inconnue. Les crises ont priorité sur les jours calmes. Seule la confirmation finale écrit le journal.

- **Suivi** affiche le temps écoulé même après réouverture. Pendant une crise, toucher un tag enregistre immédiatement une prise à l’heure actuelle. Une nouvelle saisie du même traitement dans la minute demande confirmation pour éviter les doubles appuis. Ce délai sert uniquement à la saisie. « Annuler » retire la dernière prise pendant 15 secondes sur cet écran. Toucher une ligne pour modifier la prise. « Autre prise ou détails » permet d’utiliser le formulaire complet.
- **Fiche de crise → Traitements utilisés** reprend les mêmes favoris. Chaque appui ajoute une prise à la fiche, même pour un traitement déjà sélectionné. Vérifier l’heure proposée à partir du début de la crise et la corriger si nécessaire. Déplier les prises pour modifier les détails, ajouter un autre traitement ou retirer une prise. Les modifications sont enregistrées avec la fiche. Les anciennes notes libres sont conservées.
- **Prises → Gérer mes favoris** permet d’épingler les traitements et de les déplacer avec les flèches dans leur groupe. Les traitements de crise précèdent ceux de fond. Dans chaque groupe, les favoris épinglés passent en premier, puis les autres par fréquence de saisie. L’ordre ne change pas pendant la saisie rapide. Aucune quantité n’est reprise automatiquement.
- **Analyse → Statistiques → Crises et prises → Prises par traitement** distingue le nombre de prises, les jours avec prise, les prises liées et les crises distinctes. Les comptes suivent les dates de prise et les noms enregistrés. La vue ne cumule pas les quantités et ne compte pas les mentions dans les notes libres.
- **Calendrier** permet de combiner une date, un côté, une intensité minimale et une recherche dans les notes, symptômes et noms de traitements associés. « Effacer les filtres » rétablit toutes les fiches.
- **Prises** permet de noter une ou plusieurs prises par crise ou une prise indépendante. Seuls le nom, le type et l’heure sont nécessaires. Le délai et le soulagement sont déclaratifs. Toucher une prise pour la modifier. Gérer les favoris dans la section dépliable. Renommer ou archiver un favori conserve l’historique. Supprimer une crise détache les prises associées. Après une suppression, « Annuler » reste disponible 15 secondes sur le même écran.
- **Analyse → Statistiques** compare la période sélectionnée à la période immédiatement précédente de même longueur. Utiliser les menus pour changer les graphiques. Les prises sont comptées par date de prise. La carte annuelle couvre toute l’année de la date de fin. Ces données ne mesurent pas l’efficacité des traitements.
- **Réglages** regroupe les sauvegardes, les thèmes ambre, noir AMOLED et clair, et le texte agrandi. Le numéro de version installé apparaît en bas de l’écran. Les préférences visuelles restent sur l’appareil.

## Installation et usage

- **Android 8 ou plus récent**, avec Android System WebView à jour (version 100 ou plus) : ouvrir l’APK signé sur le téléphone (pour une compilation locale, `dist/Journal-AVF.apk`). L’APK n’est pas livré avec un clone Git. Pour une mise à jour, installer par-dessus l’app existante, sans la désinstaller. Si Android demande l’autorisation d’installer depuis l’application utilisée pour ouvrir le fichier, n’autoriser que cette source le temps de l’installation. Pas besoin de compte.
- **Windows** : ouvrir `app/index.html` dans Chrome ou Edge pour tester le même parcours. Le stockage de ce fichier est propre au navigateur et indépendant du téléphone. Ne pas s’en servir comme unique copie de son journal.

Sur l’accueil, **Crise en cours** note le début. **Terminer la crise** note la fin et ouvre la fiche. Une crise passée ou incomplète peut également être saisie. Dans **Analyse → PDF**, choisir la période puis **Imprimer / enregistrer en PDF**. L’impression dépend du service système.

Après quatre heures, un passage à minuit dans le fuseau du début de la crise ou un recul de l’horloge avant le début enregistré, **Terminer la crise** ouvre la fiche sans fixer de fin. Saisir une fin ou cocher **Clôturer sans heure de fin** puis enregistrer. Revenir au journal laisse la crise ouverte. Ce seuil est une précaution de saisie.

Dans **Calendrier**, toucher un jour pour filtrer les fiches, puis **Tout afficher** pour retrouver l’historique complet. Les journées sont classées selon la date locale de début. **Statistiques par période** propose 7, 30, 90, 180 ou 365 jours, aujourd’hui inclus, et deux dates personnalisables. La durée cumulée additionne les durées connues des crises commencées dans la période. Les plages horaires se répartissent entre [6 h, 22 h[ et [22 h, 6 h[. Ces indicateurs supplémentaires restent à l’écran.

Après export sur Android, le journal compare le fichier relu aux octets chiffrés envoyés. Si le fournisseur empêche cette lecture, conserver la sauvegarde précédente et réessayer dans un dossier local.

Le suivi porte sur aujourd’hui et les six jours précédents, selon la date de début locale. Sous le calendrier, sélectionner une date permet de déclarer ou retirer « aucune crise ». Les jours vides de l’ancien journal restent non renseignés. Une crise enregistrée remplace la déclaration de la même date. Les dates sont attribuées selon le fuseau local, d’après l’heure de début.

Le PDF A4 affiche la médiane des durées et la moyenne des intensités à partir des seules fiches renseignées, ainsi que l’histogramme des heures de début. Les traitements, les notes et l’annexe sont désactivés par défaut et se partagent séparément.

Pour ajouter un **widget Android**, appuyer longuement sur une zone vide de l’accueil, ouvrir **Widgets**, puis chercher **Journal AVF**. Deux widgets sont proposés :

- **Journal AVF** ouvre la saisie rapide.
- **Journal AVF · Crise en cours** (« ＋ Crise ») ouvre l’app et lance le chrono à l’heure de l’appui. Si une crise est déjà en cours, l’app s’ouvre dessus sans rien modifier. Un bouton **Annuler** permet de retirer un début enregistré par erreur.

Les widgets ne lisent ni n’affichent aucune donnée. C’est l’app, une fois ouverte, qui enregistre le début de la crise.

La version 0.9.0 lit les données et sauvegardes précédentes. Une sauvegarde qui contient des déclarations de jours calmes nécessite la version 0.3.0 ou ultérieure : ne pas désinstaller l’app pour revenir en arrière.

## Données et sauvegardes

L’APK ne demande pas la permission Internet et ne synchronise rien. La base est dans le stockage privé de l’application Android ; elle n’a pas de mot de passe propre. Utiliser le verrouillage du téléphone. La sauvegarde système est désactivée : faire des sauvegardes `.avf` régulières avant une désinstallation ou un changement d’appareil. Choisir consciemment la destination dans le sélecteur système (local ou fournisseur éventuellement synchronisé). Une sauvegarde chiffrée requiert une phrase de passe distincte, jamais conservée par l’app. Une restauration fusionne les nouvelles fiches selon les choix confirmés. Le PDF n’est pas chiffré.

Git protège les **versions du code**, pas les données saisies. Ne jamais ajouter au dépôt des entrées réelles, un PDF de consultation, une sauvegarde ou une clé de signature. Le dépôt distant est [mustben/Journal-AVF](https://github.com/mustben/Journal-AVF).

## Développement

- `design/maquette.html` : maquette d’origine.
- `app/index.html` : interface et logique, sans dépendance externe.
- `android/` : application Android et accès au sélecteur de fichiers / à l’impression.
- `tests/smoke.js` : tests de parcours Chromium sur une copie de `app/index.html`. Exécuter `await smoke('start')`, recharger, `await smoke('end')`, recharger, puis `await smoke('report')` et `await smoke('backup')`. Partir d’un stockage de test vide.
- `tests/android_launch.py` : test de démarrage et de persistance sur un émulateur Android jetable exposant WebView DevTools (Python `websockets`). Il efface les données de l’app sur cet émulateur avant l’essai.
- `tests/suivi.js` : tests de la synthèse, du graphique, de la navigation et des choix rapides sur une copie de recette. Utiliser un journal vide pour `await suivi('entry')`. Pour `await suivi('dashboard')`, préparer une seule crise du jour de 30 min, d’intensité 8, avec « Œil qui pleure ».
- `tools/build_android.py` : construction et signature de l’APK avec Python 3.9+, JDK 17, Android SDK Platform 35 et Build Tools 35.0.0.

```text
python tools/build_android.py --sdk <dossier-sdk> --java <dossier-jdk>
```

Sans clé existante, la compilation s’arrête. Réserver `--create-key` à une nouvelle installation indépendante. Par défaut, la clé de signature et sa phrase secrète se trouvent dans `~/.journal-avf-signing/`, hors du dépôt. Les sauvegarder dans un emplacement protégé : il faut reprendre **la même clé** pour installer de nouvelles versions par-dessus l’app sans la désinstaller. Les fichiers de construction et l’APK sont ignorés par Git ; l’APK peut être reconstruit avec le script et la chaîne d’outils indiquée.

## Revenir à une version du code

```text
git log --oneline --decorate
git switch -c essai-ancienne-version <commit-ou-tag>
git switch -
```

La branche de test n’efface aucune version. Pour annuler un changement de code tout en gardant l’historique, utiliser `git revert <commit>` après vérification. Cela ne restaure pas les données du téléphone.
