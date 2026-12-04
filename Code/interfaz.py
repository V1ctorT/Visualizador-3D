"""Tkinter solo controla la aplicación y presenta el framebuffer de Pillow."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from time import perf_counter
from PIL import Image, ImageTk
#Archivos para la carga y renderizado
from lector_obj import cargar_obj
from renderizador import renderizar, MODOS
from animacion import FPS, TOTAL, pose
import math


class Visualizador:
    def __init__(self, ventana):
        self.ventana = ventana
        ventana.title('Visualizador 3D | Renderizado por software')
        ventana.resizable(False, False)
        self.ancho, self.alto = 480, 360
        #Cargamos un modelo por defecto
        self.modelo = cargar_obj(Path(__file__).parent / 'modelos' / 'esfera.obj')
        self.nombre = 'esfera.obj'
        self.modo = tk.StringVar(value='Lambert')
        self.animar = tk.BooleanVar(value=False)
        self.texturas = tk.BooleanVar(value=True)
        self.relieve = tk.BooleanVar(value=True)
        self.fotograma = 0
        self.inicio = perf_counter()
        self.actualizando = False
        self.foto = None
        self.ultimo_frame = None
        self.fps_reales = 0.0
        panel = ttk.Frame(ventana, padding=12); panel.grid(row=0,column=0,sticky='ns')
        ttk.Label(panel,text='Visualizador 3D',font=('TkDefaultFont',14,'bold')).pack(anchor='w',pady=(0,10))
        ttk.Button(panel,text='Abrir archivo OBJ',command=self.abrir).pack(fill='x')
        ttk.Separator(panel).pack(fill='x',pady=12)
        ttk.Label(panel,text='Modo de visualización').pack(anchor='w')
        for modo in MODOS:
            ttk.Radiobutton(panel,text=modo,variable=self.modo,value=modo,command=self.dibujar).pack(anchor='w',pady=3)
        ttk.Checkbutton(panel,text='Usar texturas',variable=self.texturas,command=self.dibujar).pack(anchor='w')
        ttk.Checkbutton(panel,text='Mapa de normales (Phong/Blinn)',variable=self.relieve,command=self.dibujar).pack(anchor='w')
        ttk.Separator(panel).pack(fill='x',pady=12)
        ttk.Checkbutton(panel,text='Animación (5 s, 24 fps)',variable=self.animar,command=self.cambiar_animacion).pack(anchor='w')
        ttk.Button(panel,text='Reiniciar rotación',command=self.reiniciar).pack(fill='x',pady=6)
        ttk.Label(panel,text='Fotograma (0–119)').pack(anchor='w',pady=(6,0))
        self.control = ttk.Scale(panel,from_=0,to=TOTAL-1,command=self.cambiar_fotograma)
        self.control.pack(fill='x')
        ttk.Label(panel,text='Resolución').pack(anchor='w',pady=(12,0))
        self.resolucion = ttk.Combobox(panel,state='readonly',values=('320 × 240','480 × 360','640 × 480'),width=16)
        self.resolucion.current(1); self.resolucion.pack(fill='x')
        self.resolucion.bind('<<ComboboxSelected>>',self.cambiar_resolucion)
        self.lienzo = tk.Label(ventana,background='#151a24',borderwidth=0)
        self.lienzo.grid(row=0,column=1,padx=(0,12),pady=12)
        self.info = ttk.Label(ventana,padding=(12,0,12,10),wraplength=680)
        self.info.grid(row=1,column=0,columnspan=2,sticky='w')
        self.dibujar()
        self.tick()

    def abrir(self):
        ruta = filedialog.askopenfilename(filetypes=[('Wavefront OBJ','*.obj'),('Todos','*.*')])
        if not ruta:
            return
        try:
            modelo = cargar_obj(ruta)
        except (OSError, ValueError) as e:
            messagebox.showerror('No se pudo abrir el OBJ',str(e)); return
        self.modelo, self.nombre = modelo, Path(ruta).name
        self.reiniciar()
        if modelo.avisos:
            messagebox.showwarning('Avisos de materiales', '\n'.join(modelo.avisos))

    def cambiar_resolucion(self,event=None):
        self.ancho,self.alto = map(int,self.resolucion.get().split(' × '))
        self.dibujar()

    def cambiar_animacion(self):
        if self.animar.get():
            self.inicio = perf_counter()-self.fotograma/FPS
        self.dibujar()

    def fijar_fotograma(self, n):
        self.fotograma = n % TOTAL
        self.actualizando = True
        self.control.set(self.fotograma)
        self.actualizando = False

    def cambiar_fotograma(self, valor):
        if self.actualizando:
            return
        self.fotograma = round(float(valor)) % TOTAL
        self.inicio = perf_counter()-self.fotograma/FPS
        self.dibujar()

    def reiniciar(self):
        self.inicio = perf_counter()
        self.fijar_fotograma(0)
        self.dibujar()

    def dibujar(self):
        comienzo = perf_counter()
        imagen = renderizar(self.modelo,pose(self.fotograma),self.modo.get(),self.ancho,self.alto,usar_texturas=self.texturas.get(),usar_relieve=self.relieve.get())
        self.foto = ImageTk.PhotoImage(Image.fromarray(imagen))
        self.lienzo.configure(image=self.foto)
        
        ms = (perf_counter() - comienzo) * 1000
        fps = self.fps_reales

        self.info.configure(
            text=f'{self.nombre} | '
            f'{len(self.modelo.vertices)} vértices | '
            f'{len(self.modelo.caras)} triángulos | '
            f'Frame {self.fotograma+1}/{TOTAL} | '
            f'{ms:.1f} ms | FPS: {fps:.2f}'
        )
        

    def tick(self):
        if self.animar.get():

            ahora = perf_counter()
            intervalo = 1.0 / FPS

            if (self.ultimo_frame is None or
                    ahora - self.ultimo_frame >= intervalo):

                n = int((ahora - self.inicio) * FPS) % TOTAL

                if n != self.fotograma:

                    if self.ultimo_frame is not None:
                        self.fps_reales = 1.0 / (ahora - self.ultimo_frame)

                    self.ultimo_frame = ahora

                    self.fijar_fotograma(n)
                    self.dibujar()

        else:
            self.ultimo_frame = None
            self.fps_reales = 0.0

        self.ventana.after(1, self.tick)


def iniciar():
    ventana = tk.Tk()
    Visualizador(ventana)
    ventana.mainloop()