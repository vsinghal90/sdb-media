import json,urllib.request,subprocess,concurrent.futures as C,base64,sys
L={'hook2':'काश! आलू पराठा इतना आसान होता!','hook3':'काश आलू पराठा इतना आसान होता!','daalo2':'सब डालो!','lo':'लो जी! गरमा गरम आलू पराठा!','lo2':'लो जी, आलू पराठा तैयार!'}
def post(u,d):
    r=urllib.request.Request(u,json.dumps(d).encode(),{'content-type':'application/json','user-agent':'curl/8'});return json.load(urllib.request.urlopen(r,timeout=60))
def one(a):
    v,k=a;f=f'vo/{v}_{k}.wav'
    for t in range(3):
        try:
            u=post('https://node.curvet.in/api/v1/playground/audio',{'model':'gnani-timbre-3','prompt':L[k],'voice':v})['audioUrl'];break
        except Exception as e:er=e
    else:return f+' ERR '+str(er)
    subprocess.run(['curl','-s','-o',f+'.mp3',u]);subprocess.run(['ffmpeg','-v','error','-y','-i',f+'.mp3','-af','silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.08,areverse,loudnorm=I=-16:TP=-1.5','-ar','48000','-ac','1',f],stdin=subprocess.DEVNULL)
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip()
    t='?'
    for m in ('gemini-flash-lite-latest','gemini-3.5-flash-lite'):
        try:
            r=post(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent',{'contents':[{'parts':[{'text':'Transcribe exactly what is spoken, Hindi in Devanagari, English words in Latin. Then on a new line rate liveliness 1-10.'},{'inline_data':{'mime_type':'audio/wav','data':base64.b64encode(open(f,'rb').read()).decode()}}]}]});t=r['candidates'][0]['content']['parts'][0]['text'].replace('\n',' | ');break
        except Exception as e:t=str(e)[:60]
    return f'{f} {d} {t}'
with C.ThreadPoolExecutor(6) as p:
    for x in p.map(one,[(v,k) for v in ('Vasudha','Harshad') for k in L]):print(x,flush=True)
