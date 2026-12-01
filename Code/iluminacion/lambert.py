"""Flat: una normal geométrica y una evaluación por cara."""
from .comun import vectores, color_final


def iluminar(posicion, normal, ojos):
    _, _, _, nl = vectores(posicion, normal, ojos)
    return color_final(nl)


def factores(posicion, normal, ojos, material):
    from .comun import componentes
    _, _, _, nl = vectores(posicion, normal, ojos)
    return componentes(nl, 0, material)[0]
