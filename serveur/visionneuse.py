"""Génère la visionneuse à partir de app/index.html, sans modifier l'app.

Transformations :
- `localStorage` est remplacé par un stockage en mémoire : rien n'est écrit sur
  le PC et tout disparaît au rechargement de la page ;
- la clé du journal est remplacée par une clé propre à la visionneuse ;
- la politique de sécurité autorise uniquement les requêtes vers ce serveur
  (`connect-src 'self'`), pour charger la sauvegarde choisie ;
- un bandeau et un script de chargement sont ajoutés.

Le script s'arrête si l'app a changé au point que ces remplacements ne sont plus
sûrs (nombre d'occurrences différent) : il faut alors relire et adapter ce fichier.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

STOCKAGE = """<script>
'use strict';
// Visionneuse : stockage en mémoire uniquement, effacé au rechargement.
window.memoireVisionneuse=(()=>{const m=new Map();return Object.freeze({
  getItem:k=>m.has(String(k))?m.get(String(k)):null,setItem:(k,v)=>{m.set(String(k),String(v))},
  removeItem:k=>{m.delete(String(k))},clear:()=>m.clear(),key:i=>[...m.keys()][i]??null,
  get length(){return m.size}})})();
</script>
"""

BANDEAU = """<div id="visionneuse-bandeau" role="note" style="padding:6px 12px;background:#3a2a12;color:#f6e7cf;
font:13px/1.4 system-ui,sans-serif;text-align:center;border-bottom:1px solid #6b4d22">
<strong>Visionneuse</strong> · rien n'est conservé sur ce PC · <a href="/" style="color:#f0a64a">Sauvegardes</a>
<div id="visionneuse-etat"></div></div>
"""

CHARGEUR = """<script>
'use strict';
(async()=>{
  const etat=s=>{document.getElementById('visionneuse-etat').textContent=s};
  // Les sauvegardes créées depuis la visionneuse restent possibles, mais aucune modification n'est conservée.
  const nom=new URLSearchParams(location.search).get('fichier');
  if(!nom){etat('Aucune sauvegarde choisie.');return}
  if(!window.isSecureContext||!crypto.subtle){etat('Ouvre cette page via http://localhost pour déchiffrer.');return}
  try{
    const r=await fetch('/api/sauvegardes/'+nom.split('/').map(encodeURIComponent).join('/'),{credentials:'same-origin'});
    if(!r.ok)throw Error(r.status===401?'connexion requise':'fichier introuvable');
    const fichier=new File([await r.blob()],nom.split('/').pop(),{type:'application/octet-stream'});
    const dt=new DataTransfer();dt.items.add(fichier);
    show('settings');
    const champ=$('restoreFile');champ.files=dt.files;champ.dispatchEvent(new Event('change'));
    champ.scrollIntoView({block:'center'});
    $('pass').focus();
    etat('Saisis la phrase de passe puis « Examiner la sauvegarde » et confirme l’import.');
    $('apply-restore').addEventListener('click',()=>setTimeout(()=>{
      if(records.length)etat('Journal chargé en mémoire : Calendrier, Prises, Analyse et PDF sont disponibles.');
    },1500));
  }catch(e){etat('Chargement impossible : '+e.message+'.')}
})();
</script>
"""

CSP_APP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
           "base-uri 'none'; form-action 'none'")
CSP_VISIONNEUSE = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                   "connect-src 'self'; base-uri 'none'; form-action 'none'")


def remplacer(texte: str, ancien: str, nouveau: str, attendu: int) -> str:
    n = texte.count(ancien)
    if n != attendu:
        raise SystemExit(f"visionneuse : {ancien!r} trouvé {n} fois au lieu de {attendu}. "
                         "app/index.html a changé : adapter serveur/visionneuse.py.")
    return texte.replace(ancien, nouveau)


def generer(source: str) -> str:
    for interdit in ("sessionStorage", "indexedDB", "document.cookie", "memoireVisionneuse"):
        if interdit in source:
            raise SystemExit(f"visionneuse : {interdit} est apparu dans l'app, à examiner avant de générer.")
    texte = remplacer(source, "localStorage", "memoireVisionneuse", 7)
    texte = remplacer(texte, "storageKey='journal-avf-v1'", "storageKey='journal-avf-visionneuse'", 1)
    texte = remplacer(texte, f'content="{CSP_APP}"', f'content="{CSP_VISIONNEUSE}"', 1)
    texte = remplacer(texte, "<script>\n'use strict';\nwindow.__errs", STOCKAGE + "<script>\n'use strict';\nwindow.__errs", 1)
    texte = remplacer(texte, "</script></body></html>", "</script>" + CHARGEUR + "</body></html>", 1)
    debut_corps = texte.index("<body")
    fin_balise = texte.index(">", debut_corps) + 1
    return texte[:fin_balise] + BANDEAU + texte[fin_balise:]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--source", type=Path, default=RACINE / "app" / "index.html")
    p.add_argument("--sortie", type=Path, default=Path(__file__).resolve().parent / "visionneuse.html")
    args = p.parse_args()
    resultat = generer(args.source.read_text(encoding="utf-8"))
    args.sortie.write_text(resultat, encoding="utf-8", newline="\n")
    print(f"Visionneuse générée : {args.sortie}", file=sys.stderr)


if __name__ == "__main__":
    main()
