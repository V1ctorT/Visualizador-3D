"""Blinn-Phong: término especular con H = normalize(L+V)."""
import numpy as np
from .comun import vectores, color_final, BRILLO, normalizar


def iluminar(posicion, normal, ojos):
    n,l,v,nl = vectores(posicion, normal, ojos)
    h = normalizar(l+v)
    nh = np.maximum(np.sum(n*h, axis=-1, keepdims=True),0)
    especular = np.where(nl>0, nh**(BRILLO*4), 0)
    return color_final(nl, especular)


def factores(posicion, normal, ojos, material):
    from .comun import componentes
    n,l,v,nl = vectores(posicion, normal, ojos)
    h = normalizar(l+v)
    nh = np.maximum(np.sum(n*h, axis=-1, keepdims=True),0)
    return componentes(nl, np.where(nl>0, nh**(material.ns*4), 0), material)
