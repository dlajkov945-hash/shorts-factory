"""Голос после оплаты ElevenLabs. Положить vo/n.mp3 s.mp3 d.mp3 m.mp3 и vo/words.json = {трек: media[].words} (text,start,end в секундах),
потом python3 voice.py [темп рассказчика, обычно 1.1]. Делает vo/cues.json: монтаж в film.py сам подстраивается. Реплики каждого трека идут в порядке LINES."""
import json, re, sys, os, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); src = open('film.py', encoding='utf8').read(); ns = {}; exec(src[src.index('LINES = ['):src.index('CU = ')], ns)
k = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; W = json.load(open('vo/words.json')); nz = lambda s: re.sub(r'[^а-я]', '', s.lower().replace('ё', 'е')); C = {}; pos = {}
for t in W: W[t] = [w for w in W[t] if nz(w['text']) and '[' not in w['text']]
if k != 1:
    if not os.path.exists('vo/n_raw.mp3'): shutil.copy('vo/n.mp3', 'vo/n_raw.mp3')
    subprocess.run(['ffmpeg','-y','-v','error','-i','vo/n_raw.mp3','-af',f'atempo={k}','-b:a','192k','vo/n.mp3'], check=True)
for id_, who, tx, _ in ns['LINES']:
    z = k if who == 'n' else 1.; ws = []; p = pos.get(who, 0)
    for w in tx.split():
        q = W[who][p]; assert nz(q['text']) == nz(w), f'{id_}: жду «{w}», в озвучке «{q["text"]}»'; ws.append([w, q['start']/z, q['end']/z]); p += 1
    pos[who] = p; C[id_] = {'in': max(0, ws[0][1]-.04), 'out': ws[-1][2]+.08, 'words': ws}
json.dump(C, open('vo/cues.json', 'w'), ensure_ascii=False, indent=0); print('ok', {i: round(c['out']-c['in'], 2) for i, c in C.items()})
