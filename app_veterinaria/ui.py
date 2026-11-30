import tkinter as tk 
from tkinter import messagebox, ttk
from pacientes import crear_paciente, eliminar_paciente, listar_pacientes

class VeterinariaApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Gestión veterinaria - Inicio")
        self.root.geometry("820x500")
        
        self._construir_formulario()
        self._construir_tabla()
        self.refrescar_tabla()
    def _construir_formulario(self) -> None:
        marco = ttk.LabelFrame(self.root, text="Registrar Paciente / Mascota", padding=10)
        marco.pack(fill="x", padx=10, pady=10)
        
        self.entradas = {}
        campos = [
            ("Mascota*", "nombre_mascota"),
            ("Especie*", "especie"),
            ("Raza", "raza"),
            ("Dueño/a*", "duenio"),
            ("Telefono", "telefono"),
            ("Notas / Motivo", "notas"),
        ]
        
        for idx, (etiqueta, clave) in enumerate(campos):
            fila = idx // 2
            col =(idx % 2 ) * 2
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=col, sticky="w", padx=5, pady=4)
            entrada = ttk.Entry(marco, width=28)
            entrada.grid(row=fila, column=col + 1, sticky="ew", padx=5, pady=4)
            self.entradas[clave] = entrada
        marco.columnconfigure(1, weight=1)
        marco.columnconfigure(3, weight=1)
        
        botones = ttk.Frame(marco)
        botones.grid(row=3, column=0, columnspan=4, pady=(8, 0), sticky="e")
        
        ttk.Button(botones, text="Guardar", command=self.guardar_paciente).pack(side="left", padx=5)
        ttk.Button(botones, text="Limpiar", command=self.limpiar_formulario).pack(side="left", padx=5)
        ttk.Button(botones, text="Eliminar Seleccionado", command=self.borrar_seleccionado).pack(side="left", padx=5)
    def _construir_tabla(self) -> None:
        marco_tabla = ttk.LabelFrame(self.root, text="Pacientes Registrados", padding=10)
        marco_tabla.pack(fill="both", expand=True, padx=10, pady=(0, 10))
       
        
        columnas = ("id", "mascota", "especie", "raza", "duenio", "telefono", "notas")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings")
        self.tabla.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        encabezados = {
            "id": "ID",
            "mascota": "Mascota",
            "especie": "Especie",
            "raza":"Raza",
            "duenio": "Dueño/a",
            "telefono": "Telefono",
            "notas": "Notas",
        }
        
        for col in columnas:
            self.tabla.heading(col, text=encabezados[col])
            self.tabla.pack(fill="both", expand=True)
    def limpiar_formulario(self) -> None:
        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)
            
    def guardar_paciente(self) -> None:
        datos = {k: v.get().strip() for k, v in self.entradas.items()}
        if not datos["nombre_mascota"] or not datos["especie"] or not datos["duenio"]:
            messagebox.showwarning("Campor obligatorios", "Completá al menos Mascota, Especie y Dueño/a.")
            return
        
        crear_paciente(
            nombre_mascota=datos["nombre_mascota"],
            especie=datos["especie"],
            raza=datos["raza"],
            duenio=datos["duenio"],
            telefono=datos["telefono"],
            notas=datos["notas"],   
        )
        
        self.limpiar_formulario()
        self.refrescar_tabla()
        messagebox.showinfo("Ésxito", "Paciente registrado correctamente.")
        
    def refrescar_tabla(self) -> None:
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
            
        for p in listar_pacientes():
            self.tabla.insert(
                "",
                tk.END,
                values=(
                    p["id"],
                    p["nombre_mascota"],
                    p["especie"],
                    p["raza"] or "-",
                    p["duenio"],
                    p["telefono"],
                    p["notas"] or "-",
                    
                ),
            )
    def borrar_seleccionado(self) -> None:
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Seleccioná un paciente de la tabla para eliminarlo.")
            return

        valores = self.tabla.item(seleccion[0], "values")
        if len(valores) < 2:
            messagebox.showerror("Error", "No se pudieron leer los datos del paciente seleccionado.")
            return

        try:
            paciente_id = int(valores[0])
        except (TypeError, ValueError):
            messagebox.showerror("Error", "El paciente seleccionado tiene un ID inválido.")
            return

        nombre = valores[1]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar a '{nombre}' (ID {paciente_id})?"):
            eliminar_paciente(paciente_id)
            self.refrescar_tabla()