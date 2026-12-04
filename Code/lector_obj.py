"""Lector Wavefront OBJ simple: v, vn, f, índices positivos y relativos."""
from dataclasses import dataclass, field
from pathlib import Path
from lector_mtl import cargar_mtl, PREDETERMINADO
import numpy as np
from transformaciones.camara import normalizar
from transformaciones.objeto import preparar_objeto


@dataclass
class Modelo:
    vertices: np.ndarray
    caras: np.ndarray
    normales: np.ndarray  # (n_triángulos, 3 esquinas, 3 componentes)
    uv: np.ndarray | None = None
    materiales: list = field(default_factory=list)
    avisos: list = field(default_factory=list)


def indice(texto, cantidad):
    n = int(texto)
    i = n-1 if n > 0 else cantidad+n
    if n == 0 or not 0 <= i < cantidad:
        raise ValueError(f'Índice OBJ inválido: {n}')
    return i


def cargar_obj(ruta):
    vertices, normales, caras, ids_normales = [], [], [], []
    coordenadas_uv, ids_uv, nombres_material = [], [], []
    materiales, avisos = {}, []
    material_actual = None
    ruta = Path(ruta)
    with open(ruta, encoding='utf-8-sig') as archivo:
        for numero, linea in enumerate(archivo, 1):
            partes = linea.split('#',1)[0].split()
            if not partes:
                continue
            tipo, *datos = partes
            try:
                if tipo in ('v','vn'):
                    xyz = [float(x) for x in datos[:3]]
                    if len(xyz) != 3 or not np.all(np.isfinite(xyz)):
                        raise ValueError('Se esperaban tres componentes finitas.')
                    (vertices if tipo == 'v' else normales).append(xyz)
                elif tipo == 'vt':
                    uv = [float(x) for x in datos[:2]]
                    if len(uv) != 2 or not np.all(np.isfinite(uv)):
                        raise ValueError('UV inválida')
                    coordenadas_uv.append(uv)
                elif tipo == 'mtllib':
                    try:
                        ms, mensajes = cargar_mtl(ruta.parent / ' '.join(datos))
                        materiales.update(ms); avisos.extend(mensajes)
                    except OSError as e:
                        avisos.append(f'MTL no disponible: {e}')
                elif tipo == 'usemtl':
                    material_actual = ' '.join(datos)
                elif tipo == 'f':
                    esquinas = []
                    for dato in datos:
                        campos = dato.split('/')
                        v = indice(campos[0], len(vertices))
                        n = indice(campos[2], len(normales)) if len(campos)>2 and campos[2] else -1
                        t = indice(campos[1], len(coordenadas_uv)) if len(campos)>1 and campos[1] else -1
                        esquinas.append((v,n,t))
                    if len(esquinas)<3:
                        raise ValueError('Una cara requiere tres vértices.')
                    # Triangulación en abanico: caras convexas simples.
                    for i in range(1,len(esquinas)-1):
                        tri = [esquinas[0], esquinas[i], esquinas[i+1]]
                        caras.append([v for v,n,t in tri]); ids_normales.append([n for v,n,t in tri])
                        ids_uv.append([t for v,n,t in tri]); nombres_material.append(material_actual)
            except (ValueError, IndexError) as e:
                raise ValueError(f'Línea {numero}: {e}') from e
    if not vertices or not caras:
        raise ValueError('El OBJ debe contener vértices y caras.')
    v = preparar_objeto(np.asarray(vertices, dtype=float))
    f = np.asarray(caras, dtype=int); ni = np.asarray(ids_normales, dtype=int)
    
    #Calculo de normales
    cruz = np.cross(v[f[:,1]]-v[f[:,0]], v[f[:,2]]-v[f[:,0]])
    validas = np.linalg.norm(cruz, axis=1)>1e-12
    f, ni, cruz = f[validas], ni[validas], cruz[validas]
    if not len(f):
        raise ValueError('No hay triángulos válidos.')

    # Si faltan vn, promedia normales de las caras adyacentes ponderadas por área.
    acumuladas = np.zeros_like(v)
    for k in range(3):
        np.add.at(acumuladas, f[:,k], cruz)
    ns = normalizar(acumuladas)[f]
    #Si la suma de las normales se anulan, se usa la normal de la cara
    for k in range(3):
        sin_normal = np.linalg.norm(ns[:,k], axis=1)<1e-12
        ns[sin_normal,k] = normalizar(cruz[sin_normal])

    #Uso de vn originales del archivo OBJ cuando existen y son validas
    if normales:
        originales = normalizar(np.asarray(normales, dtype=float))
        mascara = ni >= 0
        indices = ni[mascara]
        nuevas = originales[indices]
        actuales = ns[mascara]
        ns[mascara] = np.where(np.linalg.norm(nuevas,axis=1,keepdims=True)>1e-12,nuevas,actuales)
    ti = np.asarray(ids_uv, dtype=int)[validas]
    uv = np.full((len(f),3,2), np.nan)
    if coordenadas_uv:
        mascara = ti >= 0
        uv[mascara] = np.asarray(coordenadas_uv)[ti[mascara]]
    nombres = np.asarray(nombres_material, dtype=object)[validas]
    for nombre in set(nombres) - {None} - set(materiales):
        avisos.append(f'Material no definido: {nombre}')
    return Modelo(v, f, ns, uv, [materiales.get(n, PREDETERMINADO) for n in nombres], avisos)