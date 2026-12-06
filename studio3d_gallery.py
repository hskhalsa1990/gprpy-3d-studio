"""Generate the 3D chart gallery: every chart x every theme (JPG) + a rotating GIF per chart + gallery.html.
usage: python studio3d_main.py charts [FILE] [--out DIR] [--themes a,b] [--charts a,b] [--no-gif] [--frames 18]
Without FILE the bundled example data is used."""
import io, os, json
import numpy as np
import studio3d_charts as charts; import studio3d_themes as themes


def example_data(root):
    import studio3d_pipeline as pipeline
    R = root
    d1 = pipeline.process(os.path.join(R, 'FILE____032.DZT'))
    d2 = pipeline.process(os.path.join(R, 'comoffs_XLINE00.DT1'))
    d3 = pipeline.process(os.path.join(R, 'warr_XLINE00.DT1'))
    gps = np.loadtxt(os.path.join(R, 'comoffs_GPS.xyz'), delimiter=',')
    return charts.make_data(d1, d2, d3, gps)


def _jpg(fig, path, q=84):
    from PIL import Image
    b = io.BytesIO(); fig.savefig(b, format='png', facecolor=fig.get_facecolor()); b.seek(0)
    Image.open(b).convert('RGB').save(path, quality=q, optimize=True)


def build(D, out, theme_names=None, chart_names=None, gifs=True, frames=24):
    from PIL import Image
    theme_names = theme_names or themes.ORDER; chart_names = chart_names or list(charts.CHARTS)
    os.makedirs(out, exist_ok=True)
    for c in chart_names:
        for t in theme_names:
            _jpg(charts.render(c, D, themes.THEMES[t]), os.path.join(out, 'img_%s_%s.jpg' % (c, t)))
    if gifs:
        pass
        for i, c in enumerate(chart_names):
            tn = theme_names[i % len(theme_names)]; th = themes.THEMES[tn]; fr = []
            for k in range(frames):
                f = charts.render(c, D, th, size=(6.0, 5.25), dpi=100, azim=charts.CHARTS[c][3] + k * 360 / frames); b = io.BytesIO(); f.savefig(b, format='png', facecolor=f.get_facecolor())
                fr.append(Image.open(b).convert('RGB').quantize(96, dither=Image.Dither.NONE))
            fr[0].save(os.path.join(out, 'rotate360_%s_%s.gif' % (c, tn)), save_all=True, append_images=fr[1:], duration=80, loop=0, optimize=True)
            f = charts.render(c, D, th, size=(8, 7), dpi=200); _jpg(f, os.path.join(out, 'hd_%s_%s.jpg' % (c, tn)), 90)
    write_html(os.path.join(out, 'gallery.html'), chart_names, theme_names, gifs)
    return out


def write_html(path, chart_names, theme_names, gifs=True):
    root = os.path.dirname(path); R, H = {}, {}
    for c in chart_names:
        R[c] = [t for t in theme_names if os.path.exists(os.path.join(root, 'rotate360_%s_%s.gif' % (c, t)))]
        H[c] = [t for t in theme_names if os.path.exists(os.path.join(root, 'hd_%s_%s.jpg' % (c, t)))]
    meta = {'R': R, 'H': H, 'charts': [[c, charts.CHARTS[c][1]] for c in chart_names],
            'themes': [[t, themes.THEMES[t]['title'], themes.THEMES[t]['acc'][0], themes.THEMES[t]['bg']] for t in theme_names], 'gifs': gifs}
    html = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>GPRPy 3D Chart Gallery</title><style>
:root{--bg:#0b0f19;--fg:#e6edf7;--card:#141b2b;--ac:#35d0ff;box-sizing:border-box}
@media(prefers-color-scheme:light){:root{--bg:#f4f6fb;--fg:#12182a;--card:#fff;--ac:#0a6cff}}
body{margin:0;background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
h1{font-size:1.2rem;margin:12px 14px 2px}p{margin:2px 14px 8px;opacity:.7;font-size:.8rem}
#bar{display:flex;gap:6px;flex-wrap:wrap;padding:6px 14px;position:sticky;top:0;background:var(--bg);z-index:2}
button{background:var(--card);color:var(--fg);border:1px solid #8884;border-radius:18px;padding:6px 12px;font-size:.8rem}
button.on{background:var(--ac);color:#000;font-weight:600}
#g{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;padding:10px 14px}
.c{background:var(--card);border-radius:12px;overflow:hidden;cursor:pointer}.c img{width:100%;display:block}.c div{padding:6px 10px;font-size:.78rem;opacity:.85}
#lb{position:fixed;inset:0;background:#000d;display:none;align-items:center;justify-content:center;flex-direction:column;z-index:5;gap:8px}
#lb img{max-width:96vw;max-height:80vh;border-radius:12px}#lb.s{display:flex}
</style></head><body><h1>GPRPy 3D Chart Gallery</h1><p><a href="viewer.html" style="color:var(--ac)">Open the interactive 3D viewer (drag to rotate)</a></p><p id="n"></p><div id="bar"></div><div id="g"></div>
<div id="lb"><img id="li" alt=""><div id="lt"></div><div><button id="bs">Still</button> <button id="bh">HD</button> <button id="bg">360&deg; GIF</button> <button id="bx">Close</button></div></div>
<script>
const M=__META__;let T=M.themes[0][0],cur=null;const $=i=>document.getElementById(i);
function draw(){$('g').innerHTML='';M.charts.forEach(([c,n])=>{const d=document.createElement('div');d.className='c';d.innerHTML='<img loading="lazy" src="img_'+c+'_'+T+'.jpg" alt="'+n+'"><div>'+n+'</div>';d.onclick=()=>open_(c,n);$('g').appendChild(d)});
$('n').textContent=M.charts.length+' charts x '+M.themes.length+' themes - tap a chart: Still / HD / 360 GIF'}
function open_(c,n){cur=c;$('li').src='img_'+c+'_'+T+'.jpg';$('lt').textContent=n;$('bg').style.display=M.R[c].length?'':'none';$('bh').style.display=M.H[c].length?'':'none';$('lb').classList.add('s')}
$('bs').onclick=()=>$('li').src='img_'+cur+'_'+T+'.jpg';$('bg').onclick=()=>{const r=M.R[cur];$('li').src='rotate360_'+cur+'_'+(r.includes(T)?T:r[0])+'.gif'};$('bh').onclick=()=>{const r=M.H[cur];$('li').src='hd_'+cur+'_'+(r.includes(T)?T:r[0])+'.jpg'};$('bx').onclick=()=>$('lb').classList.remove('s');
M.themes.forEach(([k,t,a])=>{const b=document.createElement('button');b.textContent=t;b.style.borderColor=a;b.onclick=()=>{T=k;[...$('bar').children].forEach(x=>x.classList.remove('on'));b.classList.add('on');draw()};$('bar').appendChild(b)});
$('bar').children[0].classList.add('on');draw();
</script></body></html>""".replace("__META__", json.dumps(meta))
    open(path, 'w', encoding='utf-8').write(html)
