import customtkinter as ctk
import pandas as pd
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib
matplotlib.use("TkAgg")

plt.rcParams.update({
    "axes.facecolor": "#1e1e2e",
    "figure.facecolor": "#1e1e2e",
    "axes.edgecolor": "#45475a",
    "axes.labelcolor": "#cdd6f4",
    "xtick.color": "#cdd6f4",
    "ytick.color": "#cdd6f4",
    "text.color": "#cdd6f4",
    "grid.color": "#313244",
    "grid.linestyle": "--",
    "grid.alpha": 0.5,
})

COLORES = ["#89b4fa", "#cba6f7", "#f38ba8", "#a6e3a1", "#fab387",
           "#f9e2af", "#89dceb", "#b4befe", "#74c7ec", "#94e2d5"]

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class AppConsultas(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Consultas")
        self.geometry("1280x720")

        try:
            self.df = pd.read_csv("productos.csv")
        except FileNotFoundError:
            self.df = pd.DataFrame()
            print("No se encontro productos.csv")

        self.frame_actual = LoginFrame(self, self.iniciar_sesion)
        self.frame_actual.pack(expand=True, fill="both")

    def iniciar_sesion(self, usuario, password):
        if not usuario or not password:
            messagebox.showwarning("Error", "Por favor ingresa usuario y contrasena")
            return

        try:
            with open("usuarios.txt", "r") as file:
                credenciales = file.readlines()

            acceso_concedido = False
            for linea in credenciales:
                user_file, pass_file = linea.strip().split(",")
                if usuario == user_file and password == pass_file:
                    acceso_concedido = True
                    break

            if acceso_concedido:
                self.mostrar_interfaz_principal()
            else:
                messagebox.showerror("Error", "Usuario o contrasena incorrectos")

        except FileNotFoundError:
            messagebox.showerror("Error", "No se encontro el archivo usuarios.txt")

    def mostrar_interfaz_principal(self):
        self.frame_actual.destroy()
        self.frame_actual = MainFrame(self, self.df)
        self.frame_actual.pack(expand=True, fill="both")


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, login_callback):
        super().__init__(master)

        self.label_titulo = ctk.CTkLabel(self, text="Inicio de Sesion", font=("Roboto", 24, "bold"))
        self.label_titulo.pack(pady=(100, 20))

        self.entry_user = ctk.CTkEntry(self, placeholder_text="Usuario", width=200)
        self.entry_user.pack(pady=10)

        self.entry_pass = ctk.CTkEntry(self, placeholder_text="Contrasena", show="*", width=200)
        self.entry_pass.pack(pady=10)

        self.btn_login = ctk.CTkButton(
            self, text="Entrar",
            command=lambda: login_callback(self.entry_user.get(), self.entry_pass.get())
        )
        self.btn_login.pack(pady=20)


class MainFrame(ctk.CTkFrame):
    def __init__(self, master, df):
        super().__init__(master)
        self.df = df
        self.canvas_actual = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self.frame_menu = ctk.CTkScrollableFrame(self, width=230, corner_radius=0)
        self.frame_menu.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(self.frame_menu, text="📊 Consultas", font=("Roboto", 16, "bold")).pack(pady=12, padx=10)

        self.frame_resultados = ctk.CTkFrame(self, corner_radius=10)
        self.frame_resultados.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        self.frame_resultados.grid_rowconfigure(1, weight=1)
        self.frame_resultados.grid_columnconfigure(0, weight=1)
        self.frame_resultados.grid_columnconfigure(1, weight=2)

        self.label_res = ctk.CTkLabel(
            self.frame_resultados, text="Selecciona una consulta",
            font=("Roboto", 16, "bold")
        )
        self.label_res.grid(row=0, column=0, columnspan=2, pady=10)

        self.frame_texto = ctk.CTkFrame(self.frame_resultados, fg_color="transparent")
        self.frame_texto.grid(row=1, column=0, padx=(10, 5), pady=(0, 10), sticky="nsew")
        self.frame_texto.grid_rowconfigure(0, weight=1)
        self.frame_texto.grid_columnconfigure(0, weight=1)

        self.textbox_resultados = ctk.CTkTextbox(self.frame_texto, font=("Consolas", 11))
        self.textbox_resultados.grid(row=0, column=0, sticky="nsew")

        self.frame_grafica = ctk.CTkFrame(self.frame_resultados, fg_color="#1e1e2e", corner_radius=8)
        self.frame_grafica.grid(row=1, column=1, padx=(5, 10), pady=(0, 10), sticky="nsew")

        consultas = [
            ("1. Stock", self.q1_stock_cero),
            ("2. Top 3 Mas Vendidos",self.q2_top_vendidos),
            ("3. Precio Promedio / Categoria",self.q3_promedio_categoria),
            ("4. Ingresos por Producto",self.q4_ingresos_totales),
            ("5. Electronica > $2000",self.q5_filtros_multiples),
            ("6. Categoria con mas Stock",self.q6_max_stock_cat),
            ("7. Orden por Precio (Desc)",self.q7_orden_precio),
            ("8. Ventas Globales",self.q8_ventas_globales),
            ("9. Busqueda 'Mooer'",self.q9_busqueda_string),
            ("10. Resumen Estadistico Precio",self.q10_resumen_estadistico),
        ]

        for texto, comando in consultas:
            ctk.CTkButton(
                self.frame_menu, text=texto, command=comando,
                anchor="w", height=36, font=("Roboto", 12)
            ).pack(pady=4, padx=8, fill="x")

    def mostrar_resultado(self, texto):
        self.textbox_resultados.configure(state="normal")
        self.textbox_resultados.delete("1.0", "end")
        self.textbox_resultados.insert("0.0", str(texto))
        self.textbox_resultados.configure(state="disabled")

    def mostrar_grafica(self, fig):
        if self.canvas_actual:
            self.canvas_actual.get_tk_widget().destroy()
            self.canvas_actual = None

        canvas = FigureCanvasTkAgg(fig, master=self.frame_grafica)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.pack(expand=True, fill="both", padx=6, pady=6)
        self.canvas_actual = canvas
        plt.close(fig)

    def sin_datos(self):
        self.mostrar_resultado("No hay datos cargados.")
        self._grafica_vacia("Sin datos")

    def _grafica_vacia(self, msg="Sin resultados"):
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.text(0.5, 0.5, msg, ha="center", va="center", fontsize=14, color="#6c7086")
        ax.axis("off")
        self.mostrar_grafica(fig)

    def q1_stock_cero(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df[self.df['Stock'] == 0][['Producto', 'Categoria']]
        if res.empty:
            self.mostrar_resultado("No hay productos sin stock.")
            return self._grafica_vacia("Sin productos con Stock = 0")

        self.mostrar_resultado(res.to_string(index=False))

        conteo = res['Categoria'].value_counts()
        fig, ax = plt.subplots(figsize=(5, 3.5))
        bars = ax.barh(conteo.index, conteo.values, color=COLORES[:len(conteo)], edgecolor="none", height=0.5)
        ax.bar_label(bars, padding=4, color="#cdd6f4", fontsize=10)
        ax.set_title("Productos sin stock por categoria", pad=10)
        ax.set_xlabel("Cantidad")
        ax.grid(axis="x")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q2_top_vendidos(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df.nlargest(3, 'Ventas Totales')[['Producto', 'Ventas Totales']]
        self.mostrar_resultado(res.to_string(index=False))

        fig, ax = plt.subplots(figsize=(5, 3.5))
        nombres = [p[:20] + "…" if len(p) > 20 else p for p in res['Producto']]
        bars = ax.bar(nombres, res['Ventas Totales'], color=COLORES[:3], edgecolor="none", width=0.5)
        ax.bar_label(bars, padding=4, color="#cdd6f4", fontsize=10)
        ax.set_title("Top 3 Productos mas vendidos", pad=10)
        ax.set_ylabel("Ventas Totales")
        ax.grid(axis="y")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q3_promedio_categoria(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df.groupby('Categoria')['Precio'].mean().round(2).reset_index()
        self.mostrar_resultado(res.to_string(index=False))

        fig, ax = plt.subplots(figsize=(5, 3.5))
        bars = ax.barh(res['Categoria'], res['Precio'], color=COLORES[:len(res)], edgecolor="none", height=0.5)
        ax.bar_label(bars, fmt="$%.0f", padding=4, color="#cdd6f4", fontsize=10)
        ax.set_title("Precio promedio por categoria", pad=10)
        ax.set_xlabel("Precio Promedio ($)")
        ax.grid(axis="x")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q4_ingresos_totales(self):
        if self.df.empty:
            return self.sin_datos()
        temp = self.df.copy()
        temp['Ingresos'] = temp['Precio'] * temp['Ventas Totales']
        res = temp[['Producto', 'Ingresos']].sort_values('Ingresos', ascending=False)
        self.mostrar_resultado(res.to_string(index=False))

        top = res.head(10)
        nombres = [p[:18] + "…" if len(p) > 18 else p for p in top['Producto']]
        fig, ax = plt.subplots(figsize=(5, 4))
        bars = ax.barh(nombres[::-1], top['Ingresos'].iloc[::-1], color=COLORES[:len(top)], edgecolor="none", height=0.6)
        ax.bar_label(bars, fmt="$%.0f", padding=4, color="#cdd6f4", fontsize=9)
        ax.set_title("Ingresos totales por producto (Top 10)", pad=10)
        ax.set_xlabel("Ingresos ($)")
        ax.grid(axis="x")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q5_filtros_multiples(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df[(self.df['Precio'] > 2000) & (self.df['Categoria'] == 'Electronica')][['Producto', 'Precio']]
        if res.empty:
            self.mostrar_resultado("Ningun producto cumple el criterio.")
            return self._grafica_vacia("Sin resultados para\nElectronica > $2000")

        self.mostrar_resultado(res.to_string(index=False))

        nombres = [p[:18] + "…" if len(p) > 18 else p for p in res['Producto']]
        fig, ax = plt.subplots(figsize=(5, 3.5))
        bars = ax.bar(nombres, res['Precio'], color=COLORES[:len(res)], edgecolor="none", width=0.5)
        ax.bar_label(bars, fmt="$%.0f", padding=4, color="#cdd6f4", fontsize=10)
        ax.axhline(2000, color="#f38ba8", linestyle="--", linewidth=1.2, label="Limite $2000")
        ax.set_title("Electronica con precio > $2000", pad=10)
        ax.set_ylabel("Precio ($)")
        ax.legend()
        ax.grid(axis="y")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q6_max_stock_cat(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df.groupby('Categoria')['Stock'].sum().reset_index().sort_values('Stock', ascending=False)
        max_cat = res.iloc[0]
        self.mostrar_resultado(f"Categoria: {max_cat['Categoria']}\nStock Total: {max_cat['Stock']}")

        colores_bar = ["#a6e3a1" if c == max_cat['Categoria'] else "#89b4fa" for c in res['Categoria']]
        fig, ax = plt.subplots(figsize=(5, 3.5))
        bars = ax.barh(res['Categoria'], res['Stock'], color=colores_bar, edgecolor="none", height=0.5)
        ax.bar_label(bars, padding=4, color="#cdd6f4", fontsize=10)
        ax.set_title("Stock total por categoria", pad=10)
        ax.set_xlabel("Unidades en Stock")
        ax.grid(axis="x")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q7_orden_precio(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df.sort_values('Precio', ascending=False)[['Producto', 'Categoria', 'Precio']]
        self.mostrar_resultado(res.to_string(index=False))

        top = res.head(10)
        nombres = [p[:16] + "…" if len(p) > 16 else p for p in top['Producto']]
        fig, ax = plt.subplots(figsize=(5, 4))
        scatter = ax.scatter(top['Precio'].iloc[::-1], range(len(top)),
                             c=COLORES[:len(top)], s=100, zorder=3)
        ax.hlines(range(len(top)), 0, top['Precio'].iloc[::-1],
                  colors="#45475a", linewidth=1, zorder=2)
        ax.set_yticks(range(len(top)))
        ax.set_yticklabels(nombres[::-1], fontsize=9)
        ax.set_title("Top 10 Productos por Precio (Desc)", pad=10)
        ax.set_xlabel("Precio ($)")
        ax.grid(axis="x")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q8_ventas_globales(self):
        if self.df.empty:
            return self.sin_datos()
        total = self.df['Ventas Totales'].sum()
        por_cat = self.df.groupby('Categoria')['Ventas Totales'].sum().reset_index()
        self.mostrar_resultado(f"Total de unidades vendidas: {total:,}\n\nPor categoria:\n{por_cat.to_string(index=False)}")

        fig, ax = plt.subplots(figsize=(5, 3.5))
        wedges, texts, autotexts = ax.pie(
            por_cat['Ventas Totales'],
            labels=por_cat['Categoria'],
            colors=COLORES[:len(por_cat)],
            autopct="%1.1f%%",
            startangle=140,
            pctdistance=0.75,
            wedgeprops=dict(edgecolor="#1e1e2e", linewidth=1.5)
        )
        for at in autotexts:
            at.set_fontsize(9)
            at.set_color("#1e1e2e")
        ax.set_title("Distribucion de Ventas por Categoria", pad=10)
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q9_busqueda_string(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df[self.df['Producto'].str.contains('Mooer', case=False, na=False)][['ID', 'Producto', 'Precio']]
        if res.empty:
            self.mostrar_resultado("No se encontraron coincidencias.")
            return self._grafica_vacia("Sin resultados para\n'Mooer'")

        self.mostrar_resultado(res.to_string(index=False))

        nombres = [p[:20] + "…" if len(p) > 20 else p for p in res['Producto']]
        fig, ax = plt.subplots(figsize=(5, 3.5))
        bars = ax.barh(nombres, res['Precio'], color=COLORES[:len(res)], edgecolor="none", height=0.5)
        ax.bar_label(bars, fmt="$%.0f", padding=4, color="#cdd6f4", fontsize=10)
        ax.set_title("Productos 'Mooer' - Precios", pad=10)
        ax.set_xlabel("Precio ($)")
        ax.grid(axis="x")
        fig.tight_layout()
        self.mostrar_grafica(fig)

    def q10_resumen_estadistico(self):
        if self.df.empty:
            return self.sin_datos()
        res = self.df['Precio'].describe().round(2)
        self.mostrar_resultado(f"Estadisticas de 'Precio':\n\n{res.to_string()}")

        fig, axes = plt.subplots(1, 2, figsize=(5, 3.2))

        axes[0].hist(self.df['Precio'].dropna(), bins=12, color="#89b4fa", edgecolor="#1e1e2e")
        axes[0].set_title("Distribucion", fontsize=10)
        axes[0].set_xlabel("Precio ($)")
        axes[0].set_ylabel("Frecuencia")
        axes[0].grid(axis="y")

        bp = axes[1].boxplot(
            self.df['Precio'].dropna(),
            patch_artist=True,
            medianprops=dict(color="#f38ba8", linewidth=2),
            whiskerprops=dict(color="#cdd6f4"),
            capprops=dict(color="#cdd6f4"),
            flierprops=dict(marker="o", color="#fab387", markersize=5)
        )
        bp['boxes'][0].set_facecolor("#89b4fa")
        bp['boxes'][0].set_alpha(0.7)
        axes[1].set_title("Boxplot", fontsize=10)
        axes[1].set_ylabel("Precio ($)")
        axes[1].grid(axis="y")

        fig.suptitle("Resumen Estadistico - Precio", fontsize=11, y=1.01)
        fig.tight_layout()
        self.mostrar_grafica(fig)


if __name__ == "__main__":
    app = AppConsultas()
    app.mainloop()