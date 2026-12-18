"""Numerical checks using only the Python standard library."""
from pathlib import Path
import math
import sys
import unittest
from fractions import Fraction

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills"/"01-geo-motion"/"scripts"))
from motion import project, first_hit, frame_at, beat_time


class MotionTests(unittest.TestCase):
    def test_cues(self):
        self.assertEqual(frame_at(beat_time(12, 120, .25), 30), 188)
        self.assertEqual(frame_at(beat_time(1000, 128), '30000/1001'), 14048)
        self.assertEqual(frame_at(Fraction(1, 48), 24), 1)
        for func, args in [(beat_time, (3, 0)), (frame_at, (1, -25))]:
            with self.assertRaises(ValueError):
                func(*args)

    def test_local_perspective(self):
        camera = project((0,0,0), (0,1,0), 1000, 500, fov=90)
        self.assertEqual(camera((0,20,0)), (500,250,20))
        self.assertAlmostEqual(camera((10,10,0))[0], 750)
        self.assertAlmostEqual(camera((0,10,10))[1], 0)
        self.assertIsNone(camera((0,-1,0)))
        with self.assertRaises(ValueError):
            project((0,0,5), (0,0,0), 100,100)
        down = project((0,0,5), (0,0,0), 100,100,up=(0,1,0))
        self.assertEqual(down((0,0,0)), (50,50,5))

    def test_first_blocker(self):
        origin, target = (0,0,0), (10,0,0)
        near = ('N',(2,-1,-1),(4,1,1))
        far = ('F',(5,-1,-1),(7,1,1))
        outside = ('O',(11,-1,-1),(15,1,1))
        self.assertEqual(first_hit(origin,target,[far,near]),('N',(2,0,0),2))
        self.assertIsNone(first_hit(origin,target,[outside]))
        self.assertIsNone(first_hit((0,2,0),(10,2,0),[near]))
        self.assertEqual(first_hit((0,1,0),(10,1,0),[near])[0], 'N')
        self.assertEqual(first_hit((3,0,0),target,[near])[2], 0)
        with self.assertRaises(ValueError):
            first_hit(origin,origin,[])

    def test_height_changes_visibility(self):
        eye, roof = (0,0,2), (0,20,12)
        def wall(z):
            return [('W',(-1,10,0),(1,12,z))]
        self.assertIsNone(first_hit(eye,roof,wall(6.99)))
        self.assertAlmostEqual(first_hit(eye,roof,wall(7.01))[2], math.sqrt(125))
        self.assertIsNone(first_hit((6,0,2),roof,wall(8)))


if __name__ == '__main__':
    unittest.main()
