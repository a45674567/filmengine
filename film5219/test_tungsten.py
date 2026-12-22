import unittest
import json
import numpy as np
from tungsten import demosaic, unpack, response, STUDY
from develop import profiles, layer_viewer, positive, render


class TungstenStudy(unittest.TestCase):
    def test_bayer_constant_preserved(self):
        sites = np.tile([2.,4.,4.,9.],(8,9,1))
        rgb = demosaic(sites)
        np.testing.assert_array_equal(rgb, np.broadcast_to([2.,4.,9.],(16,18,3)))

    def test_header_and_packing(self):
        data = bytearray(7002496)
        data[:8] = b'ARRI\x124Vx'
        data[20:28] = np.array([2880,1620],'<u4').tobytes()
        data[92:96] = (5600).to_bytes(4,'little')
        with self.assertRaises(ValueError):
            unpack(data)
        data[92:96] = (3200).to_bytes(4,'little')
        data[4096:4100] = bytes([0,0xef,0xcd,0xab])
        np.testing.assert_array_equal(unpack(data)[0,0,:2], [0xabc,0xdef])

    def test_linear_bracket(self):
        levels = 2.**((8-np.arange(17))*.5)
        codes = 256+levels[:,None,None]*np.array([48,100,200])
        curve,error = response(codes)
        self.assertLess(error,1e-10)
        self.assertTrue(np.all(np.diff(curve[256:])>0))

    def test_viewer_neutral(self):
        m = np.array(json.loads((STUDY/'measurements.json').read_text())['matrix'])
        np.testing.assert_allclose(m.sum(0),1.,atol=1e-10)
        ps = profiles()
        view = layer_viewer(ps,np.linalg.inv(m))
        scan = render(np.full((4,5,3),4.),ps['public'],grain=False)
        rgb = positive(scan,'public',view)
        self.assertLess(np.ptp(rgb),.0005)
