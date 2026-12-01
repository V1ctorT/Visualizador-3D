"""Orquesta el pipeline. No conoce la interfaz gráfica."""
import numpy as np
from transformaciones.objeto import homogeneas
from transformaciones.mundo import matriz_modelo, transformar_normales
from transformaciones.camara import matriz_vista, normalizar
from transformaciones.recorte import matriz_proyeccion, recortar
from iluminacion import lambert, gouraud
from iluminacion.normal_mapping import base_tangente
from rasterizador import Rasterizador
from lector_mtl import PREDETERMINADO

MODOS = ('Wireframe','Lambert','Gouraud','Phong','Blinn-Phong')


def renderizar(modelo, angulos=(0,0,0), modo='Lambert', ancho=640, alto=480, distancia=3.4, usar_texturas=True, usar_relieve=True):
    if modo not in MODOS:
        raise ValueError('Modo desconocido')
    raster = Rasterizador(ancho,alto)
    ojos = np.array([0.,0.,distancia])
    m = matriz_modelo(angulos)
    v = matriz_vista(ojos)
    p = matriz_proyeccion(45,ancho/alto,0.1,100)
    # Filas de NumPy equivalen a vectores columna multiplicando por la transpuesta.
    mundo = homogeneas(modelo.vertices) @ m.T
    camara = mundo @ v.T
    clip = camara @ p.T
    normales = normalizar(transformar_normales(modelo.normales, m))
    posiciones = mundo[modelo.caras,:3]
    normales_caras = normalizar(np.cross(posiciones[:,1]-posiciones[:,0],posiciones[:,2]-posiciones[:,0]))

    centros = posiciones.mean(axis=1)
    direccion_camara = ojos - centros
    caras_visibles = np.sum(
        normales_caras * direccion_camara,
        axis=1
    ) > 0
    
    # [clip4, mundo3, normal3, luz difusa RGB3, UV2, especular RGB3]
    for i, cara in enumerate(modelo.caras):
        if modo !='Wireframe' and not caras_visibles[i]: continue
        
        material = modelo.materiales[i] if modelo.materiales else PREDETERMINADO
        uv = modelo.uv[i] if modelo.uv is not None else np.full((3,2),np.nan)
        textura = material.textura if usar_texturas and np.all(np.isfinite(uv)) else None
        normal_map = material.normal_map if usar_texturas and usar_relieve and modo in ('Phong','Blinn-Phong') and np.all(np.isfinite(uv)) else None
        base = base_tangente(posiciones[i], uv) if normal_map is not None else None
        uv = np.nan_to_num(uv)
        difusa = especular = np.zeros((3,3))
        plano = None
        if modo == 'Lambert':
            plano = lambert.factores(posiciones[i].mean(axis=0), normales_caras[i], ojos, material)
        elif modo == 'Gouraud':
            difusa, especular = gouraud.factores_vertices(posiciones[i], normales[i], ojos, material)
        tri = np.concatenate((clip[cara], posiciones[i], normales[i], difusa, uv, especular), axis=-1)
        pol = recortar(tri)
        if len(pol)<3 or np.any(pol[:,3]<=1e-12):
            continue
        if modo=='Wireframe':
            for j in range(len(pol)):
                raster.linea(pol[j],pol[(j+1)%len(pol)])
        else:
            for j in range(1,len(pol)-1):
                raster.triangulo(pol[[0,j,j+1]], modo, ojos, plano, material=material, textura=textura, normal_map=normal_map, base=base)
    return raster.imagen
