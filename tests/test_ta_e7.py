"""Synthetic verification only; not lab precision/recall evidence."""
import importlib.util
from pathlib import Path
import unittest
import numpy as np

spec = importlib.util.spec_from_file_location('checks_ta', Path(__file__).resolve().parents[1] / 'ket-qua/checks_ta.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class TestE7(unittest.TestCase):
    def flag(self, points, **changes):
        box = dict(id='1', x=0., y=0., z=0., l=4., w=2., h=2., yaw=0.)
        box.update(changes)
        return checks.rule_center_offset(box, checks.Context(np.asarray(points, dtype=float).reshape(-1, 4), [box]))

    def test_centered(self):
        self.assertEqual(self.flag([[-.5, 0, 0, 1], [.5, 0, 0, 1]]), [])

    def test_threshold(self):
        for offset, expected in ((.299, []), (.3, []), (.301, ['E7'])):
            with self.subTest(offset=offset):
                self.assertEqual(self.flag([[offset, 0, 0, 1]]), expected)

    def test_distance_uses_both_horizontal_axes(self):
        self.assertEqual(self.flag([[.22, .22, 0, 1]]), ['E7'])

    def test_height_alone_is_not_horizontal_offset(self):
        self.assertEqual(self.flag([[0, 0, .8, 1]]), [])

    def test_empty_and_outside_cloud(self):
        self.assertEqual(self.flag([]), [])
        self.assertEqual(self.flag([[20, 0, 0, 1]]), [])

    def test_translation_rotation_and_intensity(self):
        self.assertEqual(self.flag([[10, 20.4, 0, float('nan')]], x=10., y=20., yaw=np.pi / 2), ['E7'])


if __name__ == '__main__':
    unittest.main()
