python3 build.py sheet & 
python3 build.py full; wait
read T0 D < <(python3 -c "import json;d=json.load(open('t.json'));print(max(0,d['T0']-.02),d['dur'])")
ffmpeg -v error -y -ss $T0 -t $D -i P07.mp3 -af "afade=t=in:d=0.02,afade=t=out:st=$(python3 -c "print($D-0.35)"):d=0.35,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" mix.wav </dev/null
ffmpeg -v error -y -i vid.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart collage.mp4 </dev/null
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of csv collage.mp4
ffmpeg -v error -i collage.mp4 -vf "select='lt(scene,0.00005)',metadata=print:file=-" -an -f null - </dev/null | grep -c pts_time
ffmpeg -hide_banner -i collage.mp4 -af ebur128 -f null - </dev/null 2>&1 | grep -E " I:|Peak" | tail -2
