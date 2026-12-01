"""División perspectiva y transformación de viewport, origen arriba-izquierda."""
import numpy as np


def a_pantalla(clip, ancho, alto):
    ndc = clip[:,:3] / clip[:,3,None]
    return np.column_stack(((ndc[:,0]+1)*ancho/2,
                            (1-ndc[:,1])*alto/2,
                            (ndc[:,2]+1)/2))
