#!/usr/bin/env python3
"""Interface graphique locale pour donner des ordres a l'IA locale (Claude Code sur Qwen3.8 via Ollama).

  python gui-ia-locale.py            -> ouvre http://127.0.0.1:8790 dans le navigateur

Chaque ordre lance `claude -p` dans D:\\Ia Local Osatopia\\poste (CLAUDE.md compact, permissions restreintes,
MCP du projet), en mode diagnostic (lecture seule) ou correctif (edition + build locaux), et affiche en
direct ce que fait le modele : texte, outils appeles, resultats. La conversation continue d'un ordre a
l'autre (`--resume`), jusqu'a « Nouvelle conversation ». Bibliotheque standard uniquement.
"""
import json, os, sys, time, threading, subprocess, shutil, webbrowser, pathlib, queue
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ICI = pathlib.Path(__file__).parent
POSTE = ICI.parent / "poste"
MCP = POSTE / "mcp.json"                # lecture : ia-osatopia + discord-search
MCP_ECRITURE = POSTE / "mcp-ecriture.json"  # + discord-admin quand les envois sont autorises
PORT = int(os.environ.get("IA_LOCALE_PORT", "8790"))
MODELE = os.environ.get("IA_LOCALE_MODELE", "osatopia-coder")
CLAUDE = shutil.which("claude") or r"C:\Users\Nykaro\.local\bin\claude.exe"
ETAT_FICHIER = ICI / "gui-etat.json"

OUTILS_ECRITURE_DISCORD = ["mcp__discord-admin__send_message", "mcp__discord-admin__forum_post", "mcp__discord-admin__forum_tags",
                           "mcp__perso-deploy__add_comment", "mcp__perso-deploy__update_card", "mcp__perso-deploy__add_card"]
OUTILS_CORRECTIF = ["Edit", "Write", "Bash(docker compose build auth:*)", "Bash(./scripts/retest.sh:*)", "Bash(bash scripts/retest.sh:*)",
                    "Bash(docker exec giny-mysql:*)", "Bash(python:*)", "Bash(rg:*)"]

etat = {"session_id": None, "en_cours": False, "mode": "diagnostic", "debut": None, "journal": []}
verrou = threading.Lock()
proc = {"p": None}
abonnes = []  # files d'evenements des clients SSE


def charger_etat():
    try:
        d = json.loads(ETAT_FICHIER.read_text(encoding="utf-8"))
        etat["session_id"] = d.get("session_id")
    except Exception:
        pass


def sauver_etat():
    try:
        ETAT_FICHIER.write_text(json.dumps({"session_id": etat["session_id"]}), encoding="utf-8")
    except Exception:
        pass


def diffuser(ev):
    ev["t"] = time.time()
    with verrou:
        etat["journal"].append(ev)
        etat["journal"] = etat["journal"][-400:]
        for q in list(abonnes):
            q.put(ev)


def court(x, n=600):
    s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + " […]"


def texte_de_contenu(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return ""


def lancer(texte, mode, discord, nouvelle):
    if nouvelle:
        etat["session_id"] = None
    env = dict(os.environ)
    env.update({"ANTHROPIC_BASE_URL": "http://localhost:11434", "ANTHROPIC_AUTH_TOKEN": "ollama", "ANTHROPIC_API_KEY": "",
                "CLAUDE_CODE_ATTRIBUTION_HEADER": "0", "CLAUDE_CODE_MAX_CONTEXT_TOKENS": "65536",
                "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "8192", "PYTHONIOENCODING": "utf-8"})
    args = [CLAUDE, "-p", texte, "--output-format", "stream-json", "--verbose", "--include-partial-messages",
            "--model", MODELE, "--mcp-config", str(MCP_ECRITURE if discord else MCP), "--strict-mcp-config",
            "--permission-mode", "plan" if mode == "diagnostic" else "acceptEdits"]
    autorises = []
    if mode == "correctif":
        autorises += OUTILS_CORRECTIF
    if discord:
        autorises += OUTILS_ECRITURE_DISCORD
    if autorises:
        args += ["--allowedTools"] + autorises
    if etat["session_id"]:
        args += ["--resume", etat["session_id"]]
    etat.update({"en_cours": True, "mode": mode, "debut": time.time()})
    diffuser({"type": "depart", "mode": mode, "discord": discord, "texte": texte})
    try:
        p = subprocess.Popen(args, cwd=str(POSTE), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception as e:
        etat["en_cours"] = False
        diffuser({"type": "erreur", "texte": f"Impossible de lancer claude : {e}"})
        return
    proc["p"] = p
    threading.Thread(target=lire_sortie, args=(p,), daemon=True).start()


def lire_sortie(p):
    tampon = ""
    for brut in iter(p.stdout.readline, b""):
        ligne = brut.decode("utf-8", errors="replace").strip()
        if not ligne:
            continue
        try:
            d = json.loads(ligne)
        except Exception:
            diffuser({"type": "brut", "texte": court(ligne, 300)})
            continue
        t = d.get("type")
        if t == "system" and d.get("subtype") == "init":
            etat["session_id"] = d.get("session_id") or etat["session_id"]
            sauver_etat()
            diffuser({"type": "init", "session_id": etat["session_id"], "outils": len(d.get("tools", []) or []), "mcp": [s.get("name") for s in d.get("mcp_servers", []) or []]})
        elif t == "stream_event":
            ev = d.get("event", {})
            if ev.get("type") == "content_block_delta" and ev.get("delta", {}).get("type") == "text_delta":
                tampon += ev["delta"].get("text", "")
                diffuser({"type": "delta", "texte": ev["delta"].get("text", "")})
            elif ev.get("type") == "content_block_start" and ev.get("content_block", {}).get("type") == "tool_use":
                pass
        elif t == "assistant":
            for b in d.get("message", {}).get("content", []) or []:
                if b.get("type") == "text" and b.get("text"):
                    diffuser({"type": "texte", "texte": b["text"]})
                    tampon = ""
                elif b.get("type") == "tool_use":
                    diffuser({"type": "outil", "nom": b.get("name"), "entree": court(b.get("input", {}), 500)})
        elif t == "user":
            for b in d.get("message", {}).get("content", []) or []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    diffuser({"type": "retour", "texte": court(texte_de_contenu(b.get("content", "")), 700), "erreur": bool(b.get("is_error"))})
        elif t == "result":
            etat["session_id"] = d.get("session_id") or etat["session_id"]
            sauver_etat()
            diffuser({"type": "fin", "sous_type": d.get("subtype"), "texte": d.get("result", "") if d.get("subtype") != "success" else "",
                      "duree_s": round((d.get("duration_ms") or 0) / 1000), "tours": d.get("num_turns"), "session_id": etat["session_id"]})
    err = p.stderr.read().decode("utf-8", errors="replace").strip()
    code = p.wait()
    etat["en_cours"] = False
    if err:
        diffuser({"type": "stderr", "texte": court(err, 1200)})
    diffuser({"type": "termine", "code": code, "duree_s": round(time.time() - (etat["debut"] or time.time()))})


def arreter():
    p = proc.get("p")
    if p and p.poll() is None:
        try:
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        except Exception:
            p.kill()
        diffuser({"type": "erreur", "texte": "Arrêté par Nykaro."})


PAGE = r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>IA locale Altérya</title>
<style>
:root{--ink:#1f2328;--muted:#59636e;--line:#d0d7de;--soft:#f6f8fa;--info:#0969da;--infobg:#ddf4ff;--ok:#1a7f37;--okbg:#dafbe1;--warn:#9a6700;--warnbg:#fff8c5;--bad:#cf222e;--badbg:#ffebe9}
body{margin:0;background:#fff;color:var(--ink);font:15px/1.5 -apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;display:flex;flex-direction:column;height:100vh}
header{display:flex;gap:10px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);background:var(--soft);flex-wrap:wrap}
header h1{font-size:17px;margin:0 12px 0 0}
select,button,input[type=text]{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:#fff}
button.p{background:var(--info);color:#fff;border-color:var(--info)}button.s{background:var(--badbg);color:var(--bad)}
#etat{margin-left:auto;font-size:13px;color:var(--muted)}
#fil{flex:1;overflow:auto;padding:16px;display:flex;flex-direction:column;gap:10px}
.b{max-width:900px;border:1px solid var(--line);border-radius:10px;padding:10px 14px;white-space:pre-wrap;word-wrap:break-word}
.moi{align-self:flex-end;background:var(--infobg);border-color:#b6dcff}
.ia{align-self:flex-start;background:#fff}
.outil{align-self:flex-start;background:var(--soft);font-size:13px;color:var(--muted);padding:6px 12px;border-radius:8px;font-family:ui-monospace,Consolas,monospace}
.retour{align-self:flex-start;background:#fff;border-style:dashed;font-size:12.5px;color:var(--muted);max-height:180px;overflow:auto;font-family:ui-monospace,Consolas,monospace}
.fin{align-self:center;background:var(--okbg);color:var(--ok);font-size:13px;border-color:#a7f0ba}
.err{align-self:center;background:var(--badbg);color:var(--bad);font-size:13px}
.note{align-self:center;color:var(--muted);font-size:12.5px;border:none}
code{background:var(--soft);padding:1px 5px;border-radius:4px;font-family:ui-monospace,Consolas,monospace;font-size:13px}
footer{display:flex;gap:8px;padding:10px 16px;border-top:1px solid var(--line);background:var(--soft)}
textarea{flex:1;font:inherit;padding:10px;border:1px solid var(--line);border-radius:8px;resize:vertical;min-height:52px}
label{font-size:13px;color:var(--muted);display:flex;align-items:center;gap:4px}
.pulse{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--ok);margin-right:6px;animation:p 1s infinite}
@keyframes p{50%{opacity:.2}}
</style></head><body>
<header>
 <h1>🧠 IA locale Altérya</h1>
 <label>Mode <select id="mode"><option value="diagnostic">Diagnostic (lecture seule)</option><option value="correctif">Correctif (édition + build local)</option></select></label>
 <label><input type="checkbox" id="discord"> autoriser les envois Discord / kanban</label>
 <button id="nouvelle">Nouvelle conversation</button>
 <button class="s" id="stop">Stop</button>
 <span id="etat">prêt</span>
</header>
<div id="fil"><div class="b note">Qwen3.8-27B via Ollama · Claude Code en local · dossier <code>poste</code> · aucune action sur la VM. Écris l'ordre comme tu me l'écris à moi : « le sun de la map 74187778 m'envoie au mauvais endroit », « check le post 1545377133033951283 », « analyse les non-gérés depuis hier ».</div></div>
<footer>
 <textarea id="texte" placeholder="Ton ordre… (Entrée = envoyer, Maj+Entrée = retour à la ligne)"></textarea>
 <button class="p" id="envoyer">Envoyer</button>
</footer>
<script>
const fil=document.getElementById('fil'),etat=document.getElementById('etat'),texte=document.getElementById('texte');
let enCours=false,live=null,t0=null,chrono=null;
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
function md(s){s=esc(s);s=s.replace(/```([\s\S]*?)```/g,(m,c)=>'<pre>'+c.trim()+'</pre>');s=s.replace(/`([^`\n]+)`/g,'<code>$1</code>');s=s.replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>');return s}
function bulle(cls,html){const d=document.createElement('div');d.className='b '+cls;d.innerHTML=html;fil.appendChild(d);fil.scrollTop=fil.scrollHeight;return d}
function tic(){if(!t0)return;const s=Math.round((Date.now()-t0)/1000);etat.innerHTML='<span class="pulse"></span>en cours · '+s+' s'}
function setEnCours(v){enCours=v;document.getElementById('envoyer').disabled=v;if(v){t0=Date.now();chrono=setInterval(tic,1000);tic()}else{clearInterval(chrono);t0=null}}
function envoyer(){const t=texte.value.trim();if(!t||enCours)return;bulle('moi',esc(t));texte.value='';setEnCours(true);
 fetch('/ordre',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texte:t,mode:document.getElementById('mode').value,discord:document.getElementById('discord').checked,nouvelle:false})}).then(r=>r.json()).then(j=>{if(j.erreur){bulle('err',esc(j.erreur));setEnCours(false)}})}
document.getElementById('envoyer').onclick=envoyer;
texte.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();envoyer()}});
document.getElementById('stop').onclick=()=>fetch('/stop',{method:'POST'});
document.getElementById('nouvelle').onclick=()=>{if(enCours)return;fetch('/nouvelle',{method:'POST'}).then(()=>{bulle('note','Nouvelle conversation : le modèle repart de zéro (instructions et base de connaissances toujours là).');})};
const src=new EventSource('/flux');
src.onmessage=e=>{const ev=JSON.parse(e.data);
 if(ev.type==='depart'){setEnCours(true);live=null}
 else if(ev.type==='init'){bulle('note','session '+(ev.session_id||'?').slice(0,8)+' · '+ev.outils+' outils · MCP : '+(ev.mcp||[]).join(', '))}
 else if(ev.type==='delta'){if(!live){live=bulle('ia','');live.dataset.brut=''}live.dataset.brut+=ev.texte;live.innerHTML=md(live.dataset.brut);fil.scrollTop=fil.scrollHeight}
 else if(ev.type==='texte'){if(live){live.innerHTML=md(ev.texte);live=null}else bulle('ia',md(ev.texte))}
 else if(ev.type==='outil'){live=null;bulle('outil','🔧 '+esc(ev.nom)+' '+esc(ev.entree))}
 else if(ev.type==='retour'){bulle('retour',(ev.erreur?'⛔ ':'↩ ')+esc(ev.texte))}
 else if(ev.type==='fin'){live=null;if(ev.texte)bulle('ia',md(ev.texte));bulle('fin','terminé en '+ev.duree_s+' s · '+(ev.tours||'?')+' tours · session '+(ev.session_id||'?').slice(0,8))}
 else if(ev.type==='termine'){setEnCours(false);etat.textContent='prêt · dernier ordre : '+ev.duree_s+' s'}
 else if(ev.type==='erreur'){bulle('err',esc(ev.texte));setEnCours(false);etat.textContent='prêt'}
 else if(ev.type==='stderr'){bulle('note','stderr : '+esc(ev.texte))}
 else if(ev.type==='brut'){bulle('note',esc(ev.texte))}
};
fetch('/etat').then(r=>r.json()).then(j=>{if(j.session_id)bulle('note','conversation reprise : session '+j.session_id.slice(0,8)+' (clique « Nouvelle conversation » pour repartir de zéro)');if(j.en_cours)setEnCours(true)});
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path == "/":
            b = PAGE.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        elif self.path == "/etat":
            self._json(200, {"session_id": etat["session_id"], "en_cours": etat["en_cours"], "mode": etat["mode"]})
        elif self.path == "/flux":
            self.send_response(200); self.send_header("Content-Type", "text/event-stream; charset=utf-8"); self.send_header("Cache-Control", "no-cache"); self.end_headers()
            q = queue.Queue()
            with verrou:
                abonnes.append(q)
                for ev in etat["journal"][-60:]:
                    q.put(ev)
            try:
                while True:
                    try:
                        ev = q.get(timeout=15)
                        self.wfile.write(("data: " + json.dumps(ev, ensure_ascii=False) + "\n\n").encode("utf-8")); self.wfile.flush()
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n"); self.wfile.flush()
            except Exception:
                pass
            finally:
                with verrou:
                    if q in abonnes:
                        abonnes.remove(q)
        else:
            self._json(404, {"erreur": "inconnu"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        corps = json.loads(self.rfile.read(n).decode("utf-8", errors="replace") or "{}") if n else {}
        if self.path == "/ordre":
            if etat["en_cours"]:
                return self._json(409, {"erreur": "Un ordre est déjà en cours. Attends la fin ou clique Stop."})
            texte = (corps.get("texte") or "").strip()
            if not texte:
                return self._json(400, {"erreur": "ordre vide"})
            lancer(texte, corps.get("mode") or "diagnostic", bool(corps.get("discord")), bool(corps.get("nouvelle")))
            self._json(200, {"ok": True})
        elif self.path == "/stop":
            arreter(); self._json(200, {"ok": True})
        elif self.path == "/nouvelle":
            etat["session_id"] = None; sauver_etat(); self._json(200, {"ok": True})
        else:
            self._json(404, {"erreur": "inconnu"})


def main():
    charger_etat()
    if not pathlib.Path(CLAUDE).exists() and not shutil.which("claude"):
        print("claude introuvable dans le PATH"); sys.exit(1)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    url = f"http://127.0.0.1:{PORT}"
    print(f"IA locale Alterya : {url}  (Ctrl+C pour arreter)", flush=True)
    if "--sans-navigateur" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        arreter()


if __name__ == "__main__":
    main()
