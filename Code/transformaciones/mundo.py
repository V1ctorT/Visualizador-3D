"""Matrices de modelo para vectores columna: T @ Rz @ Ry @ Rx @ S."""
import numpy as np
from math import sin, cos


def matriz_modelo(angulos, traslacion=(0, 0, 0), escala=1.):
    x, y, z = angulos
    rx = np.array([[1,0,0,0],[0,cos(x),-sin(x),0],[0,sin(x),cos(x),0],[0,0,0,1]])
    ry = np.array([[cos(y),0,sin(y),0],[0,1,0,0],[-sin(y),0,cos(y),0],[0,0,0,1]])
    rz = np.array([[cos(z),-sin(z),0,0],[sin(z),cos(z),0,0],[0,0,1,0],[0,0,0,1]])
    s = np.diag([escala, escala, escala, 1.])
    t = np.eye(4); t[:3,3] = traslacion
    return t @ rz @ ry @ rx @ s


def transformar_normales(normales, matriz):
    return normales @ np.linalg.inv(matriz[:3,:3])
