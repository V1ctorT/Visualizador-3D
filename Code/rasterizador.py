"""Rasterización CPU: cobertura baricéntrica, Z-buffer y atributos perspectiva-correctos."""
import numpy as np
from transformaciones.pantalla import a_pantalla
from iluminacion import phong, blinn_phong
from texturas import muestrear
from iluminacion.normal_mapping import aplicar

FONDO = (21, 26, 36)


class Rasterizador:
    def __init__(self, ancho, alto):
        self.ancho, self.alto = ancho, alto
        self.imagen = np.empty((alto, ancho, 3), dtype=np.uint8)
        self.imagen[:] = FONDO
        self.z = np.full((alto, ancho), np.inf)

    def triangulo(self, vertices, modo, ojos, color_plano=None, material=None, textura=None, normal_map=None, base=None):
        # Cada fila: clip xyzw, posición mundo xyz, normal xyz, color rgb.
        p = a_pantalla(vertices[:,:4], self.ancho, self.alto)
        x0,y0 = p[0,:2]; x1,y1 = p[1,:2]; x2,y2 = p[2,:2]
        den = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-12:
            return
        xmin = max(0,int(np.floor(p[:,0].min())))
        xmax = min(self.ancho-1,int(np.ceil(p[:,0].max())))
        ymin = max(0,int(np.floor(p[:,1].min())))
        ymax = min(self.alto-1,int(np.ceil(p[:,1].max())))
        if xmin>xmax or ymin>ymax:
            return
        yy,xx = np.ogrid[ymin:ymax+1,xmin:xmax+1]
        x,y = xx+0.5, yy+0.5
        a = ((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den
        b = ((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den
        c = 1-a-b
        profundidad = a*p[0,2]+b*p[1,2]+c*p[2,2]
        zlocal = self.z[ymin:ymax+1,xmin:xmax+1]
        visible = (a>=-1e-9)&(b>=-1e-9)&(c>=-1e-9)&(profundidad>=-1e-8)&(profundidad<=1+1e-8)&(profundidad<zlocal)
        if not np.any(visible):
            return
        zlocal[visible] = profundidad[visible]
        pesos = np.column_stack((a[visible],b[visible],c[visible])) / vertices[:,3]
        pesos /= pesos.sum(axis=1,keepdims=True)
        if material is not None:
            albedo = material.kd
            if textura is not None:
                uv = pesos @ vertices[:,13:15]
                albedo = albedo * muestrear(textura, uv)
            if modo == 'Lambert':
                difusa, especular = color_plano, 0
            elif modo == 'Gouraud':
                difusa = pesos @ vertices[:,10:13]
                especular = pesos @ vertices[:,15:18]
            else:
                shader = phong if modo == 'Phong' else blinn_phong
                normales = pesos @ vertices[:,7:10]
                if normal_map is not None and base is not None:
                    normales = aplicar(normales, pesos @ vertices[:,13:15], normal_map, base, material.fuerza_relieve)
                difusa, especular = shader.factores(pesos @ vertices[:,4:7], normales, ojos, material)
            rgb = albedo*difusa+especular
        elif modo == 'Lambert':
            rgb = color_plano
        elif modo == 'Gouraud':
            rgb = pesos @ vertices[:,10:13]
        else:
            shader = phong if modo == 'Phong' else blinn_phong
            rgb = shader.iluminar(pesos @ vertices[:,4:7], pesos @ vertices[:,7:10], ojos)
        self.imagen[ymin:ymax+1,xmin:xmax+1][visible] = np.rint(np.clip(rgb,0,1)*255).astype(np.uint8)

    def linea(self, a, b, color=(212, 230, 250)):
        """DDA 2D; wireframe deja visibles también las aristas posteriores."""
        p,q = a_pantalla(np.array([a[:4],b[:4]]),self.ancho,self.alto)[:,:2]
        pasos = max(1,int(np.ceil(np.max(np.abs(q-p)))))
        xy = np.floor(np.linspace(p,q,pasos+1)).astype(int)
        x,y = xy.T
        ok = (x>=0)&(x<self.ancho)&(y>=0)&(y<self.alto)
        self.imagen[y[ok],x[ok]] = color
