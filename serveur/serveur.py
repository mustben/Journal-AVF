"""Serveur maison Journal AVF : reçoit et conserve les sauvegardes chiffrées.

Bibliothèque standard uniquement. Le serveur ne reçoit jamais la phrase de passe
et ne déchiffre rien : il vérifie la forme de l'enveloppe `.avf`, la range dans
le dossier de données (partage NAS monté) et sert la visionneuse, qui déchiffre
dans le navigateur, en mémoire.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import html
import json
import math
import os
import re
import secrets
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit

# Même limite que app/index.html (MAX_UNITS / MAX_FILE).
MAX_UNITS = 33_000_000
MAX_FILE = 4 * math.ceil((3 * MAX_UNITS + 16) / 3) + 256

SESSION_DUREE = 12 * 3600
ECHECS_MAX = 10
ECHECS_FENETRE = 15 * 60
NOM_FICHIER = re.compile(r"^(\d{4})/journal-avf-(\d{4}-\d{2}-\d{2}_\d{6})-([0-9a-f]{8})\.avf$")
BASE64 = re.compile(rb"[A-Za-z0-9+/]*={0,2}")
CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
       "connect-src 'self'; img-src 'self' data:; form-action 'self'; base-uri 'none'; "
       "frame-ancestors 'none'")


class EnveloppeInvalide(ValueError):
    pass


def verifier_enveloppe(brut: bytes) -> None:
    """Contrôle la forme d'une sauvegarde .avf sans la déchiffrer."""
    if len(brut) > MAX_FILE:
        raise EnveloppeInvalide("Fichier trop volumineux.")
    try:
        env = json.loads(brut.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise EnveloppeInvalide("Ce n'est pas une sauvegarde Journal AVF.") from None
    if not isinstance(env, dict) or set(env) != {"v", "salt", "iv", "data"}:
        raise EnveloppeInvalide("Ce n'est pas une sauvegarde Journal AVF.")
    if env["v"] not in (1, "rescue-1") or isinstance(env["v"], bool):
        raise EnveloppeInvalide("Version de sauvegarde inconnue.")
    for cle, longueur, octets in (("salt", 24, 16), ("iv", 16, 12)):
        valeur = env[cle]
        if not isinstance(valeur, str) or len(valeur) != longueur:
            raise EnveloppeInvalide("Sauvegarde invalide.")
        try:
            if len(base64.b64decode(valeur, validate=True)) != octets:
                raise EnveloppeInvalide("Sauvegarde invalide.")
        except binascii.Error:
            raise EnveloppeInvalide("Sauvegarde invalide.") from None
    data = env["data"]
    if not isinstance(data, str) or len(data) < 24 or len(data) % 4:
        raise EnveloppeInvalide("Sauvegarde invalide.")
    if not BASE64.fullmatch(data.encode("ascii", "replace")):
        raise EnveloppeInvalide("Sauvegarde invalide.")


@dataclass
class Config:
    code: str
    dossier: Path
    visionneuse: Path
    hote: str = "0.0.0.0"
    port: int = 8787


@dataclass
class Etat:
    sessions: dict[str, float] = field(default_factory=dict)
    echecs: dict[str, list[float]] = field(default_factory=dict)
    verrou: threading.Lock = field(default_factory=threading.Lock)
    ecriture: threading.Lock = field(default_factory=threading.Lock)


def enregistrer(dossier: Path, brut: bytes, maintenant: datetime | None = None) -> tuple[str, bool]:
    """Écrit la sauvegarde de façon atomique. Renvoie (nom relatif, nouveau ?)."""
    empreinte = hashlib.sha256(brut).hexdigest()
    for existant in dossier.glob(f"*/journal-avf-*-{empreinte[:8]}.avf"):
        if hashlib.sha256(existant.read_bytes()).hexdigest() == empreinte:
            return existant.relative_to(dossier).as_posix(), False
    maintenant = maintenant or datetime.now()
    annee = dossier / f"{maintenant:%Y}"
    annee.mkdir(parents=True, exist_ok=True)
    nom = f"journal-avf-{maintenant:%Y-%m-%d_%H%M%S}-{empreinte[:8]}.avf"
    cible = annee / nom
    fd, tmp = tempfile.mkstemp(prefix=".envoi-", suffix=".tmp", dir=annee)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(brut)
            f.flush()
            os.fsync(f.fileno())
        if cible.exists():
            raise FileExistsError(nom)
        os.replace(tmp, cible)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    if hasattr(os, "O_DIRECTORY"):
        dfd = os.open(annee, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    return cible.relative_to(dossier).as_posix(), True


def lister(dossier: Path) -> list[dict]:
    resultats = []
    for chemin in dossier.glob("*/journal-avf-*.avf"):
        nom = chemin.relative_to(dossier).as_posix()
        m = NOM_FICHIER.match(nom)
        if not m:
            continue
        recu = datetime.strptime(m.group(2), "%Y-%m-%d_%H%M%S")
        resultats.append({"nom": nom, "recu": recu.isoformat(timespec="seconds"),
                          "taille": chemin.stat().st_size, "empreinte": m.group(3)})
    return sorted(resultats, key=lambda r: r["recu"], reverse=True)


def chemin_sur(dossier: Path, nom: str) -> Path | None:
    if not NOM_FICHIER.match(nom):
        return None
    chemin = (dossier / nom).resolve()
    if dossier.resolve() not in chemin.parents or not chemin.is_file():
        return None
    return chemin


def taille_lisible(n: int) -> str:
    for unite in ("o", "Ko", "Mo"):
        if n < 1024 or unite == "Mo":
            return f"{n:.0f} {unite}" if unite == "o" else f"{n:.1f} {unite}".replace(".", ",")
        n /= 1024
    return str(n)


STYLE = """
:root{color-scheme:dark;--bg:#14110d;--card:#1f1a14;--line:#3a3127;--text:#f3ece2;--soft:#c3b6a4;--accent:#f0a64a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:0 auto;padding:24px 16px 48px}h1{font-size:1.4rem;margin:0 0 4px}h2{font-size:1.1rem;margin:28px 0 8px}
p{color:var(--soft);margin:6px 0}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin-top:14px}
label{display:block;margin:8px 0}input[type=file],input[type=password]{width:100%;padding:10px;border-radius:10px;border:1px solid var(--line);background:#0f0d0a;color:var(--text);font:inherit}
button,.bouton{display:inline-block;padding:10px 16px;border-radius:10px;border:0;background:var(--accent);color:#1b1208;font:inherit;font-weight:600;text-decoration:none;cursor:pointer}
button[disabled]{opacity:.5}.secondaire{background:transparent;color:var(--accent);border:1px solid var(--line)}
ul{list-style:none;padding:0;margin:0}li{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;padding:10px 0;border-top:1px solid var(--line)}
li:first-child{border-top:0}.meta{color:var(--soft);font-size:.9rem}.actions{display:flex;gap:8px}#etat{min-height:1.5em}
.alerte{border-color:#7a5a2a}
"""


def page(titre: str, corps: str) -> bytes:
    return (f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"<title>{html.escape(titre)}</title><style>{STYLE}</style></head>"
            f"<body><main>{corps}</main></body></html>").encode("utf-8")


def page_connexion(message: str = "") -> bytes:
    msg = f"<p role='alert'>{html.escape(message)}</p>" if message else ""
    return page("Journal AVF — serveur maison", f"""
<h1>Journal AVF — serveur maison</h1><p>Serveur local. Les sauvegardes restent chiffrées.</p>
<form class="card" method="post" action="/connexion">{msg}
<label>Code d'accès<input type="password" name="code" autocomplete="current-password" required autofocus></label>
<button>Se connecter</button></form>""")


SCRIPT_ACCUEIL = """<script>
'use strict';
const $=id=>document.getElementById(id);
if(!window.isSecureContext){$('non-local').hidden=false;
  for(const a of document.querySelectorAll('.ouvrir'))a.remove();}
$('envoyer').onclick=async()=>{
  const f=$('fichier').files[0],b=$('envoyer');
  if(!f){$('etat').textContent='Choisis d’abord un fichier .avf.';return}
  b.disabled=true;$('etat').textContent='Envoi en cours…';
  try{
    const r=await fetch('/api/sauvegardes',{method:'PUT',body:f,headers:{'X-Requested-With':'journal-avf',
      'Content-Type':'application/octet-stream'}});
    const j=await r.json().catch(()=>({}));
    if(!r.ok)throw Error(j.erreur||('Erreur '+r.status));
    $('etat').textContent=j.nouveau?'Sauvegarde reçue et enregistrée.':'Cette sauvegarde était déjà enregistrée.';
    setTimeout(()=>location.reload(),1200);
  }catch(e){$('etat').textContent='Échec : '+e.message}finally{b.disabled=false}
};
</script>"""


def page_accueil(sauvegardes: list[dict]) -> bytes:
    lignes = []
    for s in sauvegardes:
        nom = html.escape(s["nom"])
        lien = quote(s["nom"])
        recu = datetime.fromisoformat(s["recu"]).strftime("%d/%m/%Y à %H:%M")
        lignes.append(
            f"<li><div><div>Reçue le {recu}</div><div class='meta'>{taille_lisible(s['taille'])} · "
            f"empreinte {html.escape(s['empreinte'])}</div></div><div class='actions'>"
            f"<a class='bouton ouvrir' href='/visionneuse?fichier={lien}'>Ouvrir</a>"
            f"<a class='bouton secondaire' href='/api/sauvegardes/{lien}' download='{nom.split('/')[-1]}'>"
            f"Télécharger</a></div></li>")
    liste = "<ul>" + "".join(lignes) + "</ul>" if lignes else "<p>Aucune sauvegarde reçue pour l'instant.</p>"
    return page("Journal AVF — serveur maison", f"""
<h1>Journal AVF — serveur maison</h1>
<p>Les fichiers sont conservés tels qu'ils ont été chiffrés par l'app. Le serveur ne connaît pas la phrase de passe.</p>
<section class="card"><h2 style="margin-top:0">Envoyer une sauvegarde</h2>
<p>Dans l'app : Réglages → Créer une sauvegarde chiffrée. Puis choisis le fichier <code>.avf</code> ici.</p>
<label>Fichier de sauvegarde<input id="fichier" type="file" accept=".avf,application/octet-stream"></label>
<button id="envoyer">Envoyer</button><p id="etat" role="status"></p></section>
<section class="card alerte" id="non-local" hidden><p>Pour ouvrir une sauvegarde, utilise cette page sur le PC qui fait tourner
le serveur, à l'adresse <strong>http://localhost:8787</strong>. Le déchiffrement est impossible depuis une autre adresse en HTTP.</p></section>
<h2>Sauvegardes reçues</h2><section class="card">{liste}</section>
<p><a href="/deconnexion" style="color:var(--soft)">Se déconnecter</a></p>""" + SCRIPT_ACCUEIL)


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "JournalAVF"
    sys_version = ""
    config: Config
    etat: Etat

    # -- utilitaires ---------------------------------------------------------
    def log_message(self, fmt: str, *args) -> None:  # pas de requêtes complètes ni de contenu
        sys.stderr.write(f"{self.log_date_time_string()} {self.command} {urlsplit(self.path).path} "
                         f"{args[1] if len(args) > 1 else ''}\n")

    def entetes_communs(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")

    def repondre(self, code: int, corps: bytes, type_: str = "text/html; charset=utf-8",
                 entetes: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(corps)))
        if type_.startswith("text/html"):
            self.send_header("Content-Security-Policy", CSP)
        self.entetes_communs()
        for k, v in (entetes or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corps)

    def json(self, code: int, objet) -> None:
        self.repondre(code, json.dumps(objet, ensure_ascii=False).encode("utf-8"),
                      "application/json; charset=utf-8")

    def rediriger(self, cible: str, entetes: dict | None = None) -> None:
        self.send_response(303)
        self.send_header("Location", cible)
        self.send_header("Content-Length", "0")
        self.entetes_communs()
        for k, v in (entetes or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def jeton(self) -> str | None:
        for morceau in self.headers.get("Cookie", "").split(";"):
            nom, _, valeur = morceau.strip().partition("=")
            if nom == "avf_session":
                return valeur
        return None

    def connecte(self) -> bool:
        jeton = self.jeton()
        if not jeton:
            return False
        with self.etat.verrou:
            fin = self.etat.sessions.get(jeton)
            if fin is None:
                return False
            if fin < time.time():
                del self.etat.sessions[jeton]
                return False
            return True

    def lire_corps(self, maximum: int) -> bytes | None:
        try:
            longueur = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return None
        if longueur < 0 or longueur > maximum:
            return None
        return self.rfile.read(longueur)

    # -- routes -------------------------------------------------------------
    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        url = urlsplit(self.path)
        if url.path == "/sante":
            return self.repondre(200, b"ok", "text/plain; charset=utf-8")
        if url.path == "/connexion":
            return self.repondre(200, page_connexion())
        if url.path == "/deconnexion":
            jeton = self.jeton()
            with self.etat.verrou:
                self.etat.sessions.pop(jeton or "", None)
            return self.rediriger("/connexion", {"Set-Cookie": "avf_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict"})
        if not self.connecte():
            if url.path.startswith("/api/"):
                return self.json(401, {"erreur": "Connexion requise."})
            return self.rediriger("/connexion")
        if url.path == "/":
            return self.repondre(200, page_accueil(lister(self.config.dossier)))
        if url.path == "/api/sauvegardes":
            return self.json(200, lister(self.config.dossier))
        if url.path.startswith("/api/sauvegardes/"):
            chemin = chemin_sur(self.config.dossier, unquote(url.path[len("/api/sauvegardes/"):]))
            if not chemin:
                return self.json(404, {"erreur": "Sauvegarde introuvable."})
            return self.repondre(200, chemin.read_bytes(), "application/octet-stream",
                                 {"Content-Disposition": f'attachment; filename="{chemin.name}"'})
        if url.path == "/visionneuse":
            if not self.config.visionneuse.is_file():
                return self.repondre(503, page("Visionneuse absente", "<h1>Visionneuse absente</h1>"
                                     "<p>Exécute <code>python serveur/visionneuse.py</code> puis relance le serveur.</p>"))
            return self.repondre(200, self.config.visionneuse.read_bytes())
        return self.repondre(404, page("Introuvable", "<h1>Page introuvable</h1><p><a href='/'>Accueil</a></p>"))

    def do_POST(self) -> None:
        if urlsplit(self.path).path != "/connexion":
            return self.repondre(404, b"", "text/plain")
        ip = self.client_address[0]
        maintenant = time.time()
        with self.etat.verrou:
            recents = [t for t in self.etat.echecs.get(ip, []) if t > maintenant - ECHECS_FENETRE]
            self.etat.echecs[ip] = recents
        if len(recents) >= ECHECS_MAX:
            return self.repondre(429, page_connexion("Trop d'essais. Réessaie dans quelques minutes."))
        corps = self.lire_corps(2048) or b""
        code = parse_qs(corps.decode("utf-8", "replace")).get("code", [""])[0]
        if not hmac.compare_digest(code.encode("utf-8"), self.config.code.encode("utf-8")):
            with self.etat.verrou:
                self.etat.echecs.setdefault(ip, []).append(maintenant)
            time.sleep(1)
            return self.repondre(403, page_connexion("Code incorrect."))
        jeton = secrets.token_urlsafe(32)
        with self.etat.verrou:
            self.etat.echecs.pop(ip, None)
            self.etat.sessions = {j: f for j, f in self.etat.sessions.items() if f > maintenant}
            self.etat.sessions[jeton] = maintenant + SESSION_DUREE
        self.rediriger("/", {"Set-Cookie": f"avf_session={jeton}; Path=/; Max-Age={SESSION_DUREE}; "
                                           "HttpOnly; SameSite=Strict"})

    def do_PUT(self) -> None:
        if urlsplit(self.path).path != "/api/sauvegardes":
            return self.json(404, {"erreur": "Introuvable."})
        if not self.connecte():
            return self.json(401, {"erreur": "Connexion requise."})
        if self.headers.get("X-Requested-With") != "journal-avf":
            return self.json(400, {"erreur": "Requête refusée."})
        try:
            longueur = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self.json(411, {"erreur": "Taille du fichier inconnue."})
        if longueur > MAX_FILE:
            self.close_connection = True
            return self.json(413, {"erreur": "Fichier trop volumineux."})
        brut = self.lire_corps(MAX_FILE)
        if brut is None or len(brut) != longueur:
            return self.json(400, {"erreur": "Envoi incomplet."})
        try:
            verifier_enveloppe(brut)
        except EnveloppeInvalide as e:
            return self.json(422, {"erreur": str(e)})
        with self.etat.ecriture:
            nom, nouveau = enregistrer(self.config.dossier, brut)
        self.json(201 if nouveau else 200, {"nom": nom, "nouveau": nouveau})


def creer_serveur(config: Config) -> ThreadingHTTPServer:
    config.dossier.mkdir(parents=True, exist_ok=True)
    gestionnaire = type("GestionnaireConfigure", (Gestionnaire,), {"config": config, "etat": Etat()})
    serveur = ThreadingHTTPServer((config.hote, config.port), gestionnaire)
    serveur.daemon_threads = True
    return serveur


def config_depuis_env() -> Config:
    code = os.environ.get("CODE_ACCES", "")
    if len(code) < 8:
        sys.exit("CODE_ACCES doit contenir au moins 8 caractères (voir serveur/README.md).")
    ici = Path(__file__).resolve().parent
    return Config(code=code,
                  dossier=Path(os.environ.get("DOSSIER_DONNEES", ici / "donnees")),
                  visionneuse=Path(os.environ.get("VISIONNEUSE", ici / "visionneuse.html")),
                  hote=os.environ.get("HOTE", "0.0.0.0"),
                  port=int(os.environ.get("PORT", "8787")))


if __name__ == "__main__":
    cfg = config_depuis_env()
    srv = creer_serveur(cfg)
    print(f"Journal AVF — serveur maison sur http://{cfg.hote}:{cfg.port} (données : {cfg.dossier})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
