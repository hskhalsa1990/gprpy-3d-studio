# GPRPy 3D Studio

**Ground Penetrating Radar processing + 3D visualization studio, in a fully flat project (no sub-folders).**

This is a flat-layout edition of [GPRPy](https://github.com/NSGeophysics/GPRPy) (open-source GPR processing by Alain Plattner, MIT license) extended with a **3D Studio**: 24 chart types x 8 themes, 49 rotating 360° GIFs, an interactive offline 3D viewer, HTML reports, reflector picking, velocity estimation and STL / OBJ / PLY export.

> Every file lives in the repository root. Module names carry a prefix instead of a folder: `studio3d_*.py` (3D Studio code), `gif_*` / `rotate360_*` / `hd_*` / `img_*` (gallery images), `splash_*` (GUI logos), `comoffs_*` / `warr_*` (example radar data).

![Profile GUI](profileGUI.png)

![CMP/WARR GUI](CWGUI.png)

## Table of contents
- [Features](#features) · [Quick start](#quick-start) · [File layout](#flat-file-layout)
- [3D Studio command line](#3d-studio-command-line)
- [All 3D diagrams (GIFs)](#all-3d-diagrams-gifs)
- [Credits and license](#credits-and-license)

## Features
- Original GPRPy: profile GUI and CMP / WARR GUI, dewow, gain, filtering, migration, picking, topography correction, export to VTK.
- 3D Studio: 24 chart types x 8 themes (Cyberpunk Neon, Aurora Borealis, Volcano Core, Deep Ocean Abyss, Matrix Code, Golden Pharaoh, Arctic Ice, Solar Flare Sunset).
- Real processing chain (dewow -> remove mean trace -> t^p gain -> optional f-k migration) shared by every 3D tool.
- Interactive viewer: `viewer.html` (drag to rotate, pinch / wheel to zoom, theme + chart switcher, works offline).
- Browser gallery: `gallery.html` (Still / HD / 360° GIF for every chart).
- Interactive Plotly studio page: `studio3d_gprpy_3d_studio.html` (13 tabs, drag-and-drop your own `.DZT` / `.DT1`).
- 3D printing and meshes: `studio3d_energy_bars.stl`, iso-surface `.obj`, picks `.ply`.
- Tests: `test_studio3d.py`.

## Quick start
```bash
pip install numpy scipy matplotlib Pillow tqdm pyevtk Pmw
python installMigration.py      # optional, downloads mig_fk.py for f-k migration (needs internet)

python gprpy_main.py p          # profile GUI   (use "c" for CMP / WARR)
```
Optional: `pip install .` installs the commands `gprpy` and `gprpy-3d`.

## 3D Studio command line
```bash
python studio3d_main.py report   FILE____032.DZT --out report.html
python studio3d_main.py picks    comoffs_XLINE00.DT1 --out picks.csv --ply picks.ply
python studio3d_main.py velocity FILE____032.DZT
python studio3d_main.py gif      FILE____032.DZT --cmap magma
python studio3d_main.py viewer   --out viewer.html
python studio3d_main.py charts   --out . --themes cyberpunk,matrix
python studio3d_volume.py A.DT1:A.xyz B.DT1 --out cube.npz --gif slices.gif
python studio3d_main.py obj      cube.npz --out cube.obj
python studio3d_view3d.py YOUR.DZT --cmap magma --out my.gif
python studio3d_export_stl.py
python studio3d_build_gifs.py   # rebuilds the gif_*.gif files
```
- `report`: one offline HTML file with radargram, envelope, auto-picked reflectors, signal-decay curve and quality numbers (SNR, dynamic range).
- `picks`: reflector table (distance, depth, amplitude) as CSV, optional `.ply` point cloud for MeshLab / CloudCompare.
- `velocity`: radar velocity (m/ns) from diffraction hyperbolas.
- `charts`: 24 charts x 8 themes (JPG) + rotating GIFs + `gallery.html`; options `--themes`, `--charts`, `--no-gif`, `--frames`.
- `obj`: iso-surface mesh for Blender / MeshLab (needs `scikit-image`).

Charts: surface, wireframe, 3D contours, surface + floor contours, triangulated surface, reflector bubbles, stems, energy bars, trace ribbons, voxels, gradient arrows, donut, helix, planet (sphere), core-sample cylinder, lit terrain, depth-slice stack, iso-surface, 3D histogram, energy nebula, GPS curtain, polar surface, ridgeline, cut-away cube.

Note: the cube-based charts (voxels, iso-surface, slices, nebula, cut-away) use a pseudo-3D cube made by extruding one profile; use `studio3d_volume.py` with several survey lines for a real multi-profile cube.

## All 3D diagrams (GIFs)

### Preview
<p align="center"><img src="preview_helix.gif" width="360" alt="Helix preview"></p>

### Core 3D charts (15 GIFs)
<table>
<tr><td align="center"><img src="gif_bubble_scatter.gif" width="300" alt="Bubble Scatter"><br><sub><b>Bubble Scatter</b></sub></td><td align="center"><img src="gif_contour_slices.gif" width="300" alt="Contour Slices"><br><sub><b>Contour Slices</b></sub></td><td align="center"><img src="gif_donut_3d.gif" width="300" alt="Donut 3D"><br><sub><b>Donut 3D</b></sub></td></tr>
<tr><td align="center"><img src="gif_energy_bars.gif" width="300" alt="Energy Bars"><br><sub><b>Energy Bars</b></sub></td><td align="center"><img src="gif_gps_track.gif" width="300" alt="Gps Track"><br><sub><b>Gps Track</b></sub></td><td align="center"><img src="gif_helix_profile.gif" width="300" alt="Helix Profile"><br><sub><b>Helix Profile</b></sub></td></tr>
<tr><td align="center"><img src="gif_quiver_gradient.gif" width="300" alt="Quiver Gradient"><br><sub><b>Quiver Gradient</b></sub></td><td align="center"><img src="gif_radar_surface.gif" width="300" alt="Radar Surface"><br><sub><b>Radar Surface</b></sub></td><td align="center"><img src="gif_reflector_cloud.gif" width="300" alt="Reflector Cloud"><br><sub><b>Reflector Cloud</b></sub></td></tr>
<tr><td align="center"><img src="gif_stem_lollipop.gif" width="300" alt="Stem Lollipop"><br><sub><b>Stem Lollipop</b></sub></td><td align="center"><img src="gif_trace_ribbons.gif" width="300" alt="Trace Ribbons"><br><sub><b>Trace Ribbons</b></sub></td><td align="center"><img src="gif_trisurf_gps.gif" width="300" alt="Trisurf Gps"><br><sub><b>Trisurf Gps</b></sub></td></tr>
<tr><td align="center"><img src="gif_voxels.gif" width="300" alt="Voxels"><br><sub><b>Voxels</b></sub></td><td align="center"><img src="gif_warr_surface.gif" width="300" alt="Warr Surface"><br><sub><b>Warr Surface</b></sub></td><td align="center"><img src="gif_wireframe.gif" width="300" alt="Wireframe"><br><sub><b>Wireframe</b></sub></td></tr>
</table>

### HD 360° rotation gallery (33 GIFs)
<table>
<tr><td align="center"><img src="rotate360_bars_solar.gif" width="300" alt="Bars Solar"><br><sub><b>Bars Solar</b></sub></td><td align="center"><img src="rotate360_bubbles_pharaoh.gif" width="300" alt="Bubbles Pharaoh"><br><sub><b>Bubbles Pharaoh</b></sub></td><td align="center"><img src="rotate360_contour3d_volcano.gif" width="300" alt="Contour3D Volcano"><br><sub><b>Contour3D Volcano</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_contour_floor_abyss.gif" width="300" alt="Contour Floor Abyss"><br><sub><b>Contour Floor Abyss</b></sub></td><td align="center"><img src="rotate360_curtain_matrix.gif" width="300" alt="Curtain Matrix"><br><sub><b>Curtain Matrix</b></sub></td><td align="center"><img src="rotate360_cutaway_solar.gif" width="300" alt="Cutaway Solar"><br><sub><b>Cutaway Solar</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_cylinder_arctic.gif" width="300" alt="Cylinder Arctic"><br><sub><b>Cylinder Arctic</b></sub></td><td align="center"><img src="rotate360_donut_abyss.gif" width="300" alt="Donut Abyss"><br><sub><b>Donut Abyss</b></sub></td><td align="center"><img src="rotate360_helix_matrix.gif" width="300" alt="Helix Matrix"><br><sub><b>Helix Matrix</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_histogram3d_volcano.gif" width="300" alt="Histogram3D Volcano"><br><sub><b>Histogram3D Volcano</b></sub></td><td align="center"><img src="rotate360_isosurface_abyss.gif" width="300" alt="Isosurface Abyss"><br><sub><b>Isosurface Abyss</b></sub></td><td align="center"><img src="rotate360_isosurface_aurora.gif" width="300" alt="Isosurface Aurora"><br><sub><b>Isosurface Aurora</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_isosurface_pharaoh.gif" width="300" alt="Isosurface Pharaoh"><br><sub><b>Isosurface Pharaoh</b></sub></td><td align="center"><img src="rotate360_isosurface_solar.gif" width="300" alt="Isosurface Solar"><br><sub><b>Isosurface Solar</b></sub></td><td align="center"><img src="rotate360_nebula_abyss.gif" width="300" alt="Nebula Abyss"><br><sub><b>Nebula Abyss</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_polar_surface_pharaoh.gif" width="300" alt="Polar Surface Pharaoh"><br><sub><b>Polar Surface Pharaoh</b></sub></td><td align="center"><img src="rotate360_quiver_volcano.gif" width="300" alt="Quiver Volcano"><br><sub><b>Quiver Volcano</b></sub></td><td align="center"><img src="rotate360_ribbons_cyberpunk.gif" width="300" alt="Ribbons Cyberpunk"><br><sub><b>Ribbons Cyberpunk</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_ridgeline_arctic.gif" width="300" alt="Ridgeline Arctic"><br><sub><b>Ridgeline Arctic</b></sub></td><td align="center"><img src="rotate360_slice_stack_cyberpunk.gif" width="300" alt="Slice Stack Cyberpunk"><br><sub><b>Slice Stack Cyberpunk</b></sub></td><td align="center"><img src="rotate360_sphere_abyss.gif" width="300" alt="Sphere Abyss"><br><sub><b>Sphere Abyss</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_sphere_aurora.gif" width="300" alt="Sphere Aurora"><br><sub><b>Sphere Aurora</b></sub></td><td align="center"><img src="rotate360_sphere_pharaoh.gif" width="300" alt="Sphere Pharaoh"><br><sub><b>Sphere Pharaoh</b></sub></td><td align="center"><img src="rotate360_sphere_solar.gif" width="300" alt="Sphere Solar"><br><sub><b>Sphere Solar</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_stems_arctic.gif" width="300" alt="Stems Arctic"><br><sub><b>Stems Arctic</b></sub></td><td align="center"><img src="rotate360_surface_arctic.gif" width="300" alt="Surface Arctic"><br><sub><b>Surface Arctic</b></sub></td><td align="center"><img src="rotate360_surface_cyberpunk.gif" width="300" alt="Surface Cyberpunk"><br><sub><b>Surface Cyberpunk</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_surface_matrix.gif" width="300" alt="Surface Matrix"><br><sub><b>Surface Matrix</b></sub></td><td align="center"><img src="rotate360_surface_volcano.gif" width="300" alt="Surface Volcano"><br><sub><b>Surface Volcano</b></sub></td><td align="center"><img src="rotate360_terrain_lit_solar.gif" width="300" alt="Terrain Lit Solar"><br><sub><b>Terrain Lit Solar</b></sub></td></tr>
<tr><td align="center"><img src="rotate360_trisurf_gps_matrix.gif" width="300" alt="Trisurf Gps Matrix"><br><sub><b>Trisurf Gps Matrix</b></sub></td><td align="center"><img src="rotate360_voxels_aurora.gif" width="300" alt="Voxels Aurora"><br><sub><b>Voxels Aurora</b></sub></td><td align="center"><img src="rotate360_wireframe_aurora.gif" width="300" alt="Wireframe Aurora"><br><sub><b>Wireframe Aurora</b></sub></td></tr>
</table>

The repository also holds 192 HD stills (`hd_<chart>_<theme>.jpg`, 1600x1400) and 192 thumbnails (`img_<chart>_<theme>.jpg`): every chart in every theme. Open `gallery.html` in a browser to browse them.

## Flat file layout
| Files | Purpose |
|---|---|
| `gprpy.py`, `gprpyGUI.py`, `gprpyCWGUI.py`, `gprpy_main.py` | GPRPy core and the two GUIs |
| `gprIO_*.py`, `gprpyTools.py`, `splash.py`, `splash_*.png` | file readers (DZT, DT1, BSQ, MALA), tools, splash screen |
| `interpSurface.py`, `makeDataCube.py`, `mergeProfiles.py`, `example*.py` | surfaces, data cubes, merging, example scripts |
| `studio3d_*.py`, `studio3d_*.html/json/stl` | 3D Studio code and assets |
| `gallery.html`, `viewer.html` | offline gallery and interactive viewer |
| `gif_*`, `rotate360_*`, `hd_*`, `img_*`, `preview_*` | diagrams and GIFs |
| `FILE____032.*`, `comoffs_*`, `warr_*`, `testpick*.txt` | example radar data |
| `test_studio3d.py` | tests |

## Credits and license
GPRPy is by Alain Plattner (University of Alabama), supported by the National Science Foundation (grants [EAR-1550732](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1550732) and [EAR-2022671](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2022671)). Please cite <https://library.seg.org/doi/10.1190/tle39050332.1>. Original project: <https://github.com/NSGeophysics/GPRPy>.

3D Studio and flat-layout edition: Harpreet Singh. Licensed under the MIT License (see `LICENSE`). The optional f-k migration module (`mig_fk.py`, downloaded by `installMigration.py`) has its own, more restrictive license.
