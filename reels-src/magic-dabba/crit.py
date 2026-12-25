import sys,base64;from asr import ask
v=base64.b64encode(open(sys.argv[1],'rb').read()).decode()
P='''You are a strict film critic and also a cold viewer who has never seen this format. This is a 14 s vertical reel for an Indian food page. Watch and listen.
1) In one line, what is it saying? Is anything confusing?
2) Transcribe every spoken line with timecode (Devanagari).
3) Score 0-100 each: direction, picture, edit, music, voice, sound effects, text, hook. Give the reason for any score below 85.
4) List every fault with its timecode: anything fake looking, unreadable text, text not matching speech, voice buried by music, awkward cuts, frozen feel.
5) Overall score 0-100.'''
print(ask([{'text':P},{'inline_data':{'mime_type':'video/mp4','data':v}}],('gemini-flash-latest','gemini-3.5-flash','gemini-flash-lite-latest')))
