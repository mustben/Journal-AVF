# Serveur maison (expérimental)

Petit service Docker qui tourne uniquement chez soi. Il reçoit les sauvegardes `.avf` envoyées depuis le téléphone, les range dans un dossier (par exemple un partage NAS) et permet de consulter le journal sur le PC, PDF de consultation compris.

**L'app Android ne change pas.** Elle reste sans permission réseau. L'envoi passe par le navigateur du téléphone.

## Ce que voit le serveur

- Les sauvegardes sont chiffrées par l'app : AES-GCM 256, avec une clé dérivée de la phrase de passe (PBKDF2-SHA256, 600 000 itérations). Le serveur les stocke **telles quelles**. Il ne reçoit jamais la phrase de passe et ne peut pas lire leur contenu. C'est plus solide qu'un zip protégé par mot de passe, donc aucune archive n'est ajoutée.
- Avant d'enregistrer un fichier, le serveur vérifie seulement qu'il a la forme d'une sauvegarde Journal AVF. Le nom du fichier contient la date de réception et le début de l'empreinte SHA-256. Un fichier identique n'est pas enregistré deux fois.
- La visionneuse déchiffre **dans le navigateur du PC, en mémoire**. Rien n'est écrit en clair sur le PC ni sur le serveur. Recharger la page efface tout.
- Le code d'accès de la page web protège contre les envois et les téléchargements d'un autre appareil du réseau. Ce code est distinct de la phrase de passe des sauvegardes.
- Le serveur ne fait aucune requête sortante et ne journalise que la méthode, le chemin et le code de réponse.

## Installer

Prérequis : Docker Desktop (Windows) ou Docker Engine avec Compose.

```powershell
cd serveur
Copy-Item .env.exemple .env
notepad .env
```

Dans `.env`, choisir un `CODE_ACCES` d'au moins 8 caractères et le dossier `DOSSIER_SAUVEGARDES`. Puis :

```powershell
docker compose up -d --build
```

La construction génère la visionneuse à partir de `app/index.html`. Elle échoue si l'app a changé d'une façon que `visionneuse.py` ne sait pas adapter. Après une mise à jour de l'app, relancer `docker compose up -d --build`.

### Ranger les sauvegardes sur le NAS

- **Dossier local synchronisé ou partage accessible à Docker** : indiquer son chemin dans `DOSSIER_SAUVEGARDES`. Sous Docker Desktop, une lettre de lecteur réseau (`Z:`) n'est généralement pas visible des conteneurs. Préférer la variante SMB ci-dessous.
- **Partage SMB direct** : renseigner `NAS_HOTE`, `NAS_PARTAGE`, `NAS_UTILISATEUR` et `NAS_MOT_DE_PASSE` dans `.env`, puis lancer :

```powershell
docker compose -f docker-compose.yml -f docker-compose.nas.yml up -d --build
```

Créer sur le NAS un compte dédié, limité à ce dossier. L'option `seal` chiffre le trafic SMB ; la retirer si le NAS ne la prend pas en charge. Le mot de passe du NAS est stocké en clair dans `.env` : ce fichier reste sur le PC et Git l'ignore.

### Pare-feu Windows

Pour que le téléphone joigne le PC, autoriser le port 8787 **sur les réseaux privés seulement** (PowerShell administrateur) :

```powershell
New-NetFirewallRule -DisplayName "Journal AVF serveur maison" -Direction Inbound -Protocol TCP -LocalPort 8787 -Profile Private -Action Allow
```

Vérifier que le Wi-Fi de la maison est bien classé en réseau privé. Ne jamais rediriger ce port depuis la box vers Internet.

## Utiliser

1. **Téléphone** : Journal AVF → Réglages → Créer une sauvegarde chiffrée. Ouvrir Chrome à l'adresse `http://<adresse-IP-du-PC>:8787` (commande `ipconfig` sur le PC), saisir le code d'accès, choisir le fichier `.avf`, puis Envoyer.
2. **PC** : ouvrir `http://localhost:8787`, puis cliquer sur « Ouvrir » à côté de la sauvegarde. La visionneuse charge le fichier : saisir la phrase de passe, « Examiner la sauvegarde », puis confirmer l'import. Calendrier, prises, statistiques et **Analyse → PDF** fonctionnent comme dans l'app. L'impression passe par Chrome ou Edge.

Les modifications faites dans la visionneuse ne sont pas conservées. Le journal de référence reste celui du téléphone.

## Limite connue

Le déchiffrement utilise Web Crypto, que les navigateurs n'autorisent qu'en HTTPS ou sur `localhost`. La consultation se fait donc **sur le PC qui fait tourner le conteneur**. Depuis le téléphone ou un autre appareil, la page sert seulement à envoyer et à télécharger. Consulter depuis un autre appareil, ou faire tourner le conteneur sur le NAS, demandera d'ajouter du HTTPS, prévu dans une étape ultérieure.

## Développement

Sans Docker, depuis la racine du dépôt :

```powershell
python serveur/visionneuse.py
$env:CODE_ACCES = "code-de-test-local"; python serveur/serveur.py
```

Tests (bibliothèque standard, données fictives) :

```powershell
python -m unittest discover -s serveur/tests -v
```

Variables : `CODE_ACCES` (obligatoire), `DOSSIER_DONNEES` (défaut `serveur/donnees`), `VISIONNEUSE`, `HOTE` (défaut `0.0.0.0`), `PORT` (défaut 8787).
