# python3 cut/tight.py file a1-b1 a2-b2 ... : removes the given time ranges (s) from a wav in place
import sys,subprocess
f=sys.argv[1]; cuts=[tuple(map(float,c.split('-'))) for c in sys.argv[2:]]
keep=[];p=0
for a,b in cuts: keep.append((p,a)); p=b
keep.append((p,None))
fc=';'.join(f"[0]atrim={a}"+(f":{b}" if b else '')+f",asetpts=PTS-STARTPTS[k{i}]" for i,(a,b) in enumerate(keep))
fc+=';'+''.join(f'[k{i}]' for i in range(len(keep)))+f'concat=n={len(keep)}:v=0:a=1'
subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-filter_complex',fc,f+'.t.wav'],check=True)
subprocess.run(['mv',f+'.t.wav',f]);print(f,subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode().strip())
