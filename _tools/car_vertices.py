import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd

sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
sub = sub.drop_duplicates('cod_imovel')

def total_parts(gf):
    v = 0; p = 0
    for geom in gf.geometry:
        g = geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]
        p += len(g)
        for q in g:
            v += len(q.exterior.coords) + sum(len(i.coords) for i in q.interiors)
    return int(v), int(p)

v0, p0 = total_parts(sub)
for tol in (0.0002, 0.0005):
    simp = sub.simplify(tol, preserve_topology=True)
    v1, p1 = total_parts(simp)
    inv = sum(1 for x in simp.geometry if x is None or x.is_empty)
    print(f'tol={tol}: vertices {v0} -> {v1} ({100*v1/v0:.0f}%), partes {p0} -> {p1}, nulos {inv}')
