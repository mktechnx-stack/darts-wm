#!/usr/bin/env python3
"""Erzeugt turnier.json aus den Datenbank-Exporten (results + turniere) des Turnierboards.
Aufruf: python3 export.py RESULTS.txt TURNIERE.txt turnier.json
Beide Eingaben sind die Dateien von db_list (eine JSON-Zeile je Dokument)."""
import json, sys, time

def lines(path):
    out = {}
    for l in open(path, encoding='utf8'):
        l = l.strip()
        if not l:
            continue
        try:
            o = json.loads(l)
        except Exception:
            continue
        if isinstance(o, dict) and 'id' in o and isinstance(o.get('data'), dict):
            out[o['id']] = o['data']
    return out

res = lines(sys.argv[1]); tours = lines(sys.argv[2])
out = []
for tid, t in tours.items():
    e = {k: t.get(k) for k in ('name', 'date', 'time', 'addr', 'status', 'count', 'max', 'open')}
    e['id'] = tid
    r = res.get(tid)
    # Paarlisten und Ergebnisse nur, wenn das Turnier läuft oder beendet ist
    if r and t.get('status') in ('laeuft', 'beendet'):
        try:
            w = json.loads(r['json'])
            e['data'] = {k: w.get(k) for k in ('pairs', 'groups', 'res', 'r2res', 'r3res', 'r4res', 'r5res', 'r6res', 'mode', 'prizeTo')}
            e['data']['pairs'] = [{'uid': p['uid'], 'name': p['name']} for p in w.get('pairs', [])]
        except Exception:
            pass
    out.append(e)
out.sort(key=lambda x: (x.get('date') or '', x.get('time') or ''), reverse=True)
json.dump({'updated': int(time.time() * 1000), 'tours': out}, open(sys.argv[3], 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(out), 'Turniere')
