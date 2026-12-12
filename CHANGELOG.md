# Journal des versions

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
