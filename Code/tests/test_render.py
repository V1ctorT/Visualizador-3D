import unittest
from pathlib import Path
import numpy as np
from lector_obj import cargar_obj
from transformaciones.mundo import matriz_modelo
from transformaciones.camara import matriz_vista
from transformaciones.recorte import matriz_proyeccion,recortar,PLANOS
from animacion import TOTAL,pose
from renderizador import renderizar,MODOS
from rasterizador import FONDO,Rasterizador

BASE = Path(__file__).resolve().parents[1]

class Pruebas(unittest.TestCase):
    def test_matrices(self):
        self.assertTrue(np.allclose(matriz_modelo((0,0,0)),np.eye(4)))
        self.assertTrue(np.allclose(matriz_modelo((0,0,np.pi/2)) @ [1,0,0,1],[0,1,0,1]))
        self.assertTrue(np.allclose(matriz_vista((0,0,3)) @ [0,0,3,1],[0,0,0,1]))
        p=matriz_proyeccion(45,1,0.1,10)
        for z, esperado in [(-.1,-1),(-10,1)]:
            c=p @ [0,0,z,1]; self.assertAlmostEqual(c[2]/c[3],esperado)

    def test_recorte(self):
        tri=np.array([[-2,0,0,1,0],[0,-.5,0,1,1],[0,.5,0,1,1.]])
        r=recortar(tri)
        self.assertEqual(len(r),4)
        self.assertTrue(np.all(r[:,:4] @ PLANOS.T >= -1e-9))
        self.assertTrue(np.allclose(r[np.isclose(r[:,0],-1),4],.5))
        self.assertEqual(len(recortar(tri+[-3,0,0,0,0])),0)

    def test_obj_y_modos(self):
        cubo=cargar_obj(BASE/'modelos/cubo.obj')
        self.assertEqual(len(cubo.caras),12)
        modelo=cargar_obj(BASE/'modelos/esfera.obj')
        imagenes=[]
        for modo in MODOS:
            img=renderizar(modelo,(.2,.3,.4),modo,160,120)
            self.assertEqual(img.shape,(120,160,3))
            self.assertTrue(np.any(np.any(img!=FONDO,axis=2)))
            imagenes.append(img)
        for i in range(len(imagenes)):
            for j in range(i):
                self.assertFalse(np.array_equal(imagenes[i],imagenes[j]))

    def test_profundidad(self):
        a=np.zeros((3,13)); a[:,:4]=[[-.8,-.8,-.5,1],[.8,-.8,-.5,1],[0,.8,-.5,1]]
        b=a.copy(); b[:,2]=.5
        r=Rasterizador(32,32)
        r.triangulo(a,'Lambert',None,np.array([1,0,0]))
        r.triangulo(b,'Lambert',None,np.array([0,1,0]))
        self.assertTrue(np.array_equal(r.imagen[16,16],[255,0,0]))

    def test_animacion(self):
        self.assertEqual(TOTAL,120)
        self.assertTrue(np.array_equal(pose(0),pose(120)))
        self.assertTrue(np.allclose(pose(60),[np.pi]*3))

if __name__=='__main__': unittest.main()
