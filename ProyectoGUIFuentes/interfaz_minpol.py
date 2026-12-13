import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import os
import shutil
import threading

class MinPolGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MinPol - Optimizador de Polarización (ADA II)")
        self.root.geometry("820x620")
        self.root.configure(bg="#f4f6f9")

        # Ruta de MiniZinc
        self.ruta_minizinc = shutil.which("minizinc") or r"C:\Program Files\MiniZinc\minizinc.exe"

        # Título
        header = tk.Label(
            root, text="Minimización de Polarización en una Población (MinPol)",
            font=("Segoe UI", 14, "bold"), bg="#1e3a5f", fg="white", pady=10
        )
        header.pack(fill=tk.X)

        # Panel de botones superiores
        frame_top = tk.Frame(root, bg="#f4f6f9", pady=10)
        frame_top.pack(fill=tk.X, padx=15)

        btn_cargar = tk.Button(
            frame_top, text="📂 Cargar archivo .mpl", command=self.cargar_mpl,
            font=("Segoe UI", 10, "bold"), bg="#2b6cb0", fg="white", padx=12, pady=5
        )
        btn_cargar.pack(side=tk.LEFT, padx=5)

        btn_ejemplo = tk.Button(
            frame_top, text="📝 Cargar Ejemplo Base", command=self.cargar_ejemplo,
            font=("Segoe UI", 10), bg="#4a5568", fg="white", padx=12, pady=5
        )
        btn_ejemplo.pack(side=tk.LEFT, padx=5)

        # Selector de solver
        tk.Label(frame_top, text="Solver:", bg="#f4f6f9", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=(20, 5))
        self.solver_var = tk.StringVar(value="highs")
        tk.OptionMenu(frame_top, self.solver_var, "highs", "coin-bc", "gecode").pack(side=tk.LEFT)

        # Botón principal exigido por el enunciado
        self.btn_ejecutar = tk.Button(
            frame_top, text="▶ Generar DZN y Ejecutar Modelo", command=self.ejecutar_modelo,
            font=("Segoe UI", 10, "bold"), bg="#2f855a", fg="white", padx=15, pady=5
        )
        self.btn_ejecutar.pack(side=tk.RIGHT, padx=5)

        # Contenedor principal dividido en Entrada (.mpl) y Salida (Resultados)
        frame_main = tk.Frame(root, bg="#f4f6f9")
        frame_main.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

        # Panel Izquierdo: Entrada .mpl
        frame_izq = tk.LabelFrame(frame_main, text="Datos de Entrada (Formato .mpl)", font=("Segoe UI", 10, "bold"), bg="#f4f6f9")
        frame_izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 7))

        self.txt_entrada = scrolledtext.ScrolledText(frame_izq, font=("Consolas", 10), width=38)
        self.txt_entrada.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Panel Derecho: Resultados de MiniZinc
        frame_der = tk.LabelFrame(frame_main, text="Resultados de la Solución", font=("Segoe UI", 10, "bold"), bg="#f4f6f9")
        frame_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(7, 0))

        self.txt_salida = scrolledtext.ScrolledText(frame_der, font=("Consolas", 10), width=45, bg="#1a202c", fg="#e2e8f0")
        self.txt_salida.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Cargar el ejemplo del enunciado al iniciar
        self.cargar_ejemplo()

    def cargar_ejemplo(self):
        ejemplo = (
            "20\n"
            "5\n"
            "12,4,0,4,0\n"
            "0,0.25,0.5,0.75,1\n"
            "1,2,1,1,3\n"
            "0,2,4,5,7\n"
            "1,0,3,4,6\n"
            "3,2,0,2,4\n"
            "4,2,1,0,2\n"
            "8,5,3,2,0\n"
            "20\n"
            "18"
        )
        self.txt_entrada.delete("1.0", tk.END)
        self.txt_entrada.insert(tk.END, ejemplo)

    def cargar_mpl(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo de instancia .mpl",
            filetypes=[("Archivos MinPol", "*.mpl"), ("Todos los archivos", "*.*")]
        )
        if ruta:
            with open(ruta, "r", encoding="utf-8") as f:
                self.txt_entrada.delete("1.0", tk.END)
                self.txt_entrada.insert(tk.END, f.read().strip())

    def convertir_mpl_a_dzn(self, texto_mpl, ruta_dzn):
        lineas = [l.strip() for l in texto_mpl.strip().splitlines() if l.strip()]
        if len(lineas) < 7:
            raise ValueError("El formato .mpl está incompleto.")

        n = int(lineas[0])
        m = int(lineas[1])
        if len(lineas) != 7 + m:
            raise ValueError(f"Se esperaban {7 + m} líneas para m={m}, pero hay {len(lineas)}.")

        p = lineas[2]
        v = lineas[3]
        ce = lineas[4]
        filas_costo = lineas[5 : 5 + m]
        ct = lineas[5 + m]
        max_movs = lineas[6 + m]

        matriz_str = "|\n  ".join(filas_costo)
        contenido_dzn = (
            f"n = {n};\n"
            f"m = {m};\n"
            f"p = [{p}];\n"
            f"v = [{v}];\n"
            f"ce = [{ce}];\n"
            f"costo = [|\n  {matriz_str}\n|];\n"
            f"ct = {ct};\n"
            f"MaxMovs = {max_movs};\n"
        )
        with open(ruta_dzn, "w", encoding="utf-8") as f:
            f.write(contenido_dzn)

    def ejecutar_modelo(self):
        # Ubicar Proyecto.mzn (en la misma carpeta o un nivel arriba)
        dir_actual = os.path.dirname(os.path.abspath(__file__))
        ruta_mzn = os.path.join(dir_actual, "Proyecto.mzn")
        if not os.path.exists(ruta_mzn):
            ruta_mzn = os.path.join(os.path.dirname(dir_actual), "Proyecto.mzn")

        if not os.path.exists(ruta_mzn):
            messagebox.showerror("Error", "No se encontró el archivo Proyecto.mzn.")
            return

        ruta_dzn = os.path.join(os.path.dirname(ruta_mzn), "DatosProyecto.dzn")

        try:
            texto_mpl = self.txt_entrada.get("1.0", tk.END)
            self.convertir_mpl_a_dzn(texto_mpl, ruta_dzn)
        except Exception as e:
            messagebox.showerror("Error en datos .mpl", str(e))
            return

        self.txt_salida.delete("1.0", tk.END)
        self.txt_salida.insert(tk.END, f"Archivo 'DatosProyecto.dzn' creado.\nEjecutando solver {self.solver_var.get()}...\n\n")
        self.btn_ejecutar.config(state=tk.DISABLED)

        solver = self.solver_var.get()
        threading.Thread(
            target=self._ejecutar_en_hilo,
            args=(solver, ruta_mzn, ruta_dzn),
            daemon=True
        ).start()

    def _ejecutar_en_hilo(self, solver, ruta_mzn, ruta_dzn):
        try:
            res = subprocess.run(
                [self.ruta_minizinc, "--solver", solver, ruta_mzn, ruta_dzn],
                capture_output=True, text=True
            )
            self.root.after(0, self._mostrar_resultado, res, None)
        except Exception as e:
            self.root.after(0, self._mostrar_resultado, None, e)

    def _mostrar_resultado(self, res, error):
        self.btn_ejecutar.config(state=tk.NORMAL)
        if error is not None:
            messagebox.showerror("Error al ejecutar MiniZinc", str(error))
            return

        if res.returncode != 0 and not res.stdout.strip():
            self.txt_salida.insert(tk.END, "ERROR DE EJECUCIÓN:\n" + res.stderr)
        else:
            # Mostrar la solución óptima (último bloque antes de ==========)
            bloques = res.stdout.split("----------")
            solucion_final = bloques[-2].strip() if len(bloques) >= 2 else res.stdout.strip()
            self.txt_salida.insert(tk.END, solucion_final + "\n\n(Archivo DatosProyecto.dzn guardado correctamente)")

if __name__ == "__main__":
    root = tk.Tk()
    app = MinPolGUI(root)
    root.mainloop()