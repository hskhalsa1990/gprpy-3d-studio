"""Epic colour themes for the 3D chart gallery. Each theme: background gradient, text/grid colours, colormap, accents."""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap as L


def _cm(name, cols):
    return L.from_list(name, cols, N=256)


THEMES = {
    'cyberpunk': dict(title='Cyberpunk Neon', bg='#0a0014', bg2='#2a0640', fg='#f4e9ff', grid='#ff2bd6',
                      cmap=_cm('cyberpunk', ['#07001a', '#3a0ca3', '#b5179e', '#f72585', '#4cc9f0', '#caf0f8']),
                      acc=['#ff2bd6', '#00f5ff', '#fcee0a']),
    'aurora': dict(title='Aurora Borealis', bg='#02101a', bg2='#0b3b3a', fg='#e8fff6', grid='#5dffb0',
                   cmap=_cm('aurora', ['#02101a', '#0b4f6c', '#1b9e77', '#7fffd4', '#b388ff', '#f3e8ff']),
                   acc=['#5dffb0', '#b388ff', '#7ad7ff']),
    'volcano': dict(title='Volcano Core', bg='#0d0302', bg2='#3a0a04', fg='#ffeede', grid='#ff6a2b',
                    cmap=_cm('volcano', ['#0d0302', '#5a0f06', '#c1272d', '#ff6a2b', '#ffc94d', '#fff6c8']),
                    acc=['#ff6a2b', '#ffc94d', '#ff2b2b']),
    'abyss': dict(title='Deep Ocean Abyss', bg='#00060f', bg2='#022a4a', fg='#dff6ff', grid='#2ea8ff',
                  cmap=_cm('abyss', ['#00060f', '#03396c', '#0077b6', '#00b4d8', '#90e0ef', '#f0fcff']),
                  acc=['#00b4d8', '#90e0ef', '#48cae4']),
    'matrix': dict(title='Matrix Code', bg='#000400', bg2='#02200a', fg='#d8ffd8', grid='#00ff41',
                   cmap=_cm('matrix', ['#000400', '#003b0f', '#008f11', '#00ff41', '#b6ffb0', '#f2fff0']),
                   acc=['#00ff41', '#b6ffb0', '#008f11']),
    'pharaoh': dict(title='Golden Pharaoh', bg='#0b0803', bg2='#33250a', fg='#fff3d0', grid='#e6b800',
                    cmap=_cm('pharaoh', ['#0b0803', '#4a3410', '#a8741a', '#e6b800', '#ffe27a', '#fffbe6']),
                    acc=['#e6b800', '#ffe27a', '#c07a00']),
    'arctic': dict(title='Arctic Ice', bg='#050b14', bg2='#17314f', fg='#eaf6ff', grid='#9fd8ff',
                   cmap=_cm('arctic', ['#050b14', '#1b3a63', '#3f7cac', '#95c8f0', '#d9f0ff', '#ffffff']),
                   acc=['#9fd8ff', '#ffffff', '#6cb4ee']),
    'solar': dict(title='Solar Flare Sunset', bg='#0e0414', bg2='#4a1235', fg='#fff0e6', grid='#ff9e3d',
                  cmap=_cm('solar', ['#0e0414', '#5b1a6e', '#c2255c', '#ff7a3d', '#ffd166', '#fffbe0']),
                  acc=['#ff9e3d', '#ff3d81', '#ffd166']),
}
ORDER = list(THEMES)
