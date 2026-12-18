"""Local, metre-based terrain geometry for calibrated ridge and flyover shots."""
import argparse
import csv
import json
import math
from pathlib import Path


def load(path, spacing, nodata):
    """Read a north-first raster. Geographic degrees are never treated as metres."""
    info = {}
    if path.suffix.lower() in ('.tif', '.tiff'):
        import rasterio
        if spacing is not None:
            raise ValueError("GeoTIFF uses its own transform. Omit --spacing.")
        with rasterio.open(path) as f:
            t = f.transform
            if not (f.crs and f.crs.is_projected and
                    math.isclose(f.crs.linear_units_factor[1], 1.0) and
                    t.a > 0 and t.e < 0 and t.b == 0 and t.d == 0):
                raise ValueError("Reproject to a north-up, metre-based projected CRS first.")
            if f.units[0] and f.units[0].lower() not in ('m','meter','metre','meters','metres'):
                raise ValueError("Convert elevations to metres first.")
            info = {'crs': str(f.crs), 'southwest_sample_xy': list(f.xy(f.height-1, 0))}
            spacing = (t.a, -t.e)
            data = f.read(1, masked=True).astype('float64').filled(float('nan'))
            data = data * f.scales[0] + f.offsets[0]
    elif path.suffix.lower() == '.npy':
        import numpy as np
        data = np.load(path, allow_pickle=False)
        if data.ndim != 2 or data.dtype.kind not in 'fiu':
            raise ValueError("Expected a numeric 2-D raster.")
    elif path.suffix.lower() == '.csv':
        with path.open(encoding='utf-8-sig', newline='') as f:
            data = [[float(v) if v.strip() else float('nan') for v in row]
                    for row in csv.reader(f)]
    else:
        raise ValueError("Use .csv, .npy, .tif or .tiff.")
    if not spacing or not all(math.isfinite(v) and v > 0 for v in spacing):
        raise ValueError("CSV and NPY require --spacing DX DY in metres.")
    grid = [[float(v) if math.isfinite(v) and v != nodata else None for v in row]
            for row in reversed(data)]
    if len(grid) < 2 or len(grid[0]) < 2 or any(len(r) != len(grid[0]) for r in grid):
        raise ValueError("Use a rectangular raster of at least 2 x 2 samples.")
    return grid, spacing, info


def mesh(z, spacing):
    """SW-NE diagonal, upward normals. Skip triangles touching missing samples."""
    dx, dy = spacing
    cols = len(z[0])
    for j in range(len(z)-1):
        for i in range(cols-1):
            a = j*cols + i
            for ids in ((a,a+1,a+cols+1), (a,a+cols+1,a+cols)):
                pts = [(k%cols*dx, k//cols*dy, z[k//cols][k%cols]) for k in ids]
                if all(p[2] is not None for p in pts):
                    yield ids, pts


def contour_segments(pts, interval):
    """Intersect each triangular face with regularly spaced horizontal planes."""
    h = [p[2] for p in pts]
    for level in range(math.floor(min(h)/interval)+1, math.floor(max(h)/interval)+1):
        height = level*interval
        hits = []
        for a,b in zip(pts, pts[1:]+pts[:1]):
            if min(a[2],b[2]) < height <= max(a[2],b[2]):
                u = (height-a[2])/(b[2]-a[2])
                hits.append((a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),height))
        if len(hits) == 2 and math.dist(*hits) > 1e-8:
            yield hits


def elevation(z, i, j):
    """Evaluate the triangular mesh at fractional cell indices."""
    w,h = len(z[0]),len(z)
    if not (-1e-8 <= i <= w-1+1e-8 and -1e-8 <= j <= h-1+1e-8):
        return None
    i,j = min(w-1,max(0,i)),min(h-1,max(0,j))
    x,y = min(w-2,int(i)),min(h-2,int(j))
    a,b = i-x,j-y
    weights = [(1-max(a,b),z[y][x]), (min(a,b),z[y+1][x+1]),
               (abs(a-b),z[y][x+1] if a>b else z[y+1][x])]
    if any(v is None and k>1e-10 for k,v in weights):
        return None
    return sum(k*v for k,v in weights if v is not None)


def horizon(z, spacing, eye, az):
    """Exact local skyline over the mesh, up to the DEM boundary.

    Split at every crossed row, column and SW-NE diagonal. On each piece the
    elevation is affine in range, so the maximum slope occurs at an endpoint.
    """
    x,y,h = eye
    dx,dy = spacing
    i,j = x/dx,y/dy
    ground = elevation(z,i,j)
    if ground is None or h <= ground:
        raise ValueError("Eye must be inside the raster and above valid terrain.")
    ang = math.radians(az)
    a,b = math.sin(ang)/dx,math.cos(ang)/dy
    limits = []
    for start,velocity,n in ((i,a,len(z[0])),(j,b,len(z))):
        if abs(velocity) > 1e-15:
            limits.append(((n-1 if velocity>0 else 0)-start)/velocity)
    end = min(limits)
    if end <= 1e-8:
        return ('outside',None,None,None)
    cuts = {end}
    for start,velocity in ((i,a),(j,b),(i-j,a-b)):
        if abs(velocity) < 1e-15:
            continue
        lo,hi = sorted((start,start+velocity*end))
        for k in range(math.floor(lo)+1,math.ceil(hi)):
            dist = (k-start)/velocity
            if 1e-8 < dist < end:
                cuts.add(dist)
    best = -math.inf
    hit = None
    prev = 0.
    for d in sorted(cuts):
        mid = (d+prev)*.5
        v = elevation(z,i+a*d,j+b*d)
        if v is None or elevation(z,i+a*mid,j+b*mid) is None:
            return ('gap',None,None,None)
        angle = math.degrees(math.atan2(v-h,d))
        if angle > best:
            best,hit = angle,(d,v)
        prev = d
    return ('edge' if math.isclose(hit[0],end) else 'ok',best,*hit)


def export(folder,z,spacing,info,interval,eye,rays):
    dx,dy = spacing
    w,h = len(z[0]),len(z)
    if not math.isfinite(interval) or interval <= 0 or rays < 1:
        raise ValueError("Use a positive contour interval and ray count.")
    if eye is not None and not all(math.isfinite(v) for v in eye):
        raise ValueError("Eye coordinates must be finite.")
    if next(mesh(z,spacing),None) is None:
        raise ValueError("No complete triangles.")
    if eye is not None:
        horizon(z,spacing,eye,0)
    folder.mkdir(parents=True,exist_ok=False)
    ids = {}
    faces = 0
    segments = set()
    with (folder/'terrain.obj').open('w',encoding='ascii') as out:
        for y,row in enumerate(z):
            for x,v in enumerate(row):
                if v is None:
                    continue
                ids[y*w+x] = len(ids)+1
                out.write(f'v {x*dx:.8f} {y*dy:.8f} {v:.8f}\n')
                out.write(f'vt {(x+.5)/w:.10f} {(y+.5)/h:.10f}\n')
        for tri,pts in mesh(z,spacing):
            out.write('f '+' '.join(f'{ids[i]}/{ids[i]}' for i in tri)+'\n')
            faces += 1
            for line in contour_segments(pts,interval):
                segments.add(tuple(sorted(tuple(round(v,8) for v in p) for p in line)))
    with (folder/'contours.obj').open('w',encoding='ascii') as out:
        last = None
        for n,(p,q) in enumerate(sorted(segments,key=lambda s:(s[0][2],s))):
            if p[2] != last:
                last = p[2]
                out.write(f'g elevation_{last:g}m\n')
            for pt in (p,q):
                out.write('v '+' '.join(map(str,pt))+'\n')
            out.write(f'l {2*n+1} {2*n+2}\n')
    if eye is not None:
        with (folder/'skyline.csv').open('w',newline='',encoding='utf-8') as out:
            wr = csv.writer(out)
            wr.writerow(['azimuth_deg','status','angle_deg','range_m','elevation_m'])
            for k in range(rays):
                az = k*360/rays
                wr.writerow([az,*horizon(z,spacing,eye,az)])
    report = dict(info,shape=[h,w],spacing_m=spacing,origin="SW cell centre",
                  axes="east,north,up",vertices=len(ids),triangles=faces,
                  interval_m=interval,segments=len(segments),eye_m=eye,
                  rays=rays if eye is not None else 0)
    (folder/'model.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path,help='new directory')
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--dem',type=Path)
    source.add_argument('--demo',action='store_true',help='synthetic saddle, metres')
    p.add_argument('--spacing',type=float,nargs=2,metavar=('DX','DY'))
    p.add_argument('--nodata',type=float)
    p.add_argument('--interval',type=float,default=20)
    p.add_argument('--eye',type=float,nargs=3,metavar=('E','N','Z'))
    p.add_argument('--rays',type=int,default=720)
    a = p.parse_args()
    try:
        if a.demo:
            if a.spacing or a.nodata is not None:
                p.error('--spacing and --nodata are for --dem')
            def hill(x,y):
                return (70+16*math.sin(x/21)*math.cos(y/24)
                        + (120+80*math.cos((x-54)/16))*math.exp(-((y-71-6*math.sin(x/23))/9)**2)
                        + 85*math.exp(-((y-43-7*math.cos(x/16))/7)**2))
            z = [[hill(x,y) for x in range(161)] for y in range(121)]
            step,info = (10.,10.),{'synthetic':True}
            eye = a.eye or (800,100,110)
        else:
            z,step,info = load(a.dem,a.spacing,a.nodata)
            eye = a.eye
        print(json.dumps(export(a.output,z,step,info,a.interval,eye,a.rays)))
    except (ValueError,OSError,ImportError) as exc:
        p.error(str(exc))


if __name__ == '__main__':
    main()
