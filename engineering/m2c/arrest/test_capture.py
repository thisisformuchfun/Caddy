import math,unittest
from capture import G,Spring,compression,stiffness_window,force_trace
class CaptureTest(unittest.TestCase):
    def test_limits_equal_force_or_stroke(self):
        m=150.;lo,hi=stiffness_window(m,.002,.05,.008)
        a=compression(m,.002,.05,.008,[Spring(lo)]);b=compression(m,.002,.05,.008,[Spring(hi)])
        self.assertAlmostEqual(a['compression_mm'],8.,places=6)
        self.assertAlmostEqual(b['spring_reaction_g'],3.,places=6)
    def test_one_spring_can_bottom(self):
        a=compression(150.,.002,.05,.008,[Spring(260000.)]);self.assertEqual(a['result'],'bottoms');self.assertGreater(a['hard_stop_m_s'],0)
    def test_two_vs_one_equivalence(self):
        a=compression(150.,.002,.05,.008,[Spring(250000.)]*2);b=compression(150.,.002,.05,.008,[Spring(500000.)]);self.assertEqual(a,b)
    def test_free_energy_without_initial_velocity(self):
        a=compression(150.,0.,0.,.01,[Spring(500000.)]);self.assertAlmostEqual(a['compression_mm'],2*150*G/500000*1000)
    def test_numerical_crosscheck(self):
        springs=[Spring(300000),Spring(300000,.0005),Spring(300000,.001)]
        a=compression(150.,.002,.05,.008,springs);z=force_trace(150.,.002,.05,.008,springs)[-1][1]
        self.assertLess(abs(z*1000-a['compression_mm']),.008)
if __name__=='__main__':unittest.main()
