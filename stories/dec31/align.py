import json,sys,subprocess,numpy as np
def L(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
out={}
for n in ['n1','n2','n3','n4','n5','n6','n7','n8','dad','al']:
    s,_=m.transcribe(L(f'vo/{n}.mp3'),language='ru',word_timestamps=True,beam_size=1)
    out[n]=[(w.word.strip(),round(w.start,2),round(w.end,2)) for g in s for w in g.words]
    print('\n##',n); line=''
    last=0
    for w,a,b in out[n]:
        if a-last>0.45: line+=f' <{a:.1f}>'
        line+=' '+w; last=b
    print(line)
json.dump(out,open('vo/wh.json','w'),ensure_ascii=False)
