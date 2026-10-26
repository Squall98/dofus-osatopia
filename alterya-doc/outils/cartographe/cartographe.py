#!/usr/bin/env python3
"""Cartographe Altérya — serveur local de l'outil de relevé des maps.

    py cartographe.py            (ou double-clic sur Cartographe.bat)

Ce qu'il fait : ouvre l'outil dans le navigateur et sert deux routes locales.
Quand on tape un ID de map dans l'outil, la page appelle `/api/map/<id>` ; ce
serveur va chercher le contenu réel sur la VM par SSH (`scripts/dump-map.py`)
et le renvoie. Aucun copier-coller, aucune commande à lancer à la main.

Rien à installer : on appelle le client `ssh` du système en sous-processus,
donc pas de dépendance Python tierce (paramiko & co).

Le port par défaut est 8765 ; en cas de conflit on prend le suivant libre.
"""

import http.server
import json
import os
import socket
import socketserver
import subprocess
import sys
import threading
import urllib.parse
import webbrowser

# La console Windows est en cp1252 : sans ça, un accent dans un print() tue le
# serveur au démarrage (UnicodeEncodeError).
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

VM = os.environ.get("ALTERYA_VM", "root@IP-DU-SERVEUR")
DIST = os.environ.get("ALTERYA_DIST", "/opt/oneair")
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "cartographe.html")
PORT = int(os.environ.get("ALTERYA_PORT", "8765"))


def ssh(cmd, timeout=60):
    """Exécute une commande sur la VM. Rend (ok, sortie)."""
    try:
        # encoding explicite : sans lui, Python décode la sortie de la VM avec
        # l'encodage Windows (cp1252) et les accents arrivent en mojibake.
        r = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", VM, cmd],
            capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace")
        if r.returncode != 0:
            return False, (r.stderr or r.stdout or "").strip()
        return True, r.stdout.strip()
    except FileNotFoundError:
        return False, "Client `ssh` introuvable sur cette machine."
    except subprocess.TimeoutExpired:
        return False, "La VM n'a pas répondu (timeout)."
    except Exception as e:                                    # pragma: no cover
        return False, str(e)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):                                # silence
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path

        if path in ("/", "/index.html"):
            try:
                with open(PAGE, "rb") as fh:
                    self._send(200, fh.read(), "text/html; charset=utf-8")
            except OSError:
                self._send(500, "cartographe.html introuvable", "text/plain; charset=utf-8")
            return

        # état de la connexion à la VM
        if path == "/api/ping":
            ok, out = ssh("echo ok", timeout=20)
            self._send(200, json.dumps({"ok": ok, "vm": VM, "detail": out}))
            return

        # contenu réel d'une map
        if path.startswith("/api/map/"):
            mid = path.rsplit("/", 1)[-1]
            if not mid.isdigit():
                self._send(400, json.dumps({"error": "ID de map invalide"}))
                return
            ok, out = ssh(f"cd {DIST} && python3 scripts/dump-map.py {mid}", timeout=90)
            if not ok:
                self._send(502, json.dumps({"error": "VM injoignable ou script absent", "detail": out}))
                return
            try:
                self._send(200, json.dumps(json.loads(out)))
            except json.JSONDecodeError:
                self._send(502, json.dumps({"error": "réponse illisible de la VM", "detail": out[:400]}))
            return

        # recherche d'une map par coordonnées : /api/find?x=-26&y=38
        if path == "/api/find":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            x, y = q.get("x", [""])[0], q.get("y", [""])[0]
            try:
                int(x); int(y)
            except ValueError:
                self._send(400, json.dumps({"error": "coordonnées invalides"}))
                return
            # dump-map.py --find porte déjà le décodage latin-1 des noms de zones
            # et l'assemblage « Zone (Sous-zone) » : on ne duplique pas le SQL ici.
            ok, out = ssh(f"cd {DIST} && python3 scripts/dump-map.py --find {int(x)} {int(y)}",
                          timeout=90)
            if not ok:
                self._send(502, json.dumps({"error": "recherche impossible", "detail": out}))
                return
            try:
                self._send(200, json.dumps(json.loads(out)))
            except json.JSONDecodeError:
                self._send(502, json.dumps({"error": "réponse illisible", "detail": out[:300]}))
            return

        # audit : /api/audit  |  /api/audit?zone=x,y&deep=1  |  ?subarea=982
        if path == "/api/audit":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            args = []
            if q.get("zone"):
                try:
                    zx, zy = q["zone"][0].split(",")
                    args += ["--zone", str(int(zx)), str(int(zy)),
                             "--radius", str(int(q.get("radius", ["3"])[0]))]
                except ValueError:
                    self._send(400, json.dumps({"error": "zone invalide"}))
                    return
            if q.get("subarea"):
                args += ["--subarea", str(int(q["subarea"][0]))]
            if q.get("deep"):
                args.append("--deep")
            if q.get("strict"):
                args.append("--strict")
            # le rapport est devenu sélectif (l'utilisateur coche des groupes),
            # donc on rapatrie largement plutôt que les 400 cartes par défaut.
            args += ["--limit", str(min(5000, int(q.get("limit", ["3000"])[0])))]
            ok, out = ssh(f"cd {DIST} && python3 scripts/audit-maps.py " + " ".join(args) + " 2>/dev/null",
                          timeout=900)
            if not ok:
                self._send(502, json.dumps({"error": "audit impossible", "detail": out}))
                return
            try:
                self._send(200, json.dumps(json.loads(out)))
            except json.JSONDecodeError:
                self._send(502, json.dumps({"error": "réponse illisible", "detail": out[:300]}))
            return

        # vue de zone : les cartes autour de X,Y
        if path == "/api/zone":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            try:
                x, y = int(q.get("x", ["0"])[0]), int(q.get("y", ["0"])[0])
                r = max(1, min(8, int(q.get("r", ["4"])[0])))
            except ValueError:
                self._send(400, json.dumps({"error": "coordonnées invalides"}))
                return
            sqlq = (f"SELECT p.X,p.Y,p.Id,m.SubareaId FROM map_positions p JOIN maps m ON m.Id=p.Id "
                    f"WHERE p.X BETWEEN {x - r} AND {x + r} AND p.Y BETWEEN {y - r} AND {y + r};")
            cmd = ("docker exec giny-mysql sh -c "
                   "'mysql -uroot -p\"$MYSQL_ROOT_PASSWORD\" -D giny_world -N -e \"" + sqlq + "\"' 2>/dev/null")
            ok, out = ssh(f"cd {DIST} && {cmd}", timeout=90)
            cells = {}
            if ok:
                for line in out.splitlines():
                    p = line.split("\t")
                    if len(p) >= 3 and p[0].lstrip("-").isdigit():
                        cells.setdefault(f"{p[0]},{p[1]}", []).append(int(p[2]))
            self._send(200, json.dumps({"ok": ok, "center": {"x": x, "y": y}, "r": r, "cells": cells}))
            return

        self._send(404, json.dumps({"error": "route inconnue"}))

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n).decode("utf-8")
            json.loads(body)                       # validation
        except Exception:
            self._send(400, json.dumps({"error": "corps JSON invalide"}))
            return

        # /api/sql : prévisualise le SQL   |   /api/apply : l'exécute
        if path in ("/api/sql", "/api/apply"):
            apply = path == "/api/apply"
            remote = f"/tmp/cartographe-{os.getpid()}.json"
            # on pousse le relevé par stdin de ssh, sans fichier temporaire local
            try:
                push = subprocess.run(
                    ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", VM,
                     f"cat > {remote}"], input=body, capture_output=True, text=True, timeout=60,
                    encoding="utf-8", errors="replace")
                if push.returncode != 0:
                    self._send(502, json.dumps({"error": "envoi du relevé impossible",
                                                "detail": push.stderr.strip()}))
                    return
            except Exception as e:
                self._send(502, json.dumps({"error": str(e)}))
                return

            flag = " --apply" if apply else " --json"
            ok, out = ssh(f"cd {DIST} && python3 scripts/apply-fix.py {remote}{flag}; rm -f {remote}",
                          timeout=300)
            if apply:
                self._send(200 if ok else 502, json.dumps({"ok": ok, "output": out}))
                return
            try:
                self._send(200, json.dumps(json.loads(out)))
            except json.JSONDecodeError:
                self._send(502, json.dumps({"error": "réponse illisible", "detail": out[:400]}))
            return

        self._send(404, json.dumps({"error": "route inconnue"}))


def free_port(start):
    for p in range(start, start + 20):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    return start


def main():
    port = free_port(PORT)
    url = f"http://127.0.0.1:{port}/"

    print("=" * 58)
    print("  Cartographe Alterya")
    print("=" * 58)
    print(f"  Outil    : {url}")
    print(f"  VM       : {VM}")
    print("  Verification de la connexion a la VM...", flush=True)
    ok, detail = ssh("echo ok", timeout=20)
    print("  VM       : " + ("connectee [OK]" if ok else "INJOIGNABLE - " + detail))
    if not ok:
        print("             (l'outil s'ouvre quand meme ; les maps ne se chargeront pas)")
    print()
    print("  Laisse cette fenetre OUVERTE pendant que tu travailles.")
    print("  Pour quitter : Ctrl+C, ou ferme la fenetre.")
    print("=" * 58, flush=True)

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), Handler) as httpd:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n  Arrêté.")


if __name__ == "__main__":
    main()
