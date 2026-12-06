"""Export the 'energy bars' 3D bar chart as a printable ASCII STL (run from anywhere)."""
import json, os, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); B=np.array(json.load(open(H+'/studio3d_data.json'))['B'])
def box(x,y,z,dx,dy,dz):
    v=np.array([[x+a*dx,y+b*dy,z+c*dz] for c in (0,1) for b in (0,1) for a in (0,1)])
    f=[(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)]
    return [(v[a],v[b],v[c]) for a,b,c in f]
tris=box(-.1,-.1,-.4,B.shape[1]+.1,B.shape[0]+.1,.4)             # base plate
for i in range(B.shape[0]):
    for j in range(B.shape[1]): tris+=box(j,i,0,.8,.8,.3+B[i,j]*6)
with open(H+'/studio3d_energy_bars.stl','w') as f:
    f.write('solid energy_bars\n')
    for a,b,c in tris:
        n=np.cross(b-a,c-a); n=n/(np.linalg.norm(n) or 1)
        f.write(f'facet normal {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n outer loop\n')
        for p in (a,b,c): f.write(f'  vertex {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n')
        f.write(' endloop\nendfacet\n')
    f.write('endsolid energy_bars\n')
print('energy_bars.stl',len(tris),'triangles')
