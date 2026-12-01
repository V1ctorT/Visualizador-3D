import tempfile
import unittest
from pathlib import Path
import numpy as np
from PIL import Image
from lector_obj import cargar_obj
from renderizador import renderizar, MODOS
from texturas import muestrear
from transformaciones.recorte import recortar

class PruebasTexturas(unittest.TestCase):
    def test_uv_muestreo(self):
        imagen = np.array([[[1,0,0],[0,1,0]],[[0,0,1],[1,1,1]]])
        colores = muestrear(imagen,np.array([[.25,.75],[.75,.75],[.25,.25],[1.25,.25]]))
        np.testing.assert_array_equal(colores, [[1,0,0],[0,1,0],[0,0,1],[0,0,1]])

    def test_obj_mtl_textura(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            Image.new('RGB',(4,4),(255,0,0)).save(p/'rojo.png')
            (p/'m.mtl').write_text('newmtl rojo\nmap_Kd rojo.png\nKs 0 0 0\n')
            (p/'m.obj').write_text('mtllib m.mtl\nv -1 -1 0\nv 1 -1 0\nv 1 1 0\nv -1 1 0\nvt 0 0\nvt 1 0\nvt 1 1\nvt 0 1\nvt .2 .3\nusemtl rojo\nf 1/1 2/2 3/3\nf 1/5 3/3 4/4\n')
            m=cargar_obj(p/'m.obj')
            self.assertEqual(m.avisos,[])
            np.testing.assert_allclose(m.uv[:,0],[[0,0],[.2,.3]])
            for modo in MODOS[1:]:
                img=renderizar(m,modo=modo,ancho=80,alto=80)
                self.assertGreater(img[40,40,0],0)
                np.testing.assert_array_equal(img[40,40,1:],[0,0])
                sin=renderizar(m,modo=modo,ancho=80,alto=80,usar_texturas=False)
                self.assertGreater(sin[40,40,1],0)
            (p/'rojo.png').unlink()
            self.assertTrue(cargar_obj(p/'m.obj').avisos)

    def test_recorte_uv(self):
        tri=np.array([[-2,0,0,1,0,0],[0,-.5,0,1,1,0],[0,.5,0,1,1,1.]])
        r=recortar(tri)
        np.testing.assert_allclose(r[np.isclose(r[:,0],-1),4],.5)
