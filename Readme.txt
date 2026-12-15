================================================================================
PROYECTO 2 - ANÁLISIS Y DISEÑO DE ALGORITMOS II (ADA II)
El Problema de Minimizar la Polarización presente en una Población (MinPol)
================================================================================

Profesor:
- Jesús Alexander Aranda

Integrantes del grupo:
- Liseth Natalia Rivera - 2223510
- Juan Diego Cárdenas Mejía - 2416437
- Juan David López Vanegas - 2243077
- Luis Carlos Lucero Anaguano - 2027560

================================================================================
1. DESCRIPCIÓN DE ARCHIVOS Y DIRECTORIOS ENTREGADOS
================================================================================

- Readme.txt:
  Archivo con la descripción general de la estructura del proyecto y las
  instrucciones paso a paso para ejecutar tanto el modelo como la interfaz.

- Informe.pdf:
  Documento técnico que contiene la formulación matemática del modelo genérico
  (parámetros, variables, restricciones, función objetivo y linealización),
  detalles de implementación, análisis de árboles Branch and Bound, tabla de
  pruebas sobre las 30 instancias del curso y las 5 instancias propias,
  análisis estadístico, enlace al video de sustentación y conclusiones.

- Proyecto.mzn:
  Implementación en MiniZinc del modelo genérico de Programación Entera Mixta
  (MIP) linealizado para resolver el problema MinPol.

- DatosProyecto/:
  Directorio que contiene las instancias de prueba suministradas en el curso
  en formato .dzn: MinPol1.dzn a MinPol30.dzn (utilizadas para validar el
  modelo) y Prueba31.dzn (instancia de mayor tamaño, n = 1000 y m = 20).

- ProyectoGUIFuentes/:
  Directorio con el código fuente de la aplicación de escritorio desarrollada
  en Python (interfaz_minpol.py), encargada de leer entradas en formato .mpl,
  convertirlas a DatosProyecto.dzn, ejecutar MiniZinc y desplegar resultados.

- MisInstancias/:
  Directorio organizado en 5 subcarpetas (Instancia1 a Instancia5) que contienen
  las 5 instancias diseñadas por el grupo en formato .mpl junto con sus
  respectivos resultados esperados.

- ejecutar_pruebas.py:
  Script de Python que ejecuta el modelo sobre las 30 instancias del curso
  (DatosProyecto/MinPol1.dzn a MinPol30.dzn), compara la polarización obtenida
  con la esperada (tolerancia 0.002) e imprime una tabla con los tiempos.

================================================================================
2. REQUISITOS DEL SISTEMA
================================================================================

1. MiniZinc (versión 2.8.0 o superior recomendada) con soporte para los solvers
   HiGHS o COIN-BC.
   - En Windows, se espera que esté instalado en la ruta por defecto
     "C:\Program Files\MiniZinc\minizinc.exe" o agregado al PATH del sistema.
2. Python 3.8 o superior (incluye la librería estándar Tkinter; no requiere
   instalación de paquetes externos mediante pip).

================================================================================
3. INSTRUCCIONES DE EJECUCIÓN
================================================================================

--- Opción A: Ejecución mediante la Interfaz Gráfica (Recomendada) ---
1. Abra una terminal o consola en la carpeta raíz del proyecto.
2. Ejecute el comando:
   python ProyectoGUIFuentes/interfaz_minpol.py
3. En la ventana de la aplicación:
   - Puede usar el botón "Cargar archivo .mpl" para seleccionar cualquier
     instancia (por ejemplo, de la carpeta MisInstancias) o editar los datos
     directamente en el panel izquierdo siguiendo el formato de la Sección 3.1.
   - Seleccione el solver deseado en la barra superior (por defecto: highs).
   - Presione el botón "Generar DZN y Ejecutar Modelo".
4. La aplicación generará automáticamente el archivo "DatosProyecto.dzn" en la
   carpeta raíz, ejecutará el modelo "Proyecto.mzn" y mostrará en el panel
   derecho la polarización final óptima, la mediana resultante, el costo total,
   los movimientos utilizados, la distribución final (q) y el detalle de los
   traslados realizados (x[i,j]).

--- Opción B: Ejecución directa desde MiniZinc IDE o Consola ---
1. Abra MiniZinc IDE.
2. Cargue el archivo "Proyecto.mzn" y un archivo de datos ".dzn" (por ejemplo,
   "DatosProyecto/MinPol1.dzn" o el "DatosProyecto.dzn" generado por la GUI).
3. Seleccione el solver "HiGHS" o "COIN-BC" en la barra de configuración.
4. Presione "Run" para visualizar la salida óptima.