"""Dark 3D viewer for processed GPRPy profiles: GUI window (tkinter) and headless GIF export."""
import io, numpy as np, matplotlib
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
CMAPS = ['turbo', 'magma', 'viridis', 'plasma', 'cividis', 'cool']
BG = '#0b0f19'

def surface_data(data, ns=80, nt=160):
    """Envelope-like amplitude (abs), normalised to 0..1 and down-sampled for fast 3D drawing."""
    a = np.abs(np.asarray(data, float)); a = np.clip(a / (np.percentile(a, 99) or 1.0), 0, 1)
    si = np.linspace(0, a.shape[0] - 1, min(ns, a.shape[0])).astype(int)
    ti = np.linspace(0, a.shape[1] - 1, min(nt, a.shape[1])).astype(int)
    return a[np.ix_(si, ti)]

def draw(ax, Z, cmap):
    ax.clear(); ax.set_facecolor(BG)
    for p in (ax.xaxis, ax.yaxis, ax.zaxis): p.pane.set_facecolor(BG); p.label.set_color('#9fb0c8')
    X, Y = np.meshgrid(np.arange(Z.shape[1]), np.arange(Z.shape[0]))
    ax.plot_surface(X, Y, Z, cmap=cmap, linewidth=0, antialiased=True)
    ax.invert_yaxis(); ax.set_zlim(0, 1.2); ax.tick_params(labelsize=0)
    ax.set_xlabel('distance'); ax.set_ylabel('time / depth'); ax.set_zlabel('amplitude')

def render_gif(data, path, cmap='turbo', frames=36, size=(5, 4.2), dpi=90):
    """Save a 360-degree rotating dark GIF of the given 2D data."""
    from PIL import Image
    Z = surface_data(data); fr = []
    for k in range(frames):
        f = Figure(figsize=size, dpi=dpi, facecolor=BG); ax = f.add_subplot(111, projection='3d')
        draw(ax, Z, cmap); ax.view_init(28, 30 + k * 360 / frames)
        b = io.BytesIO(); f.savefig(b, format='png', facecolor=BG); fr.append(Image.open(b).convert('RGB').quantize(128))
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=70, loop=0, optimize=True)
    return path

def open_viewer(proj):
    """Open the interactive 3D window for a gprpyProfile (called by the GUI's '3D view' button)."""
    import tkinter as tk
    from tkinter import filedialog as fd
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    Z = surface_data(proj.data)
    win = tk.Toplevel(); win.title('GPRPy 3D view'); win.configure(bg=BG)
    fig = Figure(figsize=(7, 5.5), dpi=100, facecolor=BG); ax = fig.add_subplot(111, projection='3d')
    canvas = FigureCanvasTkAgg(fig, master=win); canvas.get_tk_widget().pack(fill='both', expand=True)
    st = {'run': True, 'az': 30.0, 'cmap': tk.StringVar(value=CMAPS[0])}
    def redraw():
        draw(ax, Z, st['cmap'].get()); ax.view_init(28, st['az']); canvas.draw_idle()
    def step():
        if not win.winfo_exists(): return
        if st['run']:
            st['az'] = (st['az'] + 2) % 360; ax.view_init(28, st['az']); canvas.draw_idle()
        win.after(60, step)
    def toggle():
        st['run'] = not st['run']; tb.config(text='Rotate' if not st['run'] else 'Pause')
    def save():
        fn = fd.asksaveasfilename(defaultextension='.gif', filetypes=[('GIF', '*.gif')])
        if fn: render_gif(proj.data, fn, st['cmap'].get())
    bar = tk.Frame(win, bg=BG); bar.pack(fill='x')
    tb = tk.Button(bar, text='Pause', command=toggle); tb.pack(side='left', padx=4, pady=4)
    tk.OptionMenu(bar, st['cmap'], *CMAPS, command=lambda _v: redraw()).pack(side='left', padx=4)
    tk.Button(bar, text='Save 360 GIF', command=save).pack(side='left', padx=4)
    redraw(); step()
