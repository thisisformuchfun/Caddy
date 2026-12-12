"""Smoke-test the standalone project-owned D retention set (CadQuery required)."""
import unittest
from retention import geometry

class RetentionTest(unittest.TestCase):
    def test_issued_d_metal(self):
        parts = geometry()
        self.assertEqual(len(parts), 46)
        self.assertTrue(all(shape.isValid() for shape, _, _ in parts.values()))
        mass_kg = sum(shape.Volume() * density * 1e-9 for shape, density, _ in parts.values())
        self.assertAlmostEqual(mass_kg, 4.83368114, places=6)

if __name__ == "__main__":
    unittest.main()
