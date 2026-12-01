"""Gouraud: evalúa Phong en cada vértice, no en cada píxel."""
from .phong import iluminar as iluminar_phong


def colores_vertices(posiciones, normales, ojos):
    return iluminar_phong(posiciones, normales, ojos)

from .phong import factores as factores_vertices
