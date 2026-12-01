"""Phong: término especular con el vector reflejado R."""
import numpy as np
from .comun import vectores, color_final, BRILLO


def iluminar(posicion, normal, ojos):
    n,l,v,nl = vectores(posicion, normal, ojos)
    r = 2*nl*n-l
    rv = np.maximum(np.sum(r*v, axis=-1, keepdims=True),0)
    especular = np.where(nl>0, rv**BRILLO, 0)
    return color_final(nl, especular)


def factores(posicion, normal, ojos, material):
    from .comun import componentes
    n,l,v,nl = vectores(posicion, normal, ojos)
    r = 2*nl*n-l
    rv = np.maximum(np.sum(r*v, axis=-1, keepdims=True),0)
    return componentes(nl, np.where(nl>0, rv**material.ns, 0), material)
