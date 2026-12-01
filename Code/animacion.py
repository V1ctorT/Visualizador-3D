"""120 poses periódicas a 24 fps, una revolución por eje cada 5 s."""
import math
import numpy as np

FPS = 24
DURACION = 5
TOTAL = FPS * DURACION
SECUENCIA = np.array([(2*math.pi*i/TOTAL,)*3 for i in range(TOTAL)])


def pose(fotograma):
    return SECUENCIA[fotograma % TOTAL].copy()
