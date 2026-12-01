import unittest
import numpy as np
from iluminacion.normal_mapping import base_tangente, aplicar

class TestNormalMapping(unittest.TestCase):
    def test_base_y_normales(self):
        p=np.array([[0.,0,0],[1,0,0],[0,1,0]])
        uv=np.array([[0.,0],[1,0],[0,1]])
        base=base_tangente(p,uv)
        n=np.array([[0.,0,1]])
        for rgb, esperado in [([.5,.5,1],[0,0,1]),([1,.5,.5],[1,0,0]),([.5,1,.5],[0,1,0])]:
            np.testing.assert_allclose(aplicar(n,uv[:1],np.array([[rgb]]),base),[esperado])
        self.assertIsNone(base_tangente(p,np.zeros((3,2))))
        espejo=base_tangente(p,np.array([[0.,0],[-1,0],[0,1]]))
        np.testing.assert_allclose(aplicar(n,uv[:1],np.array([[[1,.5,.5]]]),espejo),[[-1,0,0]])
