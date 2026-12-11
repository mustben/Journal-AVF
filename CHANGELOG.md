# Journal des versions

## Non publié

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
