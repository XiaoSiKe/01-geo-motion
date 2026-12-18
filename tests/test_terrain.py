import csv
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills'/'01-geo-motion'/'scripts'))
from terrain import contour_segments, elevation, export, horizon, load, mesh


class TerrainTests(unittest.TestCase):
    def test_uv_and_coordinates(self):
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp)/'dem.csv'
            src.write_text("3,4,5\n0,1,2\n")
            z, spacing, info = load(src, (2,3), None)
            self.assertEqual(z[0], [0,1,2])
            out = Path(temp)/'model'
            result = export(out,z,spacing,info,1,(2,1,20),4)
            self.assertEqual((result['vertices'],result['triangles']), (6,4))
            rows = (out/'terrain.obj').read_text().splitlines()
            self.assertEqual(list(map(float,rows[0].split()[1:])),[0,0,0])
            self.assertAlmostEqual(float(rows[1].split()[1]),1/6)
            self.assertAlmostEqual(float(rows[1].split()[2]),.25)
            with (out/'skyline.csv').open() as f:
                self.assertEqual(len(list(csv.DictReader(f))),4)
            with self.assertRaises(FileExistsError):
                export(out,z,spacing,info,1,None,4)

    def test_axis_orientation_and_peak(self):
        z = [[0]*3,[0]*3,[0,10,0],[0,14,0]]
        status,angle,d,height = horizon(z,(2,4),(2,0,2),0)
        self.assertEqual((status,d,height),('ok',8,10))
        self.assertAlmostEqual(angle,45)
        self.assertEqual(horizon(z,(2,4),(2,0,2),180)[0],'outside')
        self.assertEqual(horizon(z,(2,4),(2,0,2),90)[0],'edge')

    def test_triangle_not_bilinear(self):
        z = [[10,0],[0,10]]
        self.assertAlmostEqual(elevation(z,.5,.5),10)
        state,angle,dist,height = horizon(z,(10,10),(0,10,1),135)
        self.assertEqual(state,'ok')
        self.assertAlmostEqual(dist,math.sqrt(50))
        self.assertAlmostEqual(height,10)
        self.assertAlmostEqual(angle,math.degrees(math.atan(9/dist)))

    def test_contours_and_upward_faces(self):
        for _,pts in mesh([[0,10],[0,10]],(20,7)):
            a,b,c = pts
            self.assertGreater((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]),0)
            segs = list(contour_segments(pts,5))
            middle = [pair for pair in segs if pair[0][2] == 5]
            self.assertEqual(len(middle),1)
            self.assertTrue(all(p[0]==10 for p in middle[0]))

    def test_gap_not_visible(self):
        z = [[0,0,0],[0,None,0],[0,10,0]]
        self.assertEqual(horizon(z,(2,3),(2,0,2),0),('gap',None,None,None))
        self.assertTrue(all(p[2] is not None for _,pts in mesh(z,(2,3)) for p in pts))
        with self.assertRaises(ValueError):
            horizon(z,(2,3),(2,0,-1),0)


if __name__ == '__main__':
    unittest.main()
