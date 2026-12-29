"""build.py : makes the film's page out of the finished one (served at /film/)."""
import os, re
S='/path/to/work/'; W=S+'work/'+os.environ.get('WEB','web9')+'/'; O=S+'work/film/page/'; os.makedirs(O,exist_ok=True); t=open(W+'room.js').read()
def R(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
R("low = q.clip && LOW[q.clip] || .55 }","low = q.clip && LOW[q.clip] || .55 } if (v.cx !== undefined) fx = v.cx;")
R("gl.uniform1f(u.grain, .047)","gl.uniform1f(u.grain, .016)")      # phones and WeChat squeeze a film hard, and grain is what they squeeze worst
R("antialias: false, powerPreference","antialias: false, preserveDrawingBuffer: true, powerPreference")
R("$('wait').classList.add('gone'); started = true; setPlay(!calm); requestAnimationFrame(frame);","started = true; filmSetup(); window.filmReady = true;")
i=t.index("if (gl) start()"); t=t[:i]+open(S+'work/film/'+os.environ.get('FILM','film_fwd.js')).read()+t[i:]
open(O+'room.js','w').write(t)
s=open(W+'sound.js').read(); a="  return {\n    toggle()"; assert s.count(a)==1; open(O+'sound.js','w').write(s.replace(a,"  return { puff, ping,\n    toggle()"))
open(O+'index.html','w').write(open(W+'index.html').read())
if not os.path.islink(O+'layers'): os.symlink(S+'pk6',O+'layers')
