"""Mesure locale à la demande. Ne copie aucun contenu de conversation.
python audit-tokens.py --baseline / --report
"""
import argparse, json
from pathlib import Path
from datetime import datetime, timezone

THREAD = '01a07221-d939-7601-ab78-c0e212deb802'
DEFAULT = Path('C:/Users/<toi>/.codex/sessions/2026/09/05') / ('rollout-2026-09-05T17-13-36-' + THREAD + '.jsonl')
STATE = Path(__file__).with_name('audit-tokens-baseline.json')

def scan(path, after=0):
    last=None; outputs=[]; calls={}; events=0
    with path.open(encoding='utf-8') as f:
        for index,line in enumerate(f,1):
            try: d=json.loads(line)
            except (ValueError,TypeError): continue
            p=d.get('payload') or {}
            if d.get('type')=='event_msg' and p.get('type')=='token_count':
                info=p.get('info') or {}
                if info.get('total_token_usage'):
                    last={'line':index,'timestamp':d.get('timestamp'),'usage':info['total_token_usage']}
                    if index>after: events+=1
            if d.get('type')=='response_item':
                if p.get('type') in ('function_call','custom_tool_call'):
                    calls[p.get('call_id')]=p.get('name','inconnu')
                if index>after and p.get('type') in ('function_call_output','custom_tool_call_output'):
                    value=p.get('output','')
                    length=len(value) if isinstance(value,str) else len(json.dumps(value))
                    outputs.append({'tool':calls.get(p.get('call_id'),'inconnu'),'chars':length,'timestamp':d.get('timestamp')})
    return last,outputs,events

def report(base,last,outputs,events):
    delta={k:last['usage'].get(k,0)-v for k,v in base['usage'].items()}
    if any(v<0 for v in delta.values()): raise ValueError('Compteurs réinitialisés : comparaison refusée')
    return {'from':base['timestamp'],'to':last['timestamp'],'delta_tokens':delta,
            'input_non_cache':delta.get('input_tokens',0)-delta.get('cached_input_tokens',0),
            'events':events,'largest_tool_outputs_by_chars':sorted(outputs,key=lambda x:x['chars'],reverse=True)[:10],
            'limits':'Compteurs du journal de cette session uniquement. Cache inclus dans input ; raisonnement inclus dans output. Ne pas additionner ces sous-compteurs. Longueur des sorties = caractères, pas coût exact en tokens. Pas une facture ni une mesure des quotas.'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--baseline',action='store_true');ap.add_argument('--report',action='store_true');ap.add_argument('--session',type=Path,default=DEFAULT);a=ap.parse_args()
    if a.baseline:
        if STATE.exists(): raise SystemExit('Point initial déjà présent : conservé.')
        last,_,_=scan(a.session)
        if not last: raise SystemExit('Aucun compteur disponible.')
        STATE.write_text(json.dumps({'session':str(a.session),'created':datetime.now(timezone.utc).isoformat(),**last},indent=2),encoding='utf-8')
        print('Point initial enregistré :',last['timestamp'])
    elif a.report:
        base=json.loads(STATE.read_text());last,outputs,events=scan(Path(base['session']),base['line'])
        print(json.dumps(report(base,last,outputs,events),ensure_ascii=True,indent=2))
    else: ap.error('Choisir --baseline ou --report')
if __name__=='__main__': main()
