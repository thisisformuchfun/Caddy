"""Exercise every imported hardware module without generating or loading external assets."""
import math
import unittest

import cad
import cables
import contact
import station


class HardwareSmoke(unittest.TestCase):
    def test_carried_hardware(self):
        cad.full()
        self.assertEqual(len(cad.parts), 67)
        self.assertAlmostEqual(cad.summarize("fixed")["reserved_kg"], 5.270238886, places=6)
        self.assertAlmostEqual(cad.summarize("sleeve")["reserved_kg"], contact.SLEEVE_KG, places=6)

    def test_station(self):
        assembly, parts = station.make()
        self.assertEqual(len(parts), 40)
        self.assertEqual(len(assembly.toCompound().Solids()), 40)
        self.assertEqual(len({part["name"] for part in parts}), len(parts))

    def test_cable_routes(self):
        routes = {"hv": (11, cables.HV)}
        routes.update({name: (radius, points) for name, (_, radius, points) in cables.COMMON.items()})
        for name, (radius, points) in routes.items():
            with self.subTest(route=name):
                solid, sample, bend_radius, length = cables.smooth(points, radius)
                self.assertTrue(solid.isValid())
                self.assertGreater(solid.Volume(), 0)
                self.assertGreater(length, math.dist(points[0], points[-1]))
                self.assertGreater(bend_radius, radius)
                self.assertLess(math.dist(sample[0], points[0]), 1e-6)
                self.assertLess(math.dist(sample[-1], points[-1]), 1e-6)
                if name == "hv":
                    self.assertAlmostEqual(length, 1069.2201, places=3)
                    self.assertAlmostEqual(bend_radius, 59.5150, places=3)

    def test_handoffs(self):
        for net in (14, 18):
            for slope in (0, 5):
                with self.subTest(net=net, slope=slope):
                    result = contact.Dock(net, slope).run()
                    self.assertEqual(result["result"], "cycle complete")
                    self.assertIsNone(result["violation"])
                    self.assertLess(result["force_residual_N"], 1e-6)
                    self.assertLess(result["moment_residual_Nm"], 1e-6)

    def test_blocked_latch(self):
        result = contact.Dock(18, 5, "miss_robot_latch").run()
        self.assertEqual(result["result"], "inhibited: relatch_robot")
        self.assertIsNone(result["violation"])
        self.assertTrue(all(value > .98 for value in result["dock_keep"]))

    def test_lift_power_loss(self):
        result = contact.Dock(18, 5).run(power_stage="transfer_to_station")
        self.assertEqual(result["result"], "inhibited: power loss / passive stop")
        self.assertIsNone(result["violation"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
