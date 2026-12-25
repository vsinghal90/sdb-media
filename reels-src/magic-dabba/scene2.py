# Magic dabba 3D scene (Blender/Cycles). Usage: python3 scene.py out_dir frames(e.g. 0-140 or 30,60) spp scale
import bpy,math,sys,random,numpy as np,os
from PIL import Image
from scipy import ndimage as nd
from mathutils import Vector
out,frs,spp,scl=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;R=random.Random(4);rng=np.random.default_rng(4)
def mat(name,col=(1,1,1),rough=.5,metal=0,img=None,alpha=False,bump=0,bscale=200,gamma=None,sat=1,val=1,sss=0,aniso=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if img:
        t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(img));h=n.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val
        g=n.new('ShaderNodeGamma');g.inputs[1].default_value=gamma or 1
        l.new(t.outputs[0],g.inputs[0]);l.new(g.outputs[0],h.inputs['Color']);l.new(h.outputs[0],p.inputs['Base Color'])
        if alpha:l.new(t.outputs[1],p.inputs['Alpha'])
    if bump:
        z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=bscale;z.inputs['Detail'].default_value=6;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.02
        c=n.new('ShaderNodeTexCoord');l.new(c.outputs['Object'],z.inputs['Vector']);l.new(z.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(.1,.07,.04);p.inputs['Subsurface Scale'].default_value=.3
    if aniso:
        p.inputs['Anisotropic'].default_value=aniso;t=n.new('ShaderNodeTangent');t.direction_type='RADIAL';t.axis='Z';l.new(t.outputs[0],p.inputs['Tangent'])
        # fine spun-steel rings: roughness and bump vary with radius only
        c=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');l.new(c.outputs['Object'],s.inputs[0]);v=n.new('ShaderNodeCombineXYZ');l.new(s.outputs[0],v.inputs[0]);l.new(s.outputs[1],v.inputs[1])
        ln=n.new('ShaderNodeVectorMath');ln.operation='LENGTH';l.new(v.outputs[0],ln.inputs[0]);w=n.new('ShaderNodeTexNoise');w.noise_dimensions='1D';w.inputs['Scale'].default_value=90;w.inputs['Detail'].default_value=5;l.new(ln.outputs['Value'],w.inputs['W'])
        mr=n.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=rough-.07;mr.inputs['To Max'].default_value=rough+.09;l.new(w.outputs[0],mr.inputs[0]);l.new(mr.outputs[0],p.inputs['Roughness'])
        b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.06;b.inputs['Distance'].default_value=.01;l.new(w.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    return m
def mesh(name,v,f,m,smooth=True,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(m)
    if uv is not None:
        u=me.uv_layers.new();idx=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',idx);u.data.foreach_set('uv',np.asarray(uv)[idx].ravel())
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
def lathe(name,prof,m,N=160):
    v=[];f=[];K=len(prof)
    for i in range(N):
        a=2*math.pi*i/N;v+=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof]
    for i in range(N):
        for k in range(K-1):
            a=i*K+k;b=((i+1)%N)*K+k;f.append((a,b,b+1,a+1))
    o=mesh(name,v,f,m);b=o.modifiers.new('s','SUBSURF');b.levels=b.render_levels=1;return o
def relief(name,png,width,height,m,n=130,power=.5,edge=None,uvs=1):
    im=Image.open(png);W,H=im.size;gw=n if W>=H else int(n*W/H);gh=int(gw*H/W)
    al=np.pad(np.array(im.getchannel('A').resize((gw,gh)))>90,1)[:, :];d=nd.distance_transform_edt(al)[1:-1,1:-1];al=al[1:-1,1:-1]
    dm=d.max() if edge is None else edge*gw;t=np.clip(d/dm,0,1);z=height*np.sqrt(1-(1-t)**2) if power==.5 else height*t**power
    s=width/gw;ys,xs=np.mgrid[0:gh,0:gw];v=np.stack([(xs-gw/2)*s,(gh/2-ys)*s,z],-1).reshape(-1,3);uv=(np.stack([(xs+.5)/gw,1-(ys+.5)/gh],-1).reshape(-1,2)-.5)*uvs+.5
    g=nd.binary_dilation(al,iterations=1);f=[(y*gw+x,(y+1)*gw+x,(y+1)*gw+x+1,y*gw+x+1) for y in range(gh-1) for x in range(gw-1) if g[y:y+2,x:x+2].any()]
    return mesh(name,v.tolist(),f,m,uv=uv)
def heap(name,rad,h,m,seed,n=110):
    q=np.random.default_rng(seed);N=nd.gaussian_filter(q.normal(size=(n,n)),5);N/=N.std();N2=nd.gaussian_filter(q.normal(size=(n,n)),1.3);N2/=N2.std()
    ys,xs=np.mgrid[0:n,0:n];x=(xs/(n-1)-.5)*2.6*rad;y=(ys/(n-1)-.5)*2.6*rad;r=np.hypot(x,y)/rad*(1+.09*N)
    r=np.hypot(x,y)/rad*(1+.05*N+.035*N2*np.clip(np.hypot(x,y)/rad-.5,0,1));q0=np.clip(1-r,0,1);z=h*(1-(1-q0)**1.6)*np.clip(q0/.35,0,1)**.55*(1+.07*N)+h*.03*N2*np.clip(q0/.2,0,1);z=np.maximum(z,0)-.012*(r>=1)
    f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1) if (r[j:j+2,i:i+2]<1.0).any()]
    return mesh(name,np.stack([x,y,z],-1).reshape(-1,3).tolist(),f,m)
FPS=30
def key(o,f,loc=None,rot=None,s=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
    if s is not None:o.scale=(s,s,s) if np.isscalar(s) else s;o.keyframe_insert('scale',frame=f)
def curves(o):
    a=o.animation_data.action
    try:return list(a.fcurves)
    except AttributeError:return [c for L in a.layers for st in L.strips for cb in st.channelbags for c in cb.fcurves]
def lin(o):
    for c in curves(o):
        for k in c.keyframe_points:k.interpolation='LINEAR'
def show(o,a,b):
    for f,h in ((0,a>0),(a,False),(b,True)):
        o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
steel=mat('steel',(.86,.86,.85),.24,1,aniso=.6)
wood=mat('wood',img='st/172294.jpg',rough=.55,gamma=1.7,sat=1.25,val=.72)
c=mesh('table',[(-4,-4,0),(4,-4,0),(4,4,0),(-4,4,0)],[(0,1,2,3)],wood,False,uv=[(0,0),(1,0),(1,1),(0,1)])
root=bpy.data.objects.new('dabba',None);sc.collection.objects.link(root)
H=.52
body=lathe('body',[(0,.03),(.6,.03),(.86,.03),(.925,.05),(.95,.10),(.955,.3),(.96,H-.03),(.975,H),(.995,H+.012),(1.012,H),(1.01,H-.025),(.99,H-.035),(.985,.3),(.98,.06),(.94,.0),(0,0)],steel)
body.parent=root
lid=lathe('lid',[(0,.085),(.28,.085),(.31,.078),(.34,.066),(.62,.066),(.66,.074),(.70,.090),(.93,.090),(.99,.082),(1.03,.055),(1.045,0),(1.05,-.10),(1.035,-.10),(1.03,0),(1.0,.03),(0,.03)],steel)
F=.032
# --- raw half
atta=heap('atta',.52,.24,mat('atta',(.90,.80,.63),.95,bump=.25,bscale=160),1,160);A=(-.31,.24,F)
atta.parent=root
key(atta,0,A,s=(.35,.35,.12));key(atta,5,A,s=(.45,.45,.2));key(atta,14,A,s=(.8,.8,.75));key(atta,24,A,s=1);lin(atta)
def grains(name,m,n,r0,f0,f1,dst,spread,top=4.6,size=.012,T=11,drift=.5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);b=bpy.context.object;b.data.materials.append(m);me=b.data
    b.hide_render=True;src=(dst[0]*.6,dst[1]+drift)
    for i in range(n):
        o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.scale=[size*R.uniform(.5,1.5)]*3
        t=f0+(f1-f0)*i/n;a=R.uniform(0,6.28);q=spread*math.sqrt(R.random());x,y=dst[0]+q*math.cos(a),dst[1]+q*math.sin(a);sx,sy=src[0]+.55*q*math.cos(a),src[1]+.55*q*math.sin(a)
        for k in range(5):
            u=k/4;o.location=(sx+(x-sx)*u,sy+(y-sy)*u,top+(.2-top)*(u*.35+u*u*.65));o.keyframe_insert('location',frame=t-T+T*u)
        lin(o);show(o,max(0,int(t-T)),int(t)+1) if t-T>0 else show(o,0,int(t)+1)
gm=mat('attag',(.90,.80,.63),.95)
grains('g',gm,1500,.1,1,22,(A[0],A[1],.2),.12,size=.0075)
grains('g2',gm,120,.1,1,22,(A[0],A[1],.2),.15,size=.013)
# scattered specks that stay
def specks(m,ctr,rad,n,f,size=.0055):
    vs=[];fs=[]
    for i in range(n):
        a=R.uniform(0,6.28);q=rad*(.95+abs(R.gauss(0,.22)));x,y=ctr[0]+q*math.cos(a),ctr[1]+q*math.sin(a)
        if math.hypot(x,y)>.88:continue
        s=size*R.uniform(.4,1.4);b=len(vs);vs+=[(x-s,y-s,F),(x+s,y-s,F),(x+s,y+s,F),(x-s,y+s,F),(x,y,F+s*1.4)];fs+=[(b,b+1,b+4),(b+1,b+2,b+4),(b+2,b+3,b+4),(b+3,b,b+4)]
    o=mesh('sp',vs,fs,m);o.parent=root;show(o,f,144);return o
specks(gm,A,.47,420,12)
def drop(o,land,dst,rot,start=(0,1.6),T=10,z0=4.4,bounce=.10,spin=1.4,rx=.5):
    o.parent=root
    for k in range(6):
        u=k/5;e=u*.35+u*u*.65;key(o,land-T+T*u,(dst[0]+start[0]*(1-u),dst[1]+start[1]*(1-u),z0+(dst[2]-z0)*e),(rx*(1-u),rx*.6*(1-u),rot+spin*(1-u)))
    if bounce:
        key(o,land+2,(dst[0]*1.01,dst[1]-.01,dst[2]+bounce),(0,0,rot-.05));key(o,land+4,(dst[0]*1.02,dst[1]-.015,dst[2]),(0,0,rot-.09));key(o,land+5,(dst[0]*1.02,dst[1]-.015,dst[2]+bounce*.25),(0,0,rot-.1));key(o,land+6,(dst[0]*1.02,dst[1]-.015,dst[2]),(0,0,rot-.1))
    lin(o);show(o,max(0,land-T),144)
al=mat('aloo',img='cut/aloo1.png',rough=.6,gamma=.8,sat=.95,val=1.25,alpha=False);al2=mat('aloo2',img='cut/aloo2.png',rough=.6,gamma=.8,sat=.95,val=1.25)
drop(relief('aloo1','cut/aloo1.png',.52,.30,al,90,uvs=.86),40,(.40,.40,F),.2,(1.2,1.2))
drop(relief('aloo2','cut/aloo2.png',.56,.29,al2,90,uvs=.86),46,(.50,-.12,F),.5,(1.5,-.3))
c1=mat('ch1',img='cut/chilli1.png',rough=.3,sat=.95,val=.85,alpha=True,gamma=1.1);c2=mat('ch2',img='cut/chilli2.png',rough=.3,sat=.95,val=.85,alpha=True,gamma=1.1)
drop(relief('ch1','cut/chilli1.png',.30,.055,c1,60),60,(-.48,-.30,F),.45,(-1.3,-.6),bounce=.06)
drop(relief('ch2','cut/chilli2.png',.075,.055,c2,130),64,(-.23,-.42,F),-.35,(-.6,-1.4),bounce=.06)
dh=mat('dh',img='cut/dhaniya.png',rough=.5,alpha=True,sat=1.05,val=1.2,sss=0)
o=relief('dh','cut/dhaniya.png',.58,.045,dh,130,power=1);drop(o,80,(.17,-.42,F+.05),-1.1,(.8,-1.6),T=13,bounce=0,spin=.9,rx=.8)
red=mat('red',(.50,.035,.012),.95,bump=.4,bscale=90);yel=mat('yel',(.80,.40,.02),.95,bump=.4,bscale=90)
ha=heap('mirch',.17,.09,red,5);ha.parent=root;P=(-.22,.20,F+.165);key(ha,96,P,s=.05);key(ha,100,P,s=.45);key(ha,108,P,s=1);lin(ha);show(ha,97,144)
hb=heap('haldi',.15,.08,yel,6);hb.parent=root;Q=(-.50,.36,F+.145);key(hb,100,Q,s=.05);key(hb,104,Q,s=.45);key(hb,111,Q,s=1);lin(hb);show(hb,101,144)
grains('gr',red,700,.1,96,107,(P[0],P[1],.3),.07,size=.0042,drift=.3);grains('gy',yel,700,.1,100,110,(Q[0],Q[1],.3),.06,size=.0042,drift=.3)
show(atta,0,144)
# --- cooked half
pa=mat('pa',img='cut/paratha.png',rough=.42,alpha=True,sat=1.05,val=1.12)
o=relief('paratha','cut/paratha.png',1.80,.07,pa,220,edge=.03);o.location=(0,-.0,F+.04);o.parent=root
for f,h in ((0,True),(143,True),(144,False)):o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
# --- lid: slides in, lands f120; shake 138-180; lifts from f262
LZ=H+.012
for f,l,r in ((106,(2.6,.9,2.6),.9),(113,(.75,.28,1.45),.35),(118,(.04,.01,LZ+.16),.03),(120,(0,0,LZ),0),(262,(0,0,LZ),0),(265,(0,.02,LZ+.12),-.02),(270,(-.55,.25,1.3),-.3),(276,(-1.7,.75,2.2),-.8),(281,(-3.6,1.5,3.2),-1.3)):key(lid,f,l,(0,0,r))
lid.parent=root;show(lid,106,281)
key(root,0,(0,0,0),(0,0,0));key(root,119,(0,0,0),(0,0,0));key(root,121,(0,0,-.0),(0,0,.012));key(root,124,(0,0,0),(0,0,0));key(root,138,(0,0,0),(0,0,0))
for i,f in enumerate(range(141,178,4)):
    s=1 if i%2 else -1;key(root,f,(s*.17,.03*(-1)**(i//2),.10+.05*(i%2)),(0,s*.05,s*.16))
key(root,180,(0,0,.02),(0,0,.03));key(root,182,(0,0,0),(0,0,0));key(root,240,(0,0,0),(0,0,0));key(root,248,(0,0,0),(0,0,0))
for f,x in ((250,.018),(252,-.018),(254,.014),(256,-.010),(258,0)):key(root,f,(x,0,0),(0,0,x))
key(root,262,(0,0,0),(0,0,0))
# --- light: big window left, small bounce right, warm room
def area(loc,size,power,col,look=(0,0,0),sy=None):
    d=bpy.data.lights.new('a','AREA');d.energy=power;d.size=size;d.color=col
    if sy:d.shape='RECTANGLE';d.size_y=sy
    o=bpy.data.objects.new('a',d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
area((-5.2,2.6,4.2),2.4,430,(1,.965,.90),sy=3.2);area((4.6,-2.5,5),2.0,60,(1,.86,.70));area((.5,5.5,6),1.4,70,(.93,.96,1))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.50,.43,.36,1);w.node_tree.nodes['Background'].inputs[1].default_value=.46
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;Z=7.2;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;VW=2.62
cam.lens=36*(Z-H)/VW;co.location=(0,.22,Z);sc.render.fps=FPS
r=sc.render;r.engine='CYCLES';r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=scl;r.use_motion_blur=True;r.motion_blur_shutter=.8
cy=sc.cycles;cy.samples=spp;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=4;cy.diffuse_bounces=2;cy.caustics_reflective=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;r.use_persistent_data=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.55
r.image_settings.file_format='JPEG';r.image_settings.quality=96
if '-' in frs:a,b=map(int,frs.split('-'));fl=range(a,b+1)
else:fl=[int(x) for x in frs.split(',')]
import time
if os.environ.get('V'):exec(os.environ['V'])
for f in fl:
    p=f'{out}/{f:04d}.jpg'
    if os.path.exists(p):continue
    t=time.time();sc.frame_set(f);r.use_border=(126<=f<=183 or 240<=f<=261);r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,.17,.76;r.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-t,1),flush=True)
