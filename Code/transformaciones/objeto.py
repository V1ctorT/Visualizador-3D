"""Espacio local: centrado y escalado uniforme para encuadrar el OBJ."""
import numpy as np


def preparar_objeto(vertices):
    centro = (vertices.min(axis=0) + vertices.max(axis=0)) / 2
    locales = vertices - centro
    radio = np.linalg.norm(locales, axis=1).max()
    if radio < 1e-12:
        raise ValueError('El modelo no tiene extensión espacial.')
    return locales / radio


def homogeneas(vertices):
    return np.column_stack((vertices, np.ones(len(vertices))))
