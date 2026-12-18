"""Tests du serveur maison, avec des enveloppes fictives (aucune donnée réelle)."""

from __future__ import annotations

import base64
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import urlencode

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))

import serveur  # noqa: E402
import visionneuse  # noqa: E402

CODE = "code-de-test-1234"


def enveloppe(octets: bytes = b"contenu fictif chiffre", v=1) -> bytes:
    b = lambda n: base64.b64encode(os.urandom(n)).decode()  # noqa: E731
    return json.dumps({"v": v, "salt": b(16), "iv": b(12),
                       "data": base64.b64encode(octets + os.urandom(16)).decode()}).encode()


class TestServeur(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        racine = Path(self.tmp.name)
        self.dossier = racine / "donnees"
        vis = racine / "visionneuse.html"
        vis.write_text("<!DOCTYPE html><p>visionneuse</p>", encoding="utf-8")
        self.srv = serveur.creer_serveur(serveur.Config(code=CODE, dossier=self.dossier, visionneuse=vis,
                                                        hote="127.0.0.1", port=0))
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def req(self, methode, chemin, corps=None, entetes=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request(methode, chemin, body=corps, headers=entetes or {})
        r = c.getresponse()
        data = r.read()
        c.close()
        return r, data

    def connexion(self, code=CODE):
        r, _ = self.req("POST", "/connexion", urlencode({"code": code}),
                        {"Content-Type": "application/x-www-form-urlencoded"})
        cookie = r.getheader("Set-Cookie") or ""
        return r, cookie.split(";")[0]

    def envoyer(self, cookie, corps):
        return self.req("PUT", "/api/sauvegardes", corps,
                        {"Cookie": cookie, "X-Requested-With": "journal-avf"})

    def test_sante_sans_connexion(self):
        r, data = self.req("GET", "/sante")
        self.assertEqual((r.status, data), (200, b"ok"))

    def test_refus_sans_code(self):
        r, _ = self.req("GET", "/")
        self.assertEqual((r.status, r.getheader("Location")), (303, "/connexion"))
        r, _ = self.req("GET", "/api/sauvegardes")
        self.assertEqual(r.status, 401)
        r, _ = self.req("PUT", "/api/sauvegardes", enveloppe(), {"X-Requested-With": "journal-avf"})
        self.assertEqual(r.status, 401)
        r, _ = self.req("GET", "/visionneuse")
        self.assertEqual(r.status, 303)
        self.assertFalse(self.dossier.exists() and any(self.dossier.rglob("*.avf")))

    def test_mauvais_code(self):
        r, cookie = self.connexion("mauvais-code")
        self.assertEqual(r.status, 403)
        self.assertEqual(cookie, "")

    def test_cookie_protege(self):
        r, _ = self.req("POST", "/connexion", urlencode({"code": CODE}),
                        {"Content-Type": "application/x-www-form-urlencoded"})
        entete = r.getheader("Set-Cookie")
        self.assertIn("HttpOnly", entete)
        self.assertIn("SameSite=Strict", entete)
        self.assertIn("default-src 'none'", self.req("GET", "/connexion")[0].getheader("Content-Security-Policy"))

    def test_envoi_valide_liste_et_telechargement(self):
        _, cookie = self.connexion()
        corps = enveloppe()
        r, data = self.envoyer(cookie, corps)
        self.assertEqual(r.status, 201, data)
        nom = json.loads(data)["nom"]
        self.assertRegex(nom, serveur.NOM_FICHIER)
        self.assertEqual((self.dossier / nom).read_bytes(), corps)
        self.assertEqual([p.name for p in self.dossier.rglob("*.tmp")], [])
        r, data = self.req("GET", "/api/sauvegardes", entetes={"Cookie": cookie})
        self.assertEqual([s["nom"] for s in json.loads(data)], [nom])
        r, data = self.req("GET", "/api/sauvegardes/" + nom, entetes={"Cookie": cookie})
        self.assertEqual((r.status, data), (200, corps))
        r, data = self.req("GET", "/", entetes={"Cookie": cookie})
        self.assertIn(nom.encode(), data)

    def test_secours_accepte(self):
        _, cookie = self.connexion()
        r, _ = self.envoyer(cookie, enveloppe(v="rescue-1"))
        self.assertEqual(r.status, 201)

    def test_deduplication(self):
        _, cookie = self.connexion()
        corps = enveloppe()
        r1, d1 = self.envoyer(cookie, corps)
        r2, d2 = self.envoyer(cookie, corps)
        self.assertEqual((r1.status, r2.status), (201, 200))
        self.assertEqual(json.loads(d1)["nom"], json.loads(d2)["nom"])
        self.assertFalse(json.loads(d2)["nouveau"])
        self.assertEqual(len(list(self.dossier.rglob("*.avf"))), 1)

    def test_enveloppes_invalides(self):
        _, cookie = self.connexion()
        bon = json.loads(enveloppe())
        mauvais = [b"pas du json", b"[]", json.dumps({**bon, "v": 2}).encode(),
                   json.dumps({**bon, "v": True}).encode(), json.dumps({**bon, "salt": "court"}).encode(),
                   json.dumps({**bon, "iv": "!" * 16}).encode(), json.dumps({**bon, "data": "@@@@" * 10}).encode(),
                   json.dumps({**bon, "extra": 1}).encode(), json.dumps({"records": []}).encode()]
        for corps in mauvais:
            r, _ = self.envoyer(cookie, corps)
            self.assertEqual(r.status, 422, corps[:40])
        self.assertEqual(list(self.dossier.rglob("*.avf")), [])

    def test_entete_requis(self):
        _, cookie = self.connexion()
        r, _ = self.req("PUT", "/api/sauvegardes", enveloppe(), {"Cookie": cookie})
        self.assertEqual(r.status, 400)

    def test_trop_volumineux(self):
        _, cookie = self.connexion()
        ancien = serveur.MAX_FILE
        serveur.MAX_FILE = 200
        try:
            r, _ = self.envoyer(cookie, enveloppe(b"x" * 400))
        finally:
            serveur.MAX_FILE = ancien
        self.assertEqual(r.status, 413)
        self.assertEqual(list(self.dossier.rglob("*.avf")), [])

    def test_chemins_refuses(self):
        _, cookie = self.connexion()
        secret = Path(self.tmp.name) / "secret.avf"
        secret.write_text("secret")
        for chemin in ["../secret.avf", "..%2Fsecret.avf", "2026/../../secret.avf",
                       "2026/journal-avf-2026-01-01_000000-0000000.avf", "%2E%2E/secret.avf"]:
            r, data = self.req("GET", "/api/sauvegardes/" + chemin, entetes={"Cookie": cookie})
            self.assertEqual(r.status, 404, chemin)
            self.assertNotIn(b"secret", data)

    def test_visionneuse_servie(self):
        _, cookie = self.connexion()
        r, data = self.req("GET", "/visionneuse?fichier=x", entetes={"Cookie": cookie})
        self.assertEqual(r.status, 200)
        self.assertIn(b"visionneuse", data)

    def test_deconnexion(self):
        _, cookie = self.connexion()
        self.req("GET", "/deconnexion", entetes={"Cookie": cookie})
        r, _ = self.req("GET", "/api/sauvegardes", entetes={"Cookie": cookie})
        self.assertEqual(r.status, 401)

    def test_limite_essais(self):
        ancien = serveur.ECHECS_MAX
        serveur.ECHECS_MAX = 2
        try:
            self.connexion("faux-1")
            self.connexion("faux-2")
            r, cookie = self.connexion()
        finally:
            serveur.ECHECS_MAX = ancien
        self.assertEqual((r.status, cookie), (429, ""))


class TestVisionneuse(unittest.TestCase):
    def test_generation_depuis_app(self):
        source = (ICI.parent.parent / "app" / "index.html").read_text(encoding="utf-8")
        html = visionneuse.generer(source)
        self.assertNotIn("localStorage", html)
        self.assertNotIn("'journal-avf-v1'", html)
        self.assertIn("connect-src 'self'", html)
        self.assertIn('id="visionneuse-bandeau"', html)
        self.assertLess(html.index("window.memoireVisionneuse="), html.index("window.__errs"))

    def test_refus_si_app_change(self):
        with self.assertRaises(SystemExit):
            visionneuse.generer("<html><body><script>\n'use strict';\nwindow.__errs</script></body></html>")


if __name__ == "__main__":
    unittest.main()
