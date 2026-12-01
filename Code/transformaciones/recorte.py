"""Proyección perspectiva y recorte homogéneo Sutherland-Hodgman."""
import numpy as np
from math import tan, radians


def matriz_proyeccion(fov, aspecto, cerca, lejos):
    f = 1 / tan(radians(fov) / 2)
    return np.array([[f/aspecto,0,0,0], [0,f,0,0],
                     [0,0,(lejos+cerca)/(cerca-lejos),2*lejos*cerca/(cerca-lejos)],
                     [0,0,-1,0]])


# Cada plano exige dot(clip, plano) >= 0: -w <= x,y,z <= w.
PLANOS = np.array([[1,0,0,1],[-1,0,0,1],[0,1,0,1],[0,-1,0,1],[0,0,1,1],[0,0,-1,1]])


def recortar(poligono):
    """Filas [clip xyzw, atributos...]. Interpola todos al crear vértices."""
    dist = poligono[:,:4] @ PLANOS.T
    if np.all(dist >= 0):
        return poligono
    if np.any(np.all(dist < 0, axis=0)):
        return np.empty((0, poligono.shape[1]))
    for plano in PLANOS:
        if len(poligono) == 0:
            break
        salida = []
        a = poligono[-1]; da = a[:4] @ plano
        for b in poligono:
            db = b[:4] @ plano
            if (da >= 0) != (db >= 0):
                salida.append(a + (da / (da-db)) * (b-a))
            if db >= 0:
                salida.append(b)
            a, da = b, db
        poligono = np.asarray(salida).reshape(-1, poligono.shape[1])
    return poligono
