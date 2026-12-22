import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ARCHIVO = "control_residuos.csv"
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]
CONT = ["Orgánico", "Plástico", "Papel"]
COLORES = {"Orgánico": "green", "Plástico": "blue", "Papel": "gray"}


class AppResiduos:
    def __init__(self, root):
        root.title("Control de residuos - Cafetería universitaria")
        root.geometry("1000x650")
        # Si no existe el archivo, se crea vacío: los datos se registran a mano
        if not os.path.exists(ARCHIVO):
            pd.DataFrame(columns=["dia", "contenedor", "kg"]).to_csv(ARCHIVO, index=False)
        self.datos = pd.read_csv(ARCHIVO)

        izq = ttk.Frame(root, padding=10)
        izq.pack(side="left", fill="y")
        der = ttk.Frame(root, padding=10)
        der.pack(side="right", fill="both", expand=True)

        def titulo(texto, pady=(10, 0)):
            ttk.Label(izq, text=texto, font=("Arial", 12, "bold")).pack(anchor="w", pady=pady)

        def campo(texto, clase, **kw):
            ttk.Label(izq, text=texto).pack(anchor="w", pady=(8, 0))
            w = clase(izq, **kw)
            w.pack(fill="x")
            return w

        def boton(texto, comando, pady=3):
            ttk.Button(izq, text=texto, command=comando).pack(fill="x", pady=pady)

        titulo("Nuevo registro", 0)
        self.cb_dia = campo("Día:", ttk.Combobox, values=DIAS, state="readonly")
        self.cb_cont = campo("Contenedor:", ttk.Combobox, values=CONT, state="readonly")
        self.cb_dia.current(0)
        self.cb_cont.current(0)
        self.entry_kg = campo("Kilogramos:", ttk.Entry)
        boton("Agregar registro", self.agregar_registro, 10)
        boton("Eliminar último registro", self.eliminar_ultimo, 0)

        titulo("Análisis")
        boton("Promedio por contenedor", self.grafica_promedio)
        boton("Residuos por día", self.grafica_por_dia)
        boton("Guardar gráfica", self.guardar_grafica)

        titulo("Resumen")
        self.lbl_resumen = ttk.Label(izq, justify="left")
        self.lbl_resumen.pack(anchor="w")

        self.tabla = ttk.Treeview(der, columns=("dia", "contenedor", "kg"),
                                  show="headings", height=8)
        for c in self.tabla["columns"]:
            self.tabla.heading(c, text=c.capitalize())
            self.tabla.column(c, width=120, anchor="center")
        self.tabla.pack(fill="x")

        self.figura = Figure(figsize=(6, 4), dpi=100)
        self.ax = self.figura.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figura, master=der)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)

        self.actualizar()

    def actualizar(self):
        """Guarda el CSV y refresca tabla, resumen y gráfica."""
        self.datos.to_csv(ARCHIVO, index=False)
        self.tabla.delete(*self.tabla.get_children())
        for fila in self.datos.tail(30).itertuples(index=False):
            self.tabla.insert("", "end", values=tuple(fila))
        self.tabla.yview_moveto(1)

        if self.datos.empty:
            self.lbl_resumen.config(text="Aún no hay registros.\nAgrega el primero.")
        else:
            est = self.datos.groupby("contenedor")["kg"].agg(["mean", "std"])
            por_dia = self.datos.groupby(["dia", "contenedor"])["kg"].mean().groupby("dia").sum()
            texto = f"Más residuos: {est['mean'].idxmax()}\nDía pico: {por_dia.idxmax()}\n\n"
            texto += "".join(f"{c}:\n  media = {f['mean']:.2f} kg\n  desv. = {f['std']:.2f} kg\n"
                             for c, f in est.iterrows())
            self.lbl_resumen.config(text=texto)
        self.grafica_promedio()

    def agregar_registro(self):
        try:
            kg = float(self.entry_kg.get().replace(",", "."))
            if kg <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Escribe un número mayor que 0.")
            return
        self.datos.loc[len(self.datos)] = [self.cb_dia.get(), self.cb_cont.get(), kg]
        self.datos["kg"] = self.datos["kg"].astype(float)
        self.entry_kg.delete(0, "end")
        self.actualizar()

    def eliminar_ultimo(self):
        if self.datos.empty:
            messagebox.showinfo("Sin datos", "No hay registros para eliminar.")
            return
        self.datos = self.datos[:-1]
        self.actualizar()

    def sin_datos(self):
        """Limpia la gráfica y avisa si todavía no hay registros."""
        self.ax.clear()
        if self.datos.empty:
            self.ax.set_title("Sin datos: agrega registros para ver la gráfica")
            self.canvas.draw()
        return self.datos.empty

    def grafica_promedio(self):
        if self.sin_datos():
            return
        prom = self.datos.groupby("contenedor")["kg"].mean().reindex(CONT)
        self.ax.bar(prom.index, prom.values, color=[COLORES[c] for c in prom.index])
        self.ax.set_title("Promedio diario de residuos por contenedor")
        self.ax.set_ylabel("Kilogramos")
        self.canvas.draw()

    def grafica_por_dia(self):
        if self.sin_datos():
            return
        tabla = (self.datos.groupby(["dia", "contenedor"])["kg"].mean()
                 .unstack().reindex(index=DIAS, columns=CONT))
        for c in CONT:
            self.ax.plot(tabla.index, tabla[c], marker="o", label=c, color=COLORES[c])
        self.ax.set_title("Residuos promedio por día de la semana")
        self.ax.set_ylabel("Kilogramos")
        self.ax.legend()
        self.canvas.draw()

    def guardar_grafica(self):
        ruta = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG", "*.png")])
        if ruta:
            self.figura.savefig(ruta, dpi=150)
            messagebox.showinfo("Listo", "Gráfica guardada.")


if __name__ == "__main__":
    ventana = tk.Tk()
    AppResiduos(ventana)
    ventana.mainloop()