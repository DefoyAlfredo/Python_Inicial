import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox, simpledialog
from base_datos import obtener_conexion, inicializar_base_datos
from registro_log import registrar_evento
from config import LOG_PATH

PALETA_WINDOWS_OSCURA = {
    "bg_principal": "#202020",
    "bg_superficie": "#2b2b2b",
    "bg_entrada": "#2d2d2d",
    "bg_seleccion": "#005a9e",
    "bg_boton": "#323232",
    "bg_boton_hover": "#3d3d3d",
    "bg_boton_acento": "#0078d4",
    "bg_boton_acento_hover": "#1084d8",
    "fg_texto": "#f3f3f3",
    "fg_tenue": "#a6a6a6",
    "borde": "#454545",
    "fila_par": "#262626",
    "fila_impar": "#2c2c2c",
}


class BotonRedondeado(tk.Canvas):
    """Botón con bordes suaves estilo Windows dibujado sobre Canvas."""

    def __init__(
        self,
        parent,
        texto: str,
        comando=None,
        radio: int = 6,
        ancho: int = None,
        alto: int = 32,
        bg_normal: str = PALETA_WINDOWS_OSCURA["bg_boton"],
        bg_hover: str = PALETA_WINDOWS_OSCURA["bg_boton_hover"],
        bg_activo: str = PALETA_WINDOWS_OSCURA["bg_seleccion"],
        fg: str = PALETA_WINDOWS_OSCURA["fg_texto"],
        borde: str = PALETA_WINDOWS_OSCURA["borde"],
        fuente=("Segoe UI", 9),
        padx: int = 14,
    ):
        parent_bg = PALETA_WINDOWS_OSCURA["bg_principal"]
        try:
            parent_bg = parent.cget("background")
        except tk.TclError:
            pass

        if ancho is None:
            temp_font = tkfont.Font(font=fuente)
            ancho = temp_font.measure(texto) + padx * 2

        super().__init__(
            parent,
            width=ancho,
            height=alto,
            bg=parent_bg,
            highlightthickness=0,
            bd=0,
            cursor="arrow",
        )
        self.texto = texto
        self.comando = comando
        self.radio = radio
        self.bg_normal = bg_normal
        self.bg_hover = bg_hover
        self.bg_activo = bg_activo
        self.fg = fg
        self.borde = borde
        self.fuente = fuente
        self._bg_actual = bg_normal

        self._dibujar()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _poligono_redondeado(self, x1, y1, x2, y2, r):
        puntos = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        return self.create_polygon(puntos, smooth=True, splinesteps=10, fill=self._bg_actual, outline=self.borde)

    def _dibujar(self):
        self.delete("all")
        w = int(self["width"])
        h = int(self["height"])
        r = min(self.radio, w // 2, h // 2)
        self._poligono_redondeado(1, 1, w - 1, h - 1, r)
        self.create_text(w / 2, h / 2, text=self.texto, fill=self.fg, font=self.fuente)

    def _on_enter(self, _evento):
        self._bg_actual = self.bg_hover
        self._dibujar()

    def _on_leave(self, _evento):
        self._bg_actual = self.bg_normal
        self._dibujar()

    def _on_press(self, _evento):
        self._bg_actual = self.bg_activo
        self._dibujar()

    def _on_release(self, evento):
        dentro = 0 <= evento.x <= int(self["width"]) and 0 <= evento.y <= int(self["height"])
        self._bg_actual = self.bg_hover if dentro else self.bg_normal
        self._dibujar()
        if self.comando and dentro:
            self.comando()


class InventarioApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sistema de Gestión de Inventario")
        self.root.geometry("960x580")
        self.root.minsize(800, 480)
        self.root.configure(bg=PALETA_WINDOWS_OSCURA["bg_principal"])

        self._configurar_estilos_windows()
        inicializar_base_datos()
        self._construir_interfaz()
        self.cargar_productos()

    def _configurar_estilos_windows(self):
        p = PALETA_WINDOWS_OSCURA
        estilo = ttk.Style(self.root)
        if "clam" in estilo.theme_names():
            estilo.theme_use("clam")

        self.root.option_add("*TCombobox*Listbox*Background", p["bg_entrada"])
        self.root.option_add("*TCombobox*Listbox*Foreground", p["fg_texto"])
        self.root.option_add("*TCombobox*Listbox*selectBackground", p["bg_seleccion"])
        self.root.option_add("*TCombobox*Listbox*selectForeground", "#ffffff")
        self.root.option_add("*TCombobox*Listbox*Font", ("Segoe UI", 9))

        estilo.configure("TFrame", background=p["bg_principal"])
        estilo.configure("TLabel", background=p["bg_principal"], foreground=p["fg_texto"], font=("Segoe UI", 9))
        estilo.configure(
            "Estado.TLabel",
            background=p["bg_superficie"],
            foreground=p["fg_tenue"],
            font=("Segoe UI", 9),
        )

        estilo.configure(
            "TEntry",
            fieldbackground=p["bg_entrada"],
            foreground=p["fg_texto"],
            insertcolor=p["fg_texto"],
            bordercolor=p["borde"],
            lightcolor=p["borde"],
            darkcolor=p["borde"],
            padding=5,
            font=("Segoe UI", 9),
        )

        estilo.configure(
            "TCombobox",
            fieldbackground=p["bg_entrada"],
            background=p["bg_boton"],
            foreground=p["fg_texto"],
            arrowcolor=p["fg_texto"],
            bordercolor=p["borde"],
            lightcolor=p["borde"],
            darkcolor=p["borde"],
            padding=4,
            font=("Segoe UI", 9),
        )
        estilo.map(
            "TCombobox",
            fieldbackground=[("readonly", p["bg_entrada"])],
            foreground=[("readonly", p["fg_texto"])],
            selectbackground=[("readonly", p["bg_entrada"])],
            selectforeground=[("readonly", p["fg_texto"])],
        )

        estilo.configure(
            "Treeview",
            background=p["bg_superficie"],
            foreground=p["fg_texto"],
            fieldbackground=p["bg_superficie"],
            bordercolor=p["borde"],
            rowheight=28,
            font=("Segoe UI", 9),
        )
        estilo.map(
            "Treeview",
            background=[("selected", p["bg_seleccion"])],
            foreground=[("selected", "#ffffff")],
        )

        estilo.configure(
            "Treeview.Heading",
            background=p["bg_boton"],
            foreground=p["fg_texto"],
            bordercolor=p["borde"],
            relief="flat",
            padding=(6, 6),
            font=("Segoe UI", 9, "bold"),
        )
        estilo.map(
            "Treeview.Heading",
            background=[("active", p["bg_boton_hover"])],
        )

        estilo.configure(
            "Vertical.TScrollbar",
            background=p["bg_boton"],
            troughcolor=p["bg_principal"],
            bordercolor=p["borde"],
            arrowcolor=p["fg_texto"],
        )

    def _crear_boton(self, parent, texto: str, comando, acento: bool = False):
        p = PALETA_WINDOWS_OSCURA
        if acento:
            return BotonRedondeado(
                parent,
                texto=texto,
                comando=comando,
                bg_normal=p["bg_boton_acento"],
                bg_hover=p["bg_boton_acento_hover"],
                bg_activo=p["bg_seleccion"],
                fg="#ffffff",
                borde=p["bg_boton_acento_hover"],
                radio=6,
                alto=32,
                fuente=("Segoe UI", 9, "bold"),
            )
        return BotonRedondeado(
            parent,
            texto=texto,
            comando=comando,
            bg_normal=p["bg_boton"],
            bg_hover=p["bg_boton_hover"],
            bg_activo=p["bg_seleccion"],
            fg=p["fg_texto"],
            borde=p["borde"],
            radio=6,
            alto=32,
            fuente=("Segoe UI", 9),
        )

    def _construir_interfaz(self):
        p = PALETA_WINDOWS_OSCURA

        barra_superior = ttk.Frame(self.root, padding=(12, 10, 12, 8))
        barra_superior.pack(fill=tk.X)

        self._crear_boton(barra_superior, "Registrar producto", self.abrir_modal_registrar, acento=True).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self._crear_boton(barra_superior, "Actualizar seleccionado", self.abrir_modal_actualizar).pack(
            side=tk.LEFT, padx=4
        )
        self._crear_boton(barra_superior, "Eliminar seleccionado", self.eliminar_seleccionado).pack(
            side=tk.LEFT, padx=4
        )
        self._crear_boton(barra_superior, "Reporte stock bajo", self.reporte_stock_bajo_gui).pack(
            side=tk.LEFT, padx=4
        )
        self._crear_boton(barra_superior, "Ver log", self.ver_log).pack(side=tk.LEFT, padx=4)
        self._crear_boton(barra_superior, "Mostrar todos", self.cargar_productos).pack(side=tk.RIGHT, padx=(6, 0))

        barra_busqueda = ttk.Frame(self.root, padding=(12, 2, 12, 10))
        barra_busqueda.pack(fill=tk.X)

        ttk.Label(barra_busqueda, text="Buscar por:").pack(side=tk.LEFT, padx=(0, 6))
        self.criterio_var = tk.StringVar(value="Nombre")
        combo_criterio = ttk.Combobox(
            barra_busqueda,
            textvariable=self.criterio_var,
            values=["ID", "Nombre", "Categoría"],
            state="readonly",
            width=14,
        )
        combo_criterio.pack(side=tk.LEFT, padx=(0, 8))

        self.entrada_busqueda = ttk.Entry(barra_busqueda, width=36)
        self.entrada_busqueda.pack(side=tk.LEFT, padx=(0, 8))
        self.entrada_busqueda.bind("<Return>", lambda _e: self.buscar_productos_gui())

        self._crear_boton(barra_busqueda, "Buscar", self.buscar_productos_gui).pack(side=tk.LEFT)

        frame_tabla = ttk.Frame(self.root, padding=(12, 0, 12, 10))
        frame_tabla.pack(fill=tk.BOTH, expand=True)

        columnas = ("id", "nombre", "descripcion", "cantidad", "precio", "categoria")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")

        self.tabla.tag_configure("par", background=p["fila_par"])
        self.tabla.tag_configure("impar", background=p["fila_impar"])

        encabezados = {
            "id": ("ID", 65, tk.CENTER),
            "nombre": ("Nombre", 190, tk.W),
            "descripcion": ("Descripción", 270, tk.W),
            "cantidad": ("Cantidad", 95, tk.E),
            "precio": ("Precio", 115, tk.E),
            "categoria": ("Categoría", 145, tk.W),
        }

        for col, (texto, ancho, alineacion) in encabezados.items():
            self.tabla.heading(col, text=texto)
            self.tabla.column(col, width=ancho, anchor=alineacion)

        scrollbar_y = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar_y.set)

        self.tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

        self.tabla.bind("<Double-1>", lambda _e: self.abrir_modal_actualizar())

        self.estado_var = tk.StringVar(value="Listo.")
        barra_estado = ttk.Label(
            self.root,
            textvariable=self.estado_var,
            style="Estado.TLabel",
            relief=tk.FLAT,
            anchor=tk.W,
            padding=(12, 6),
        )
        barra_estado.pack(fill=tk.X, side=tk.BOTTOM)

    def _poblar_tabla(self, filas):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for idx, p in enumerate(filas):
            tag = "par" if idx % 2 == 0 else "impar"
            self.tabla.insert(
                "",
                tk.END,
                tags=(tag,),
                values=(
                    p["id"],
                    p["nombre"],
                    p["descripcion"] or "N/A",
                    p["cantidad"],
                    f"${p['precio']:.2f}",
                    p["categoria"] or "N/A",
                ),
            )
        self.estado_var.set(f"Mostrando {len(filas)} registro(s).")

    def cargar_productos(self):
        try:
            with obtener_conexion() as conexion:
                cursor = conexion.cursor()
                cursor.execute("SELECT * FROM productos ORDER BY id ASC")
                filas = cursor.fetchall()
            self._poblar_tabla(filas)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los productos:\n{e}")

    def buscar_productos_gui(self):
        termino = self.entrada_busqueda.get().strip()
        criterio = self.criterio_var.get()

        if not termino:
            self.cargar_productos()
            return

        try:
            with obtener_conexion() as conexion:
                cursor = conexion.cursor()
                if criterio == "ID":
                    if not termino.isdigit():
                        messagebox.showwarning("Dato inválido", "El ID debe ser un número entero.")
                        return
                    cursor.execute("SELECT * FROM productos WHERE id = ?", (int(termino),))
                elif criterio == "Nombre":
                    cursor.execute("SELECT * FROM productos WHERE nombre LIKE ?", (f"%{termino}%",))
                else:
                    cursor.execute("SELECT * FROM productos WHERE categoria LIKE ?", (f"%{termino}%",))
                filas = cursor.fetchall()

            self._poblar_tabla(filas)
            if not filas:
                messagebox.showinfo("Sin resultados", "No se encontraron productos con ese criterio.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al buscar productos:\n{e}")

    def _obtener_producto_seleccionado(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Seleccioná un producto de la tabla primero.")
            return None
        valores = self.tabla.item(seleccion[0], "values")
        prod_id = int(valores[0])
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            cursor.execute("SELECT * FROM productos WHERE id = ?", (prod_id,))
            return cursor.fetchone()

    def _crear_modal(self, titulo_ventana: str, geometria: str = "410x310") -> tk.Toplevel:
        ventana = tk.Toplevel(self.root)
        ventana.title(titulo_ventana)
        ventana.geometry(geometria)
        ventana.configure(bg=PALETA_WINDOWS_OSCURA["bg_principal"])
        ventana.transient(self.root)
        ventana.grab_set()
        return ventana

    def abrir_modal_registrar(self):
        ventana = self._crear_modal("Registrar Nuevo Producto", "410x310")

        campos = {}
        etiquetas = [
            ("Nombre (*):", "nombre"),
            ("Descripción:", "descripcion"),
            ("Cantidad (*):", "cantidad"),
            ("Precio (*):", "precio"),
            ("Categoría:", "categoria"),
        ]

        for idx, (texto, clave) in enumerate(etiquetas):
            ttk.Label(ventana, text=texto).grid(row=idx, column=0, padx=14, pady=9, sticky=tk.W)
            entrada = ttk.Entry(ventana, width=28)
            entrada.grid(row=idx, column=1, padx=14, pady=9)
            campos[clave] = entrada

        def guardar():
            nombre = campos["nombre"].get().strip()
            descripcion = campos["descripcion"].get().strip()
            cantidad_str = campos["cantidad"].get().strip()
            precio_str = campos["precio"].get().strip()
            categoria = campos["categoria"].get().strip()

            if not nombre:
                messagebox.showwarning("Campo obligatorio", "El nombre del producto es obligatorio.", parent=ventana)
                return
            try:
                cantidad = int(cantidad_str)
                precio = float(precio_str)
            except ValueError:
                messagebox.showwarning(
                    "Formato inválido", "Cantidad debe ser entero y precio un número válido.", parent=ventana
                )
                return

            try:
                with obtener_conexion() as conexion:
                    cursor = conexion.cursor()
                    cursor.execute(
                        """
                        INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (nombre, descripcion, cantidad, precio, categoria),
                    )
                    conexion.commit()
                registrar_evento("INFO", f"Producto registrado: {nombre}")
                messagebox.showinfo("Éxito", "¡Producto registrado con éxito!", parent=ventana)
                ventana.destroy()
                self.cargar_productos()
            except Exception as e:
                registrar_evento("ERROR", f"Error al registrar producto: {e}")
                messagebox.showerror("Error", f"Error al registrar el producto:\n{e}", parent=ventana)

        self._crear_boton(ventana, "Guardar", guardar, acento=True).grid(
            row=len(etiquetas), column=0, columnspan=2, pady=16
        )

    def abrir_modal_actualizar(self):
        producto = self._obtener_producto_seleccionado()
        if not producto:
            return

        ventana = self._crear_modal(f"Actualizar Producto #{producto['id']}", "410x310")

        campos = {}
        datos_iniciales = [
            ("Nombre:", "nombre", producto["nombre"]),
            ("Descripción:", "descripcion", producto["descripcion"] or ""),
            ("Cantidad:", "cantidad", str(producto["cantidad"])),
            ("Precio:", "precio", str(producto["precio"])),
            ("Categoría:", "categoria", producto["categoria"] or ""),
        ]

        for idx, (texto, clave, valor_actual) in enumerate(datos_iniciales):
            ttk.Label(ventana, text=texto).grid(row=idx, column=0, padx=14, pady=9, sticky=tk.W)
            entrada = ttk.Entry(ventana, width=28)
            entrada.insert(0, valor_actual)
            entrada.grid(row=idx, column=1, padx=14, pady=9)
            campos[clave] = entrada

        def actualizar():
            nuevo_nombre = campos["nombre"].get().strip() or producto["nombre"]
            nueva_desc = campos["descripcion"].get().strip()
            nueva_cant_str = campos["cantidad"].get().strip()
            nueva_precio_str = campos["precio"].get().strip()
            nueva_cat = campos["categoria"].get().strip()

            try:
                nueva_cant = int(nueva_cant_str) if nueva_cant_str else producto["cantidad"]
                nuevo_precio = float(nueva_precio_str) if nueva_precio_str else producto["precio"]
            except ValueError:
                messagebox.showwarning(
                    "Formato inválido", "Cantidad debe ser entero y precio un número válido.", parent=ventana
                )
                return

            try:
                with obtener_conexion() as conexion:
                    cursor = conexion.cursor()
                    cursor.execute(
                        """
                        UPDATE productos
                        SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
                        WHERE id = ?
                        """,
                        (nuevo_nombre, nueva_desc, nueva_cant, nuevo_precio, nueva_cat, producto["id"]),
                    )
                    conexion.commit()
                registrar_evento("INFO", f"Producto ID {producto['id']} actualizado.")
                messagebox.showinfo("Éxito", "¡Producto actualizado correctamente!", parent=ventana)
                ventana.destroy()
                self.cargar_productos()
            except Exception as e:
                messagebox.showerror("Error", f"Error al actualizar:\n{e}", parent=ventana)

        self._crear_boton(ventana, "Guardar cambios", actualizar, acento=True).grid(
            row=len(datos_iniciales), column=0, columnspan=2, pady=16
        )

    def eliminar_seleccionado(self):
        producto = self._obtener_producto_seleccionado()
        if not producto:
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar el producto ID {producto['id']} ({producto['nombre']})?",
        )
        if not confirmar:
            return

        try:
            with obtener_conexion() as conexion:
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM productos WHERE id = ?", (producto["id"],))
                conexion.commit()
            registrar_evento("INFO", f"Producto ID {producto['id']} eliminado.")
            messagebox.showinfo("Eliminado", "Producto eliminado correctamente.")
            self.cargar_productos()
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar:\n{e}")

    def reporte_stock_bajo_gui(self):
        limite = simpledialog.askinteger(
            "Reporte de Stock Bajo",
            "Ingrese el límite máximo de cantidad para el reporte:",
            parent=self.root,
            minvalue=0,
        )
        if limite is None:
            return

        try:
            with obtener_conexion() as conexion:
                cursor = conexion.cursor()
                cursor.execute("SELECT * FROM productos WHERE cantidad <= ? ORDER BY cantidad ASC", (limite,))
                filas = cursor.fetchall()

            self._poblar_tabla(filas)
            if not filas:
                messagebox.showinfo("Sin resultados", f"No hay productos con cantidad igual o inferior a {limite}.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar el reporte:\n{e}")

    def ver_log(self):
        p = PALETA_WINDOWS_OSCURA
        ventana = self._crear_modal("Registro de Eventos (app.log)", "720x400")

        texto_log = tk.Text(
            ventana,
            wrap=tk.NONE,
            bg=p["bg_superficie"],
            fg=p["fg_texto"],
            insertbackground=p["fg_texto"],
            relief=tk.FLAT,
            padx=10,
            pady=10,
            font=("Consolas", 9),
        )
        texto_log.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        if LOG_PATH.exists():
            contenido = LOG_PATH.read_text(encoding="utf-8", errors="replace")
        else:
            contenido = "El archivo de log aún no existe."

        texto_log.insert(tk.END, contenido)
        texto_log.config(state=tk.DISABLED)


if __name__ == "__main__":
    app_root = tk.Tk()
    app = InventarioApp(app_root)
    app_root.mainloop()
    