"""Interactive 3D viewer: ONE self-contained HTML file (no internet, no libraries). Drag = rotate, pinch/wheel = zoom,
buttons for chart type / theme / dataset / height. Works on a phone browser.
usage: python studio3d_main.py viewer [FILE ...] [--out viewer.html]"""
import json
import numpy as np
import studio3d_themes as themes; import studio3d_charts as charts

TEMPLATE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>GPRPy Interactive 3D</title><style>
:root{--bg:#0b0f19;--fg:#e6edf7;--card:#141b2b;--ac:#35d0ff}
body{margin:0;background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;overflow:hidden;touch-action:none}
#c{position:fixed;inset:0;width:100%;height:100%}
#ui{position:fixed;left:0;right:0;bottom:0;padding:8px 10px calc(8px + env(safe-area-inset-bottom));display:flex;flex-wrap:wrap;gap:6px;background:#0008;backdrop-filter:blur(6px)}
#t{position:fixed;top:calc(8px + env(safe-area-inset-top));left:12px;font-weight:700;letter-spacing:.06em;text-shadow:0 1px 6px #000}
select,button,input{background:var(--card);color:var(--fg);border:1px solid #8886;border-radius:10px;padding:6px 9px;font-size:.8rem}
button.on{background:var(--ac);color:#000}label{font-size:.75rem;display:flex;align-items:center;gap:5px}
</style></head><body><canvas id="c"></canvas><div id="t"></div>
<div id="ui"><select id="ds"></select><select id="ty"><option value="surface">Surface</option><option value="wire">Wireframe</option><option value="bars">Bars</option><option value="points">Points</option></select>
<select id="th"></select><button id="rot" class="on">Rotate</button><label>Height <input id="h" type="range" min="2" max="40" value="14"></label></div>
<script>
const DATA=__DATA__,THEMES=__THEMES__;
const cv=document.getElementById('c'),g=cv.getContext('2d'),$=i=>document.getElementById(i);
let az=-0.9,el=0.75,zoom=1,auto=true,ds=0,th=0,ty='surface',hs=14;
DATA.forEach((d,i)=>$('ds').add(new Option(d.name,i)));THEMES.forEach((t,i)=>$('th').add(new Option(t.title,i)));
function size(){const r=devicePixelRatio||1;cv.width=innerWidth*r;cv.height=innerHeight*r;g.setTransform(r,0,0,r,0,0)}addEventListener('resize',size);size();
function col(t,v){const l=THEMES[t].lut;return l[Math.max(0,Math.min(255,v*255|0))]}
function draw(){
  const T=THEMES[th],d=DATA[ds],Z=d.z,ny=d.ny,nx=d.nx,W=innerWidth,H=innerHeight;
  const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,T.bg2);gr.addColorStop(1,T.bg);g.fillStyle=gr;g.fillRect(0,0,W,H);
  $('t').textContent=(d.name+' / '+T.title).toUpperCase();$('t').style.color=T.fg;
  const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el),S=Math.min(W,H*1.1)/Math.hypot(nx,ny)*.82*zoom;
  function P(x,y,z){x-=nx/2;y-=ny/2;z=(z-.3)*hs;const x1=x*ca-y*sa,y1=x*sa+y*ca;const y2=y1*ce-z*se,z2=y1*se+z*ce;return[W/2+x1*S,H*.46+y2*S,z2]}
  const q=[];
  if(ty==='points'){for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const v=Z[j*nx+i];if(v<.18)continue;const p=P(i,j,v);q.push([p[2],p[0],p[1],v])}
    q.sort((a,b)=>a[0]-b[0]);for(const[,x,y,v]of q){g.fillStyle=col(th,v);g.globalAlpha=.85;g.beginPath();g.arc(x,y,1+v*3.2,0,6.3);g.fill()}g.globalAlpha=1;return}
  if(ty==='bars'){const sx=2,sy=2;for(let j=0;j<ny-1;j+=sy)for(let i=0;i<nx-1;i+=sx){const v=Z[j*nx+i];
    const a=[P(i,j,0),P(i+1.6,j,0),P(i+1.6,j+1.6,0),P(i,j+1.6,0)],b=[P(i,j,v),P(i+1.6,j,v),P(i+1.6,j+1.6,v),P(i,j+1.6,v)];
    q.push([(b[0][2]+b[2][2])/2,b,v,1]);for(let k=0;k<4;k++){const k2=(k+1)%4;q.push([(a[k][2]+b[k2][2])/2-.01,[a[k],a[k2],b[k2],b[k]],v,.55])}}}
  else for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const v=(Z[j*nx+i]+Z[j*nx+i+1]+Z[(j+1)*nx+i]+Z[(j+1)*nx+i+1])/4;
    const p=[P(i,j,Z[j*nx+i]),P(i+1,j,Z[j*nx+i+1]),P(i+1,j+1,Z[(j+1)*nx+i+1]),P(i,j+1,Z[(j+1)*nx+i])];q.push([(p[0][2]+p[2][2])/2,p,v,1])}
  q.sort((a,b)=>a[0]-b[0]);
  for(const[,p,v,sh]of q){g.beginPath();g.moveTo(p[0][0],p[0][1]);for(let k=1;k<4;k++)g.lineTo(p[k][0],p[k][1]);g.closePath();
    if(ty==='wire'){g.strokeStyle=col(th,v);g.lineWidth=.7;g.stroke()}
    else{g.fillStyle=col(th,v);if(sh<1){g.globalAlpha=.9;g.fill();g.globalAlpha=.35;g.fillStyle='#000';g.fill();g.globalAlpha=1}else g.fill();g.strokeStyle=col(th,v);g.lineWidth=.4;g.stroke()}}
}
function loop(){if(auto)az+=.006;draw();requestAnimationFrame(loop)}loop();
let pt={},last=0;
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);pt[e.pointerId]=[e.clientX,e.clientY]});
cv.addEventListener('pointerup',e=>delete pt[e.pointerId]);cv.addEventListener('pointercancel',e=>delete pt[e.pointerId]);
cv.addEventListener('pointermove',e=>{const p=pt[e.pointerId];if(!p)return;const ids=Object.keys(pt);
  if(ids.length===2){const o=pt[ids.find(k=>k!=e.pointerId)],d0=Math.hypot(p[0]-o[0],p[1]-o[1]),d1=Math.hypot(e.clientX-o[0],e.clientY-o[1]);zoom=Math.max(.3,Math.min(5,zoom*d1/d0))}
  else{az+=(e.clientX-p[0])*.01;el=Math.max(.05,Math.min(1.5,el+(e.clientY-p[1])*.008))}pt[e.pointerId]=[e.clientX,e.clientY]});
cv.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.3,Math.min(5,zoom*(e.deltaY<0?1.1:.9)))},{passive:false});
$('ds').onchange=e=>ds=+e.target.value;$('ty').onchange=e=>ty=e.target.value;$('th').onchange=e=>th=+e.target.value;
$('rot').onclick=()=>{auto=!auto;$('rot').classList.toggle('on',auto)};$('h').oninput=e=>hs=+e.target.value;
</script></body></html>"""


def build_viewer(path, datasets, theme_names=None):
    """datasets: list of (name, 2D array 0..1). Writes the self-contained HTML viewer."""
    theme_names = theme_names or themes.ORDER
    D = [dict(name=n, ny=int(a.shape[0]), nx=int(a.shape[1]), z=[round(float(v), 3) for v in a.ravel()]) for n, a in datasets]
    T = []
    for k in theme_names:
        t = themes.THEMES[k]; lut = ['#%02x%02x%02x' % tuple(int(255 * c) for c in t['cmap'](i / 255)[:3]) for i in range(256)]
        T.append(dict(title=t['title'], bg=t['bg'], bg2=t['bg2'], fg=t['fg'], lut=lut))
    html = TEMPLATE.replace('__DATA__', json.dumps(D, separators=(',', ':'))).replace('__THEMES__', json.dumps(T, separators=(',', ':')))
    open(path, 'w', encoding='utf-8').write(html)
    return path


def from_data(D, path):
    return build_viewer(path, [('Surface profile', D['S']), ('Common-offset', D['C']), ('WARR', D['W'])])
