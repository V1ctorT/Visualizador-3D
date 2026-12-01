"""Sistema de cámara diestro; la cámara observa hacia su eje -Z."""
import numpy as np


def normalizar(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def matriz_vista(ojos, objetivo=(0,0,0), arriba=(0,1,0)):
    ojos = np.asarray(ojos, dtype=float)
    z = normalizar(ojos - objetivo)
    x = normalizar(np.cross(arriba, z))
    y = np.cross(z, x)
    vista = np.eye(4)
    vista[:3,:3] = np.array([x, y, z])
    vista[:3,3] = -vista[:3,:3] @ ojos
    return vista
