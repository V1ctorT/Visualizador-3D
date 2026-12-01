"""Subconjunto Wavefront MTL: Kd, Ka, Ks, Ns, map_Kd y referencia de relieve."""
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
from PIL import Image

@dataclass
class Material:
    nombre: str = ''
    kd: np.ndarray = field(default_factory=lambda: np.ones(3))
    ka: np.ndarray = field(default_factory=lambda: np.ones(3))
    ks: np.ndarray = field(default_factory=lambda: np.full(3, .5))
    ns: float = 32.
    textura: np.ndarray | None = None
    ruta_textura: Path | None = None
    ruta_relieve: Path | None = None
    normal_map: np.ndarray | None = None
    fuerza_relieve: float = 1.0

# Conserva el material azul del proyecto anterior si no hay MTL.
PREDETERMINADO = Material(kd=np.array([.36,.65,.90]), ks=np.full(3,.65))

def cargar_mtl(ruta):
    ruta = Path(ruta).resolve()
    materiales, avisos = {}, []
    actual = None
    for linea in ruta.read_text(encoding='utf-8-sig').splitlines():
        partes = linea.split('#', 1)[0].strip().split(maxsplit=1)
        if len(partes) != 2:
            continue
        tipo, valor = partes
        if tipo == 'newmtl':
            actual = materiales[valor] = Material(nombre=valor)
        elif actual is not None:
            if tipo in ('Kd','Ka','Ks'):
                rgb = np.array([float(x) for x in valor.split()[:3]])
                if rgb.shape != (3,) or not np.all(np.isfinite(rgb)):
                    raise ValueError(f'Material {actual.nombre}: {tipo} inválido')
                setattr(actual,tipo.lower(),np.clip(rgb,0,1))
            elif tipo == 'Ns':
                ns = float(valor)
                if not np.isfinite(ns):
                    raise ValueError('Ns inválido')
                actual.ns = max(1., ns)
            elif tipo == 'map_Kd':
                # Rutas simples (incluidas rutas con espacios); no opciones MTL.
                actual.ruta_textura = (ruta.parent / valor.strip('"').replace('\\','/')).resolve()
                try:
                    with Image.open(actual.ruta_textura) as img:
                        actual.textura = np.asarray(img.convert('RGB'),dtype=np.float32)/255.
                except (OSError, ValueError) as exc:
                    avisos.append(f'No se pudo cargar textura: {actual.ruta_textura} ({exc})')
            elif tipo.lower() in ('map_bump','bump','norm'):
                if valor.startswith('-bm '):
                    _, fuerza, valor = valor.split(maxsplit=2)
                    actual.fuerza_relieve = float(fuerza)
                    if not np.isfinite(actual.fuerza_relieve):
                        raise ValueError('Intensidad de relieve inválida')
                actual.ruta_relieve = (ruta.parent / valor.strip('"').replace('\\','/')).resolve()
                try:
                    with Image.open(actual.ruta_relieve) as img:
                        # Este visualizador acepta mapas de normales RGB, no mapas de altura.
                        if img.mode not in ('RGB', 'RGBA'):
                            avisos.append(f'Mapa de altura no compatible: {actual.ruta_relieve}')
                        else:
                            actual.normal_map = np.asarray(img.convert('RGB'),dtype=np.float32)/255.
                except (OSError, ValueError) as exc:
                    avisos.append(f'No se pudo cargar mapa de normales: {actual.ruta_relieve} ({exc})')
    return materiales, avisos
