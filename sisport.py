import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import os
from datetime import datetime

# --- CONFIGURACIÓN DE NEGOCIO ---
DEPORTES_PERMITIDOS = {
    "FUTBOL": 11, "KICKINGBALL": 9, "VOLEIBOL": 6,
    "TENIS": 1, "BALONCESTO": 5, "NATACION": 1
}
GENEROS = ["MASCULINO", "FEMENINO"]

# Paleta de Colores "Elite Dark"
COLOR_FONDO = "#0f172a" 
COLOR_CARD = "#1e293b"  
COLOR_ACCENTO = "#38bdf8" 
COLOR_TEXTO = "#f1f5f9"
COLOR_PELIGRO = "#ef4444"

# --- GESTOR DE BASE DE DATOS ---
class SistemaDeporte:
    def __init__(self):
        # Solución punto: Base de datos siempre en la misma carpeta del script
        ruta_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_name = os.path.join(ruta_dir, "sisport_elite_v10.db")
        self.crear_tablas()

    def crear_tablas(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS equipos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_equipo TEXT,
                    deporte TEXT,
                    genero TEXT,
                    fecha_creacion TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS estudiantes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombres TEXT, apellidos TEXT, cedula TEXT UNIQUE,
                    edad INTEGER, deporte TEXT, genero TEXT,
                    en_revision INTEGER DEFAULT 0,
                    id_equipo INTEGER,
                    FOREIGN KEY(id_equipo) REFERENCES equipos(id)
                )
            """)
            conn.commit()

# --- INTERFAZ DE ALTA CALIDAD ---
class AppSISPORT(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SISPORT v10.0 - Elite Management System")
        self.geometry("1000x900")
        self.configure(bg=COLOR_FONDO)
        self.sistema = SistemaDeporte()
        self.aplicar_estilos()
        self.mostrar_menu_principal()

    def aplicar_estilos(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background=COLOR_FONDO)
        style.configure("Card.TFrame", background=COLOR_CARD, relief="flat")
        style.configure("Header.TLabel", font=("Segoe UI", 32, "bold"), foreground=COLOR_ACCENTO, background=COLOR_FONDO)
        style.configure("Sub.TLabel", font=("Segoe UI", 12), foreground="#94a3b8", background=COLOR_FONDO)
        style.configure("TLabel", background=COLOR_CARD, foreground=COLOR_TEXTO, font=("Segoe UI", 10))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), background=COLOR_ACCENTO, foreground=COLOR_FONDO)
        style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), background=COLOR_PELIGRO, foreground="white")

    def limpiar_pantalla(self):
        for widget in self.winfo_children(): widget.destroy()

    def crear_cabecera(self, titulo, subtitulo):
        header = tk.Frame(self, bg=COLOR_FONDO)
        header.pack(fill="x", pady=(40, 10))
        ttk.Label(header, text=titulo, style="Header.TLabel").pack()
        ttk.Label(header, text=subtitulo, style="Sub.TLabel").pack()
        tk.Frame(self, bg=COLOR_ACCENTO, height=2).pack(fill="x", padx=200, pady=20)

    # --- 6. BOTÓN RESET EN INTERFAZ PRINCIPAL ---
    def mostrar_menu_principal(self):
        self.limpiar_pantalla()
        self.crear_cabecera("SISPORT ELITE", "Gestión Deportiva Universitaria")
        
        container = ttk.Frame(self)
        container.pack(expand=True)
        
        btns = [("👤 REGISTRO DE ESTUDIANTES", self.interfaz_estudiante),
                ("🏢 MÓDULO DE COORDINACIÓN", self.interfaz_coordinacion),
                ("🏃 MÓDULO DE ENTRENADOR", self.interfaz_entrenador),
                ("📊 CONSULTAR EQUIPOS", self.interfaz_consulta_equipos)]
        
        for txt, cmd in btns:
            ttk.Button(container, text=txt, command=cmd, width=40).pack(pady=12, ipady=8)
        
        ttk.Button(self, text="BORRAR TODO EL SISTEMA", command=self.resetear_sistema, style="Danger.TButton").pack(side="bottom", pady=50)

    # --- 3 y 4. VALIDACIONES EN ESTUDIANTE ---
    def interfaz_estudiante(self):
        self.limpiar_pantalla()
        self.crear_cabecera("INSCRIPCIÓN", "Registro de nuevos prospectos")
        
        card = ttk.Frame(self, style="Card.TFrame", padding=30); card.pack(pady=10)
        campos = ["Nombres", "Apellidos", "Cédula", "Edad", "Deporte"]
        entries = {}

        for i, c in enumerate(campos):
            ttk.Label(card, text=f"{c.upper()}:").grid(row=i, column=0, sticky="e", padx=10, pady=10)
            e = tk.Entry(card, width=35, font=("Segoe UI", 11)); e.grid(row=i, column=1, padx=10, pady=10)
            entries[c] = e
        
        ttk.Label(card, text="GÉNERO:").grid(row=5, column=0, sticky="e", padx=10, pady=10)
        cb_gen = ttk.Combobox(card, values=GENEROS, state="readonly", width=33); cb_gen.grid(row=5, column=1, padx=10)

        def registrar():
            data = {k: v.get().strip() for k, v in entries.items()}
            g = cb_gen.get()

            # Validación 4: Campos vacíos
            if not all(data.values()) or not g:
                messagebox.showerror("Error", "Debe llenar todos los campos obligatoriamente.")
                return

            # Validación 3: Deporte correcto
            dep_input = data["Deporte"].upper()
            if dep_input not in DEPORTES_PERMITIDOS:
                messagebox.showerror("Error", f"Deporte '{dep_input}' no reconocido.\nPermitidos: {', '.join(DEPORTES_PERMITIDOS.keys())}")
                return

            try:
                with sqlite3.connect(self.sistema.db_name) as conn:
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO estudiantes (nombres, apellidos, cedula, edad, deporte, genero) VALUES (?,?,?,?,?,?)",
                                 (data["Nombres"].upper(), data["Apellidos"].upper(), data["Cédula"], data["Edad"], dep_input, g))
                    conn.commit()
                messagebox.showinfo("Éxito", "Estudiante registrado correctamente.")
                self.mostrar_menu_principal()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Esta cédula ya existe en el sistema.")

        ttk.Button(self, text="GUARDAR REGISTRO", command=registrar, style="Action.TButton").pack(pady=20)
        ttk.Button(self, text="VOLVER", command=self.mostrar_menu_principal).pack()

    # --- 1, 2 y 5. MÓDULO COORDINACIÓN ---
    def interfaz_coordinacion(self):
        self.limpiar_pantalla()
        self.crear_cabecera("COORDINACIÓN", "Filtrado y Selección de Prospectos")

        filtros = ttk.Frame(self, padding=20); filtros.pack()
        
        # Validación 1: Identificación de recuadros
        f1 = ttk.Frame(filtros); f1.pack(side="left", padx=20)
        ttk.Label(f1, text="SELECCIONE DEPORTE:", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        dep_cb = ttk.Combobox(f1, values=list(DEPORTES_PERMITIDOS.keys()), state="readonly", width=25); dep_cb.pack(pady=5)

        f2 = ttk.Frame(filtros); f2.pack(side="left", padx=20)
        ttk.Label(f2, text="SELECCIONE GÉNERO:", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        gen_cb = ttk.Combobox(f2, values=GENEROS, state="readonly", width=25); gen_cb.pack(pady=5)

        lb = tk.Listbox(self, width=100, height=15, bg=COLOR_CARD, fg="white", font=("Consolas", 11), selectmode=tk.MULTIPLE)
        lb.pack(pady=20, padx=50)

        cache_est = []
        def buscar():
            nonlocal cache_est; lb.delete(0, tk.END)
            d, g = dep_cb.get(), gen_cb.get()
            if not d or not g: return
            
            with sqlite3.connect(self.sistema.db_name) as conn:
                cursor = conn.cursor()
                # Validación 5: Muestra todos (con o sin equipo)
                cursor.execute("SELECT id, cedula, nombres, apellidos, id_equipo FROM estudiantes WHERE deporte=? AND genero=?", (d, g))
                cache_est = cursor.fetchall()
            
            # Validación 2: Mensaje si no hay registros
            if not cache_est:
                messagebox.showwarning("Sin Resultados", "No hay estudiantes registrados para este deporte y género.")
                return

            for e in cache_est:
                status = "[YA TIENE EQUIPO]" if e[4] else "[DISPONIBLE]"
                lb.insert(tk.END, f" {e[1].ljust(12)} | {e[2]} {e[3]} | {status}")

        def enviar():
            sel = lb.curselection()
            if not sel: return
            
            ids_a_enviar = []
            for i in sel:
                # Validación 5: No permitir si ya tiene equipo
                if cache_est[i][4] is not None:
                    messagebox.showerror("Acción No Permitida", f"El estudiante {cache_est[i][1]} ya pertenece a un equipo.")
                    return
                ids_a_enviar.append(cache_est[i][0])
            
            with sqlite3.connect(self.sistema.db_name) as conn:
                cursor = conn.cursor()
                for eid in ids_a_enviar:
                    cursor.execute("UPDATE estudiantes SET en_revision = 1 WHERE id = ?", (eid,))
                conn.commit()
            messagebox.showinfo("Éxito", "Prospectos enviados al entrenador.")
            buscar()

        btn_f = ttk.Frame(self); btn_f.pack()
        ttk.Button(btn_f, text="🔍 BUSCAR", command=buscar).pack(side="left", padx=10)
        ttk.Button(btn_f, text="🚀 ENVIAR A REVISIÓN", command=enviar, style="Action.TButton").pack(side="left", padx=10)
        ttk.Button(self, text="VOLVER", command=self.mostrar_menu_principal).pack(pady=20)

    # --- 7 y 8. MÓDULO ENTRENADOR ---
    def interfaz_entrenador(self):
        self.limpiar_pantalla()
        self.crear_cabecera("ENTRENADOR", "Evaluación Técnica")

        filtros = ttk.Frame(self, padding=20); filtros.pack()
        # Validación 1: Labels
        f1 = ttk.Frame(filtros); f1.pack(side="left", padx=15)
        ttk.Label(f1, text="DEPORTE A EVALUAR:").pack()
        d_cb = ttk.Combobox(f1, values=list(DEPORTES_PERMITIDOS.keys()), state="readonly"); d_cb.pack()

        f2 = ttk.Frame(filtros); f2.pack(side="left", padx=15)
        ttk.Label(f2, text="GÉNERO A EVALUAR:").pack()
        g_cb = ttk.Combobox(f2, values=GENEROS, state="readonly"); g_cb.pack()

        lb = tk.Listbox(self, width=90, height=12, bg=COLOR_CARD, fg="white", font=("Consolas", 11), selectmode=tk.MULTIPLE)
        lb.pack(pady=10)

        # Validación 8: Cantidad mínima dinámica
        lbl_min = ttk.Label(self, text="Seleccione categoría para ver el reglamento.", font=("Segoe UI", 10, "italic"), foreground="#fbbf24", background=COLOR_FONDO)
        lbl_min.pack()

        est_ids = []
        def cargar():
            nonlocal est_ids; lb.delete(0, tk.END)
            d, g = d_cb.get(), g_cb.get()
            if not d or not g: return
            
            lbl_min.config(text=f"REQUERIMIENTO REGLAMENTARIO: Mínimo {DEPORTES_PERMITIDOS[d]} estudiantes.")
            
            with sqlite3.connect(self.sistema.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, cedula, nombres, apellidos FROM estudiantes WHERE deporte=? AND genero=? AND en_revision=1 AND id_equipo IS NULL", (d, g))
                rows = cursor.fetchall()
                est_ids = [r[0] for r in rows]
                for r in rows: lb.insert(tk.END, f" C.I: {r[1]} | {r[2]} {r[3]}")
            
            if not rows: messagebox.showwarning("Lista Vacía", "No hay estudiantes en espera de revisión técnica.")

        def formar():
            idxs = lb.curselection()
            d, g = d_cb.get(), g_cb.get()
            if not idxs: return
            if len(idxs) < DEPORTES_PERMITIDOS[d]:
                messagebox.showerror("Regla Incumplida", f"Faltan estudiantes. Este deporte requiere al menos {DEPORTES_PERMITIDOS[d]}.")
                return
            
            nombre_auto = f"Equipo {g.capitalize()} de {d.capitalize()}"
            fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
            
            with sqlite3.connect(self.sistema.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO equipos (nombre_equipo, deporte, genero, fecha_creacion) VALUES (?,?,?,?)", (nombre_auto, d, g, fecha))
                eq_id = cursor.lastrowid
                for i in idxs:
                    cursor.execute("UPDATE estudiantes SET id_equipo=?, en_revision=0 WHERE id=?", (eq_id, est_ids[i]))
                conn.commit()
            messagebox.showinfo("Éxito", f"Se ha conformado el {nombre_auto}.")
            self.mostrar_menu_principal()

        # Validación 7: Botón "No Capacitados"
        def rechazar_por_nivel():
            d, g = d_cb.get(), g_cb.get()
            if not d: return
            with sqlite3.connect(self.sistema.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE estudiantes SET en_revision=0 WHERE deporte=? AND genero=?", (d, g))
                conn.commit()
            messagebox.showwarning("RECHAZO TÉCNICO", "No se tiene un equipo capacitado y no van a practicar.")
            self.mostrar_menu_principal()

        btn_f = ttk.Frame(self); btn_f.pack(pady=20)
        ttk.Button(btn_f, text="📥 CARGAR LISTA", command=cargar).pack(side="left", padx=10)
        ttk.Button(btn_f, text="✅ FORMAR EQUIPO", command=formar, style="Action.TButton").pack(side="left", padx=10)
        ttk.Button(btn_f, text="❌ NO SON CAPACITADOS", command=rechazar_por_nivel, style="Danger.TButton").pack(side="left", padx=10)
        ttk.Button(self, text="VOLVER", command=self.mostrar_menu_principal).pack()

    # --- 9. CONSULTA DE EQUIPOS ESPECÍFICOS ---
    def interfaz_consulta_equipos(self):
        self.limpiar_pantalla()
        self.crear_cabecera("CONSULTA", "Visualización de Equipos Oficiales")

        tk.Label(self, text="SELECCIONE EQUIPO PARA VER INTEGRANTES:", bg=COLOR_FONDO, fg="white").pack()
        
        with sqlite3.connect(self.sistema.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre_equipo, fecha_creacion FROM equipos")
            equipos_lista = cursor.fetchall()
        
        # Diccionario para asociar texto del combo con ID
        mapa_equipos = {f"{e[1]} (Creado: {e[2]})": e[0] for e in equipos_lista}
        cb_equipos = ttk.Combobox(self, values=list(mapa_equipos.keys()), state="readonly", width=60)
        cb_equipos.pack(pady=10)

        cols = ("Nombre", "Apellido", "Cédula", "Edad")
        tabla = ttk.Treeview(self, columns=cols, show="headings")
        for col in cols: tabla.heading(col, text=col)
        tabla.pack(pady=20, fill="x", padx=100)

        def mostrar_integrantes(event):
            for i in tabla.get_children(): tabla.delete(i)
            seleccion = cb_equipos.get()
            if not seleccion: return
            
            id_eq = mapa_equipos[seleccion]
            with sqlite3.connect(self.sistema.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT nombres, apellidos, cedula, edad FROM estudiantes WHERE id_equipo=?", (id_eq,))
                for r in cursor.fetchall():
                    tabla.insert("", "end", values=r)

        cb_equipos.bind("<<ComboboxSelected>>", mostrar_integrantes)
        ttk.Button(self, text="VOLVER AL MENÚ", command=self.mostrar_menu_principal).pack(pady=20)

    def resetear_sistema(self):
        if messagebox.askyesno("BORRADO TOTAL", "¿Seguro que desea eliminar todos los datos de la base de datos?"):
            with sqlite3.connect(self.sistema.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM estudiantes")
                cursor.execute("DELETE FROM equipos")
                conn.commit()
            messagebox.showinfo("Sistema", "Base de datos reseteada.")
            self.mostrar_menu_principal()

if __name__ == "__main__":
    app = AppSISPORT()
    app.mainloop()