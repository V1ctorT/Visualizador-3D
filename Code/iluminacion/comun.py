"""Material y luz puntual, expresados en espacio del mundo."""
import numpy as np
from transformaciones.camara import normalizar

COLOR = np.array([0.36, 0.65, 0.90])
AMBIENTE = 0.44
DIFUSA = 1.20
ESPECULAR = 0.65
BRILLO = 32
LUZ = np.array([2.5, 3.0, 3.5])


def vectores(posicion, normal, ojos):
    n = normalizar(normal)
    l = normalizar(LUZ - posicion)
    v = normalizar(ojos - posicion)
    nl = np.maximum(np.sum(n*l,axis=-1,keepdims=True),0)
    return n,l,v,nl


def color_final(nl, especular=0):
    return np.clip(COLOR*(AMBIENTE+DIFUSA*nl)+ESPECULAR*especular, 0, 1)


def componentes(nl, especular, material):
    """Separa luz que modula albedo del reflejo especular."""
    return AMBIENTE*material.ka+DIFUSA*nl, material.ks*especular
