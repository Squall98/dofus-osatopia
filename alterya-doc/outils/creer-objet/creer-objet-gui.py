#!/usr/bin/env python3
"""Fenêtre pour créer un objet Alteria sans toucher au JSON.

    python creer-objet-gui.py

Remplit une fiche (nom, description, type, niveau, stats, icône PNG, ligne
de texte libre), tire un id d'objet et un id d'icône libres, écrit la fiche
dans fiches/ puis lance creer-objet.py --base (client D:/OneAir-Local + base
locale). Jeu FERMÉ pendant la création. Si une ligne de texte libre est
utilisée (effet maison), le World local est relancé automatiquement.
"""
import json
import os
import random
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

HERE = os.path.dirname(os.path.abspath(__file__))
CLIENT_LIB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "serveur-alteria", "oneair", "client"))
ONEAIR = os.path.normpath(os.path.join(CLIENT_LIB, ".."))
sys.path.insert(0, CLIENT_LIB)
import d2o  # noqa: E402
import d2i  # noqa: E402

CLIENT = "D:/OneAir-Local"
FICHES = os.path.join(HERE, "fiches")
LIBRE = "✎ Texte libre…"
TYPES_EQUIPEMENT = [1, 9, 10, 11, 16, 17, 82, 18, 121, 23, 169]  # amulette, anneau, ceinture, bottes, chapeau, cape, bouclier, familier, montilier, dofus, trophée


def charger_donnees():
    tr = d2i.load(os.path.join(CLIENT, "data/i18n/i18n_fr.d2i"))
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/Effects.d2o"))
    effets = []
    for k in sorted(i):
        e = d2o.read(d, i, c, k)
        if e["characteristic"] >= 0 and e["boost"] and e["active"]:
            txt = tr(e["descriptionId"]) or ""
            label = re.sub(r"\{[^}]*\}", "", txt).replace("#1", "").replace("#2", "").strip()
            label = re.sub(r"\s+", " ", label)
            if label:
                effets.append((k, f"{label}  [{k}]"))
    effets.sort(key=lambda x: x[1].lower())
    effets_ids = set(i)

    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/ItemTypes.d2o"))
    types = []
    for k in TYPES_EQUIPEMENT:
        if k in i:
            types.append((k, tr(d2o.read(d, i, c, k)["nameId"]) or str(k)))

    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/Items.d2o"))
    items_ids = set(i)
    modeles = {}
    icones = set()
    for k in i:
        it = d2o.read(d, i, c, k)
        icones.add(it["iconId"])
        t = it["typeId"]
        if t in TYPES_EQUIPEMENT and t not in modeles and it["possibleEffects"] and k < 30000:
            modeles[t] = (k, it["iconId"])
    return effets, effets_ids, types, items_ids, modeles, icones


def id_libre(occupes, lo, hi):
    while True:
        n = random.randint(lo, hi)
        if n not in occupes:
            return n


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Alteria — créer un objet")
        self.resizable(False, False)
        self.effets, self.effets_ids, self.types, self.items_ids, self.modeles, self.icones = charger_donnees()
        self.png = None
        self.apercu = None
        self.stats = []
        self._construire()

    def _construire(self):
        f = ttk.Frame(self, padding=10)
        f.grid()
        r = 0
        ttk.Label(f, text="Nom").grid(row=r, column=0, sticky="w")
        self.nom = ttk.Entry(f, width=40)
        self.nom.grid(row=r, column=1, columnspan=3, sticky="we")
        r += 1
        ttk.Label(f, text="Description").grid(row=r, column=0, sticky="nw")
        self.desc = tk.Text(f, width=40, height=3)
        self.desc.grid(row=r, column=1, columnspan=3, sticky="we")
        r += 1
        ttk.Label(f, text="Type").grid(row=r, column=0, sticky="w")
        self.type = ttk.Combobox(f, values=[n for _, n in self.types], state="readonly", width=20)
        self.type.current(1 if len(self.types) > 1 else 0)
        self.type.grid(row=r, column=1, sticky="w")
        ttk.Label(f, text="Niveau").grid(row=r, column=2, sticky="e")
        self.niveau = ttk.Spinbox(f, from_=1, to=200, width=6)
        self.niveau.set(60)
        self.niveau.grid(row=r, column=3, sticky="w")
        r += 1
        ttk.Label(f, text="Pods").grid(row=r, column=0, sticky="w")
        self.pods = ttk.Spinbox(f, from_=0, to=10000, width=6)
        self.pods.set(5)
        self.pods.grid(row=r, column=1, sticky="w")
        ttk.Label(f, text="Prix").grid(row=r, column=2, sticky="e")
        self.prix = ttk.Spinbox(f, from_=0, to=100000000, width=10)
        self.prix.set(1000)
        self.prix.grid(row=r, column=3, sticky="w")
        r += 1

        ttk.Separator(f).grid(row=r, column=0, columnspan=4, sticky="we", pady=6)
        r += 1
        ttk.Label(f, text="Icône (PNG)").grid(row=r, column=0, sticky="w")
        ttk.Button(f, text="Choisir un PNG…", command=self.choisir_png).grid(row=r, column=1, sticky="w")
        self.lbl_png = ttk.Label(f, text="aucune : icône du modèle")
        self.lbl_png.grid(row=r, column=2, columnspan=2, sticky="w")
        r += 1
        self.canvas_png = tk.Label(f)
        self.canvas_png.grid(row=r, column=1, sticky="w")
        r += 1

        ttk.Separator(f).grid(row=r, column=0, columnspan=4, sticky="we", pady=6)
        r += 1
        ttk.Label(f, text="Stats").grid(row=r, column=0, sticky="w")
        ttk.Button(f, text="+ Ajouter une stat", command=self.ajouter_stat).grid(row=r, column=1, sticky="w")
        ttk.Label(f, text="(valeur, ou min et max pour une fourchette ; « Texte libre » = ta propre ligne, #1 = la valeur, jamais négative : écris « -#1 cm »)").grid(row=r, column=2, columnspan=2, sticky="w")
        r += 1
        self.zone_stats = ttk.Frame(f)
        self.zone_stats.grid(row=r, column=0, columnspan=4, sticky="we")
        r += 1

        ttk.Separator(f).grid(row=r, column=0, columnspan=4, sticky="we", pady=6)
        r += 1
        self.btn = ttk.Button(f, text="Créer l'objet en local (jeu fermé)", command=self.creer)
        self.btn.grid(row=r, column=0, columnspan=4, pady=4)
        r += 1
        self.sortie = scrolledtext.ScrolledText(f, width=70, height=12, state="disabled", font=("Consolas", 9))
        self.sortie.grid(row=r, column=0, columnspan=4)
        self.ajouter_stat()

    def ajouter_stat(self):
        row = ttk.Frame(self.zone_stats)
        row.pack(fill="x", pady=1)
        cb = ttk.Combobox(row, values=[LIBRE] + [n for _, n in self.effets], state="readonly", width=32)
        cb.pack(side="left")
        txt = ttk.Entry(row, width=28)

        def basculer(_e=None):
            if cb.get() == LIBRE:
                txt.pack(side="left", padx=3, after=cb)
            else:
                txt.pack_forget()
        cb.bind("<<ComboboxSelected>>", basculer)
        vmin = ttk.Spinbox(row, from_=0, to=9999, width=6)
        vmin.set(1)
        vmin.pack(side="left", padx=3)
        vmax = ttk.Spinbox(row, from_=0, to=9999, width=6)
        vmax.set(0)
        vmax.pack(side="left", padx=3)
        ttk.Button(row, text="x", width=2, command=lambda: (row.destroy(), self.stats.remove(entry))).pack(side="left")
        entry = (cb, vmin, vmax, txt)
        self.stats.append(entry)

    def choisir_png(self):
        p = filedialog.askopenfilename(filetypes=[
            ("Images", "*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff *.ico"), ("Tout", "*.*")])
        if not p:
            return
        try:
            from PIL import Image
            img = Image.open(p).convert("RGBA")
            # recadrage carré centré, puis 60x60 comme les icônes du jeu
            w, h = img.size
            c = min(w, h)
            img = img.crop(((w - c) // 2, (h - c) // 2, (w - c) // 2 + c, (h - c) // 2 + c))
            if c > 512:
                img = img.resize((512, 512), Image.LANCZOS)
            os.makedirs(os.path.join(HERE, "icones"), exist_ok=True)
            base = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(p))[0].lower()).strip("-") or "icone"
            out = os.path.join(HERE, "icones", f"{base}.png")
            img.save(out, "PNG", optimize=True)
        except Exception as ex:
            messagebox.showerror("Image", f"Impossible de convertir l'image :\n{ex}")
            return
        self.png = out
        self.lbl_png.config(text=f"{os.path.basename(p)} → carré (60 px inventaire, 256 px infobulle)")
        try:
            self.apercu = tk.PhotoImage(file=out).subsample(4)
            self.canvas_png.config(image=self.apercu, text="")
        except Exception as ex:  # aperçu impossible, pas grave
            self.canvas_png.config(image="", text=f"(aperçu impossible : {ex})")

    def log(self, txt):
        self.sortie.config(state="normal")
        self.sortie.insert("end", txt + "\n")
        self.sortie.see("end")
        self.sortie.config(state="disabled")
        self.update_idletasks()

    def creer(self):
        nom = self.nom.get().strip()
        if not nom:
            messagebox.showerror("Nom", "Donne un nom à l'objet.")
            return
        try:
            out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Dofus.exe"], capture_output=True, text=True).stdout
            if "Dofus.exe" in out:
                messagebox.showerror("Jeu ouvert", "Ferme complètement le jeu avant de créer l'objet.")
                return
        except Exception:
            pass

        type_id = self.types[self.type.current()][0]
        modele, icone_modele = self.modeles.get(type_id, (2469, 9047))
        effets = []
        fiche = {"effets_maison": [], "objets": []}
        occupes = set(self.effets_ids)
        for cb, vmin, vmax, txt in self.stats:
            if cb.current() < 0:
                continue
            a, b = int(vmin.get()), int(vmax.get())
            if cb.get() == LIBRE:
                libre = txt.get().strip()
                if not libre:
                    continue
                if "#1" not in libre:
                    libre = libre + " #1"
                eid = id_libre(occupes, 3100, 3999)
                occupes.add(eid)
                fiche["effets_maison"].append({"id": eid, "texte": libre.replace("#1", "#1{~1~2 à }#2"),
                                               "priorite": 7000 + len(fiche["effets_maison"])})
            else:
                eid = self.effets[cb.current() - 1][0]
            effets.append([eid, a, b] if b > a else [eid, a])
        effet_maison = bool(fiche["effets_maison"])

        gid = id_libre(self.items_ids, 32200, 32767)
        obj = {
            "id": gid, "modele": modele, "nom": nom,
            "description": self.desc.get("1.0", "end").strip(),
            "type": type_id, "niveau": int(self.niveau.get()), "pods": int(self.pods.get()),
            "prix": int(self.prix.get()), "panoplie": -1, "effets": effets,
        }
        if self.png:
            obj["icone"] = id_libre(self.icones, 90100, 99999)
            obj["icone_png"] = os.path.abspath(self.png)
        else:
            obj["icone"] = icone_modele
        fiche["objets"].append(obj)

        os.makedirs(FICHES, exist_ok=True)
        slug = re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-") or "objet"
        path = os.path.join(FICHES, f"{slug}-{gid}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(fiche, fh, ensure_ascii=False, indent=2)
        self.log(f"==> fiche : {path}")
        self.btn.config(state="disabled")
        threading.Thread(target=self._lancer, args=(path, gid, effet_maison), daemon=True).start()

    def _lancer(self, path, gid, reboot):
        def run(cmd, cwd=None):
            p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            for line in p.stdout:
                self.log(line.rstrip())
            return p.wait()

        rc = run([sys.executable, os.path.join(HERE, "creer-objet.py"), path, "--base"])
        if rc != 0:
            self.log(f"!! creer-objet.py a échoué (code {rc})")
            self.btn.config(state="normal")
            return
        if reboot:
            self.log("==> ligne libre = nouvel effet : relance du World local (2 à 4 min)…")
            run(["docker", "compose", "up", "-d", "--no-deps", "--force-recreate", "world"], cwd=ONEAIR)
            import time
            import urllib.request
            for _ in range(60):
                time.sleep(5)
                try:
                    urllib.request.urlopen("http://127.0.0.1:19000/OneAirAudit/resume", timeout=3)
                    self.log("==> World local ONLINE.")
                    break
                except Exception:
                    pass
            else:
                self.log("!! le World ne répond pas encore : vérifier docker logs giny-world")
        else:
            self.log("==> en jeu : tape .items pour recharger les objets.")
        self.log(f"==> Objet créé : id {gid}. En jeu : .item {gid} 1")
        self.items_ids.add(gid)
        self.effets_ids |= occupes
        self.btn.config(state="normal")


if __name__ == "__main__":
    App().mainloop()
