"""Muestreo de una imagen RGB en coordenadas UV, sin API gráfica."""
import numpy as np

def muestrear(textura, uv):
    """Vecino más cercano, repetición UV; V crece hacia arriba en OBJ."""
    alto, ancho = textura.shape[:2]
    uv = np.mod(uv, 1.)
    x = np.minimum((uv[:,0]*ancho).astype(int), ancho-1)
    y = alto-1-np.minimum((uv[:,1]*alto).astype(int), alto-1)
    return textura[y,x]
