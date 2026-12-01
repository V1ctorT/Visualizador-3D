"""Normal mapping en espacio tangente. Convención +Y (OpenGL)."""
import numpy as np
from transformaciones.camara import normalizar
from texturas import muestrear


def base_tangente(pos, uv):
    e1, e2 = pos[1]-pos[0], pos[2]-pos[0]
    d1, d2 = uv[1]-uv[0], uv[2]-uv[0]
    det = d1[0]*d2[1]-d1[1]*d2[0]
    if abs(det) < 1e-12:
        return None
    t = (d2[1]*e1-d1[1]*e2)/det
    b = (-d2[0]*e1+d1[0]*e2)/det
    return normalizar(t), normalizar(b)


def aplicar(normales, uv, mapa, base, fuerza=1.0):
    n = normalizar(normales)
    if base is None or fuerza == 0:
        return n
    t0,b0 = base
    # Gram-Schmidt por fragmento y signo para UV reflejadas.
    t = t0 - np.sum(n*t0,axis=-1,keepdims=True)*n
    valido = np.linalg.norm(t,axis=-1,keepdims=True)>1e-10
    t = normalizar(t)
    b = np.cross(n,t)
    signo = np.where(np.sum(b*b0,axis=-1,keepdims=True)<0,-1.,1.)
    b *= signo
    muestra = 2.*muestrear(mapa,uv)-1.
    muestra[:,:2] *= fuerza
    nm = normalizar(t*muestra[:,0:1]+b*muestra[:,1:2]+n*muestra[:,2:3])
    return np.where(valido & (np.linalg.norm(nm,axis=-1,keepdims=True)>1e-10),nm,n)
