import subprocess
import time
import os
import re
import shutil

ruta_minizinc = shutil.which("minizinc") or r"C:\Program Files\MiniZinc\minizinc.exe"

esperados = [
    0.09, 0.000, 0.000, 0.000, 0.482, 0.003, 3.085, 4.323, 5.373, 9.686,
    10.349, 3.721, 12.417, 6.549, 10.313, 18.786, 14.171, 17.897, 19.603, 23.566,
    24.175, 31.135, 3.822, 29.902, 24.775, 30.748, 25.021, 14.683, 29.999, 0.0
]

solver = "highs"

print(f"{'Instancia':<15} | {'Esperado':<10} | {'Obtenido':<10} | {'Tiempo (s)':<10} | {'Estado'}")
print("-" * 65)

for i in range(1, 31):
    base = os.path.dirname(os.path.abspath(__file__))
    carpeta_datos = os.path.join(base, "DatosProyecto")
    archivo_dzn = os.path.join(carpeta_datos, f"MinPol{i}.dzn")
    modelo = os.path.join(base, "Proyecto.mzn")

    esp = esperados[i - 1]
    
    # Normalizar nombres si el archivo usa 'c =' o 'maxM ='
    with open(archivo_dzn, "r", encoding="utf-8") as f:
        contenido = f.read()
    
    contenido_norm = re.sub(r'\bc\s*=', 'costo =', contenido, flags=re.IGNORECASE)
    contenido_norm = re.sub(r'\bmaxM\s*=', 'MaxMovs =', contenido_norm, flags=re.IGNORECASE)
    
    archivo_temp = "temp_prueba.dzn"
    with open(archivo_temp, "w", encoding="utf-8") as f:
        f.write(contenido_norm)

    inicio = time.time()
    res = subprocess.run(
        [ruta_minizinc, "--solver", solver, modelo, archivo_temp],
        capture_output=True, text=True
    )
    duracion = time.time() - inicio

    coincidencias = re.findall(r"Polarizacion final:\s*([0-9.]+)", res.stdout)
    
    if coincidencias:
        obt = float(coincidencias[-1])
        ok = "OK" if abs(obt - esp) <= 0.002 else "DIFERENTE"
        print(f"MinPol{i:<9} | {esp:<10.3f} | {obt:<10.4f} | {duracion:<10.3f} | {ok}")
    else:
        print(f"MinPol{i:<9} | {esp:<10.3f} | {'ERROR':<10} | {duracion:<10.3f} | {res.stderr.strip()[:40]}")

if os.path.exists("temp_prueba.dzn"):
    os.remove("temp_prueba.dzn")