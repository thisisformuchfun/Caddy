"""Regression tests use synthetic electronic commissioning signals only."""
import unittest
import numpy as np
from hardware_gate import verify
from transducer import STRUTS, FS_N, strut_forces, pad_wrench

class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.targets={"L":np.array([20.,-100.,3290.,139.,-480.,10.]),
                     "R":np.array([-20.,100.,1410.,30.,-60.,-10.])}
        cls.base={"release_or_backup_contact":0,"motor_shunt_contact":0,
                  "residual_set_mm":.02,"peak_abs_gauge_ue":310}
        for s,w in cls.targets.items():
            cls.base[s+"_positive_keys"]=1
            for (name,_,_),f in zip(STRUTS,strut_forces(s,w)):cls.base[s+"_"+name+"_N"]=f
    def run_case(self, **changes):
        rows=[dict(self.base,time_s=i*.01) for i in range(1001)]
        rows[300].update(changes)
        return verify(rows,self.targets,.7,800,{"L","R"})["status"]
    def test_clean(self):self.assertEqual(self.run_case(),"pass")
    def test_backup_touch(self):self.assertEqual(self.run_case(release_or_backup_contact=1),"fail")
    def test_over_range(self):self.assertEqual(self.run_case(R_longitudinal_N=FS_N),"fail")
    def test_released(self):self.assertEqual(self.run_case(L_positive_keys=0),"fail")
    def test_residual(self):self.assertEqual(self.run_case(residual_set_mm=.21),"fail")
    def test_motor_shunt(self):self.assertEqual(self.run_case(motor_shunt_contact=1),"fail")
    def test_bad_sample(self):
        with self.assertRaises(ValueError):self.run_case(L_longitudinal_N=np.nan)
    def test_missing_time(self):self.assertEqual(self.run_case(time_s=3.2),"fail")
    def test_transform_in_both_directions(self):
        for s in ("L","R"):
            for w in np.eye(6):
                np.testing.assert_allclose(pad_wrench(s,strut_forces(s,w)),w,atol=2e-12)
if __name__=="__main__":unittest.main()
