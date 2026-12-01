# Visualizador 3D por software

Proyecto educativo en Python. El procesamiento 3D y la rasterización se realizan en CPU, sin OpenGL ni motores gráficos. NumPy se usa para aritmética; Pillow y Tkinter solo presentan el framebuffer.

## Ejecutar (Windows)

Desde PowerShell o CMD en la carpeta del proyecto, con Python 3.10 o posterior:

```powershell
python -m pip install -r requirements.txt
python main.py
```

Si el comando `python` no existe en Windows, usar `py` en ambos comandos. Tkinter viene con la instalación habitual de Python para Windows. En Debian/Ubuntu puede requerir `python3-tk`.

La aplicación carga automáticamente `modelos/esfera.obj`. Usa **Abrir archivo OBJ** para probar otro modelo (por ejemplo, `modelos/cubo.obj`). Selecciona uno de los cinco modos y activa la animación con la casilla. El deslizador permite inspeccionar cualquier pose manualmente; al desactivar la animación se mantiene la pose actual. La resolución de 320 × 240 puede ayudar con el rendimiento.

## Estructura

- `main.py`: punto de entrada.
- `interfaz.py`: controles Tkinter y presentación del framebuffer.
- `lector_obj.py`: lectura de `v`, `vn`, `f`; triangulación y generación de normales ausentes.
- `transformaciones/objeto.py`: centrado y escala uniforme, coordenadas homogéneas.
- `transformaciones/mundo.py`: matrices S, Rx, Ry, Rz, T y transformación inversa transpuesta de normales.
- `transformaciones/camara.py`: matriz LookAt, sistema diestro.
- `transformaciones/recorte.py`: matriz perspectiva y clipping homogéneo contra seis planos.
- `transformaciones/pantalla.py`: división entre w, NDC y viewport.
- `iluminacion/comun.py`: material y luz puntual fija, normalización de direcciones.
- `iluminacion/lambert.py`: iluminación difusa por cara.
- `iluminacion/gouraud.py`: iluminación Phong en vértices.
- `iluminacion/phong.py`: reflexión especular de Phong.
- `iluminacion/blinn_phong.py`: reflexión especular mediante vector medio.
- `animacion.py`: secuencia de 120 posiciones angulares.
- `rasterizador.py`: líneas DDA, triángulos baricéntricos, profundidad, interpolación y framebuffer.
- `renderizador.py`: reúne las etapas de renderizado sin depender de Tkinter.
- `modelos/`: OBJ de ejemplo creados para este proyecto.
- `tests/`: pruebas de lógica sin interfaz gráfica.

## Convenciones y matemáticas

Los vértices son vectores columna conceptualmente; en NumPy se almacenan como filas, por ello se usa `vertices @ M.T`. La matriz de modelo es `T @ Rz @ Ry @ Rx @ S`. La cámara se ubica en (0,0,3.4), mira al origen y su eje de observación es -Z. El FOV vertical es 45°, planos near=0.1 y far=100. La proyección cumple `clip = P @ V @ M @ objeto`. Se recorta antes de dividir por w contra `-w <= x,y,z <= w`. Las coordenadas NDC se mapean al framebuffer con origen superior izquierdo. El Z-buffer conserva la profundidad más pequeña.

La rasterización usa pesos baricéntricos de pantalla a,b,c. Para los atributos (posición, normal y color) se corrigen por perspectiva con `q_i = (b_i/w_i) / sum(b_j/w_j)`. La profundidad NDC se interpola linealmente en pantalla. No se utiliza back-face culling; ambas orientaciones se rasterizan, con el Z-buffer resolviendo visibilidad.

La luz y el material se definen en `iluminacion/comun.py`. Todos los cálculos de iluminación se realizan en el espacio del mundo. N: normal unitaria, L: dirección a la luz, V: dirección al observador. El término ambiente es constante y el difuso usa max(N·L,0). Phong usa R = 2(N·L)N-L para el término especular; Blinn-Phong usa H = normalize(L+V). No hay especular si N·L <= 0. Se usa exponente 32 para Phong y 128 para Blinn-Phong para obtener brillos de anchura aproximadamente comparable.

- Wireframe: dibuja aristas de triángulos mediante DDA, incluidas las ocultas; no aplica iluminación.
- Lambert: evalúa iluminación ambiente + difusa una vez por triángulo, en su centro, con normal geométrica.
- Gouraud: evalúa ambiente + difusa + especular en cada vértice e interpola RGB.
- Phong: interpola posición y normal, renormaliza y calcula ambiente + difusa + especular por píxel.
- Blinn-Phong: mismo sombreado por píxel, pero con la fórmula especular de Blinn.

## Animación

`FPS = 24`, `DURACION = 5`, `TOTAL = 120`. Para el fotograma i, los tres ángulos son `2*pi*i/120`. Se recorren las poses 0 a 119 y luego se vuelve a 0, sin duplicar el último fotograma. Se gira simultáneamente sobre X, Y y Z según el orden de matrices especificado. El reloj monotónico controla la reproducción: si el CPU es demasiado lento, se omiten fotogramas atrasados para mantener la duración nominal de 5 segundos. Los 24 fps son un objetivo de presentación, no una garantía de rendimiento.

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

Las pruebas validan matrices, clipping, los cinco modos, profundidad y periodicidad. La lógica se ha probado con NumPy y Pillow instalados; la interfaz gráfica necesita una sesión de escritorio.

## Alcance OBJ simple y limitaciones

- Índices absolutos y negativos; formatos `v`, `v/vt`, `v//vn`, `v/vt/vn`. Las coordenadas de textura se ignoran.
- Caras triangulares y polígonos convexos triangulados en abanico. Para caras cóncavas, triangula previamente en un editor de modelos.
- Respeta `vn` cuando se suministran; si faltan, calcula normales promediadas ponderadas por área. No implementa grupos `s`, materiales MTL, texturas ni sombras. El orden de vértices de las caras determina la orientación de sus normales geométricas.
- El modelo se centra y escala de forma uniforme al cargarlo para que sea visible sin ajustar manualmente la cámara.
- Los modos son excluyentes para comparar los métodos. Wireframe es el modo sin iluminación; muestra diagonales de triangulación y aristas ocultas.
- No se garantiza tiempo real con mallas grandes; el proyecto prioriza claridad y exactitud didáctica.

## Texturas de color (actualización)

El lector OBJ admite `vt`, `v/vt/vn`, `mtllib` y `usemtl`. Se conserva un UV por esquina de triángulo para respetar costuras. `lector_mtl.py` lee un subconjunto MTL (`Ka`, `Kd`, `Ks`, `Ns`, `map_Kd` y referencia `map_Bump`); Pillow decodifica la imagen RGB. `texturas.py` implementa muestreo por vecino más cercano, repetición UV e inversión del eje V. El clipping conserva UV y el rasterizador aplica interpolación con corrección de perspectiva. Los cuatro modos sólidos combinan el albedo con iluminación ambiente/difusa y, cuando corresponde, especular; Gouraud interpola los factores calculados en los vértices. El control «Usar texturas» permite comparar. Se conservan los cinco modos y la animación.

Si faltan las imágenes, el modelo carga con color del material (`Kd`, blanco cuando falta) y un aviso. Para `boteya.obj`, guardar `boteya.mtl` junto a él y el JPG de color en `../GotasAwa/WaterDropletsMixedBubbled001_COL_2K.jpg` o editar `map_Kd` para apuntar a su ubicación. No se incluyen las imágenes originales ni el OBJ del usuario en el ZIP. El mapa de normales/relieve solo se reconoce, no se aplica. No hay transparencia, texturas especulares, opciones de `map_Kd`, múltiples nombres en una misma línea `mtllib` ni filtrado bilineal. El color se calcula directamente en RGB normalizado, sin conversión sRGB lineal. Se requiere Python 3.10+.

Pruebas: `python -m unittest discover -s tests -v`.


## Actualización: mapa de normales

Se admite `map_Bump -bm intensidad archivo` con imágenes RGB de normales en espacio tangente (+Y). El control de mapa de normales actúa en Phong y Blinn-Phong cuando las texturas están habilitadas. No se interpretan mapas de altura, transparencia ni refracción. Se incluye `modelos/boteya.obj` con su MTL y sus dos JPG originales. La textura `cloralexD.jpg` no está referenciada por el material.
