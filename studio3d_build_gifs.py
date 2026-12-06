import importlib.util as u, json, os, numpy as np, matplotlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))  # project root (flat)
OUT='gif_'
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
import io
def load(p,n):
    s=u.spec_from_file_location(n,p); m=u.module_from_spec(s); s.loader.exec_module(m); return m
R=''
dz=load('gprIO_DZT.py','dz'); t1=load('gprIO_DT1.py','dt')
def prep(a,ns,nt,gain=True):
    a=np.asarray(a,float)
    if gain: a=a-a.mean(0); a=a*np.linspace(1,6,a.shape[0])[:,None]   # simple fallback gain
    a=np.abs(a); a=a/np.percentile(a,99); a=np.clip(a,0,1)
    si=np.linspace(0,a.shape[0]-1,ns).astype(int); ti=np.linspace(0,a.shape[1]-1,nt).astype(int)
    return a[np.ix_(si,ti)]
dzt,_=dz.readdzt('FILE____032.DZT'); com=t1.readdt1('comoffs_XLINE00.DT1'); war=t1.readdt1('warr_XLINE00.DT1')
import sys; sys.path.insert(0,os.getcwd())
try:   # real GPRPy chain: dewow -> remove mean trace -> t^1 gain (+ f-k migration if installMigration.py was run)
    import studio3d_pipeline as pipeline
    dzt=pipeline.process('FILE____032.DZT',migrate=True); com=pipeline.process('comoffs_XLINE00.DT1'); war=pipeline.process('warr_XLINE00.DT1')
    G_=False; print('using real GPRPy processing')
except Exception as e:
    G_=True; print('fallback simple gain (GPRPy deps missing):',e)
S=prep(dzt,60,120,G_); C=prep(com,70,100,G_); W=prep(war,60,80,G_)
gps=np.loadtxt('comoffs_GPS.xyz',delimiter=','); pk=np.loadtxt('testpick_3D.txt')
gps=gps-gps.min(0); pkk=pk-np.array([pk[:,0].min(),pk[:,1].min(),pk[:,2].min()])
# 3D bars: energy per depth-bin x distance-bin
def bins(a,nd,nx):
    h=a.shape[0]//nd*nd; w=a.shape[1]//nx*nx
    return a[:h,:w].reshape(nd,h//nd,nx,w//nx).mean((1,3))
B=bins(prep(dzt,64,128,G_),8,16)
# point cloud of strong reflectors
yy,xx=np.where(C>0.55); cv=C[yy,xx]
# charts: name, cmap, draw fn
def fig3(cm):
    plt.style.use('dark_background'); f=plt.figure(figsize=(5,4.2),dpi=90,facecolor='#0b0f19'); ax=f.add_subplot(111,projection='3d')
    ax.set_facecolor('#0b0f19'); ax.xaxis.pane.set_facecolor('#0b0f19'); ax.yaxis.pane.set_facecolor('#0b0f19'); ax.zaxis.pane.set_facecolor('#0b0f19')
    for a_ in (ax.xaxis,ax.yaxis,ax.zaxis): a_._axinfo['grid']['color']=(1,1,1,.08)
    ax.tick_params(labelsize=0); return f,ax
def surf(A,cm):
    def d(ax):
        X,Y=np.meshgrid(np.arange(A.shape[1]),np.arange(A.shape[0])); ax.plot_surface(X,Y,A,cmap=cm,linewidth=0,antialiased=True,rstride=1,cstride=1); ax.invert_yaxis(); ax.set_zlim(0,1.2)
    return d
def bars(ax,cm='magma'):
    x,y=np.meshgrid(np.arange(B.shape[1]),np.arange(B.shape[0])); x,y,v=x.ravel(),y.ravel(),B.ravel()
    ax.bar3d(x,y,0,.8,.8,v,color=plt.get_cmap(cm)(v/v.max()),shade=True)
def ribbons(ax,cm='plasma'):
    c=plt.get_cmap(cm)
    for k,j in enumerate(range(0,S.shape[1],4)): ax.plot(np.arange(S.shape[0]),np.full(S.shape[0],j),S[:,j]*3,color=c(j/S.shape[1]),lw=.9)
def track(ax,cm='viridis'):
    ax.scatter(gps[:,0],gps[:,1],gps[:,2]*1,c=gps[:,2],cmap=cm,s=14); ax.plot(gps[:,0],gps[:,1],gps[:,2],color='#ffffff',alpha=.25,lw=.6)
    ax.scatter(pkk[:,0],pkk[:,1],pkk[:,2],c='#ff4fa3',s=22,marker='^')
def cloud(ax,cm='cool'):
    ax.scatter(xx,yy,cv,c=cv,cmap=cm,s=6); ax.invert_yaxis()
CH=[('radar_surface','turbo',lambda ax,cm:surf(S,cm)(ax)),('energy_bars','magma',lambda ax,cm:bars(ax,cm)),
 ('trace_ribbons','plasma',lambda ax,cm:ribbons(ax,cm)),('gps_track','viridis',lambda ax,cm:track(ax,cm)),
 ('reflector_cloud','cool',lambda ax,cm:cloud(ax,cm)),('warr_surface','cividis',lambda ax,cm:surf(W,cm)(ax))]
def wire(ax,c):
    X,Y=np.meshgrid(np.arange(S.shape[1]),np.arange(S.shape[0])); ax.plot_wireframe(X[::2,::2],Y[::2,::2],S[::2,::2],color=plt.get_cmap(c)(.7),lw=.5); ax.invert_yaxis()
def tri(ax,c): ax.plot_trisurf(gps[:,0],gps[:,1],gps[:,2],cmap=c,linewidth=.1,alpha=.9)
def stem(ax,c):
    v=B.ravel(); x,y=np.meshgrid(np.arange(B.shape[1]),np.arange(B.shape[0])); x,y=x.ravel(),y.ravel(); col=plt.get_cmap(c)(v/v.max())
    for a,b_,h,k in zip(x,y,v,col): ax.plot([a,a],[b_,b_],[0,h],color=k,lw=1.2)
    ax.scatter(x,y,v,c=v,cmap=c,s=22)
def vox(ax,c):
    V=np.zeros((10,16,8),bool); h=(bins(prep(dzt,64,128,G_),10,16)*7).astype(int)
    for i in range(10):
        for j in range(16): V[i,j,:min(h[i,j],8)]=True
    ax.voxels(V,facecolors=plt.get_cmap(c)(np.indices(V.shape)[2]/8),edgecolor=(0,0,0,.3))
def slices(ax,c):
    X,Y=np.meshgrid(np.arange(C.shape[1]),np.arange(C.shape[0]))
    for z in (0,.5,1): ax.contourf(X,Y,C,zdir='z',offset=z,levels=12,cmap=c,alpha=.55)
    ax.set_zlim(0,1); ax.invert_yaxis()
def quiv(ax,c):
    g=S[::6,::10]; gy,gx=np.gradient(g); X,Y=np.meshgrid(np.arange(g.shape[1]),np.arange(g.shape[0]))
    m=np.hypot(gx,gy); ax.quiver(X,Y,g,gx,gy,np.ones_like(g)*.3,length=1.5,normalize=False,colors=plt.get_cmap(c)((m/m.max()).ravel()))
def donut(ax,c):
    e=B.mean(1); e=e/e.sum()*2*np.pi; th0=0; cm_=plt.get_cmap(c)
    for k,w in enumerate(e):
        t=np.linspace(th0,th0+w,30); T,Rr=np.meshgrid(t,np.array([2,3.5]))
        for zz in (0,1+B.mean(1)[k]*4): ax.plot_surface(Rr*np.cos(T),Rr*np.sin(T),np.full_like(T,zz),color=cm_(k/len(e)),linewidth=0)
        th0+=w
    ax.set_zlim(0,5)
def bubble(ax,c): ax.scatter(gps[:,0],gps[:,1],gps[:,2],s=(gps[:,2]-gps[:,2].min()+1)*3,c=np.arange(len(gps)),cmap=c,alpha=.7,edgecolors='none')
def helix(ax,c):
    m=S.mean(1); t=np.linspace(0,8*np.pi,len(m)*8); a=np.interp(np.linspace(0,len(m)-1,len(t)),np.arange(len(m)),m)
    ax.scatter((1+3*a)*np.cos(t),(1+3*a)*np.sin(t),t,c=t,cmap=c,s=8)
CH+=[('wireframe','winter',wire),('trisurf_gps','Spectral',tri),('stem_lollipop','spring',stem),('voxels','inferno',vox),('contour_slices','twilight',slices),
 ('quiver_gradient','cool',quiv),('donut_3d','rainbow',donut),('bubble_scatter','PuRd',bubble),('helix_profile','hsv',helix)]
for name,cm,fn in CH:
    fr=[]
    for az in range(0,360,10):
        f,ax=fig3(cm); fn(ax,cm); ax.view_init(28,az+30); b=io.BytesIO(); f.savefig(b,format='png',facecolor=f.get_facecolor()); plt.close(f)
        fr.append(Image.open(b).convert('RGB').quantize(128))
    fr[0].save(f'{OUT}{name}.gif',save_all=True,append_images=fr[1:],duration=70,loop=0,optimize=True)
r=lambda a:np.round(a,3).tolist()
json.dump(dict(S=r(S),C=r(C),W=r(W),B=r(B),gps=r(gps),pk=r(pkk),cl=dict(x=xx.tolist(),y=yy.tolist(),v=r(cv))),open('studio3d_data.json','w'),separators=(',',':'))
print('ok')
