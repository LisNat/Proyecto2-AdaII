% Proyecto de curso de ADA - II:
% El Problema de Minimizar la Polarización presente
% en una Población (MinPol)
%
% Profesor Jesus Alexander Aranda
% Liseth Natalia Rivera - 2223510
% Juan Diego Cárdenas Mejía - 2416437
% Juan David López Vanegas - 2243077
% Luis Carlos Lucero Anaguano - 2027560

% Importaciones
include "globals.mzn";

% --- 1. Parametros de entrada ---
int: n; % Total de personas en sociedad
int: m; % Número de opiniones posibles
array [1..m] of int: p; % Número de personas con opinion inicial i
array [1..m] of 0.0..1.0: v; % Valor real de la opinión i
array [1..m] of float: ce; % Costo adicional de mover a persona a opinión vacía
array[1..m, 1..m] of float: costo; % Costo de mover persona de opinión i a opinión j
float: ct; % Máximo costo permitido
int: MaxMovs; % Número máximo de movimientos permitidos

% --- 1.1 Constantes derivadas ---
int: r = (n + 1) div 2; % Posición de la persona del medio (mediana inferior)

% --- 2. Validacion de parametros ---
constraint assert(n >= 1,
    "Error de entrada: el numero de personas en sociedad debe ser al menos 1.");
constraint assert(m >= 1,
    "Error de entrada: el numero de opiniones debe ser al menos 1.");
constraint assert(sum(p) == n,
    "Error de entrada: Todas las personas deben tener una opinión inicial.");
constraint assert(forall(c in ce)(c >= 0.0),
    "Error de entrada: Todos los costo extras deben ser mayor o igual a 0.");
constraint assert(forall(c in costo)(c >= 0.0),
    "Error de entrada: Todos los costo deben ser mayor o igual a 0.");
constraint assert(forall(i in 1..m)(costo[i, i] == 0.0),
    "Error de entrada: El costo de mover de la misma opinión debe siempre ser 0.");
constraint assert(ct >= 0.0,
    "Error de entrada: El costo máximo permitido debe ser al menos 0.");
constraint assert(MaxMovs >= 0,
    "Error de entrada: el numero máximo de movimientos debe ser al menos 0.");
constraint assert(forall(i in 1..m-1)(v[i] <= v[i+1]),
    "Error de entrada: los valores de opinion v deben estar ordenados de menor a mayor.");

% --- 3. Variables de decision y dominios ---
array[1..m, 1..m] of var 0..n: x; % Personas a trasladar de opinión i a j

% --- 3.1 Variables derivadas ---
array[1..m] of var 0..n: q; % Personas en opinión i en la distribución final
var 0.0..ct: CostoTotal; % Costo total de la estrategia de todos los movimientos
array[0..m] of var 0..n: S; % Variable acumulativa de q
array[1..m] of var bool: y; % Variable booleana auxiliar para cálculo de mediana
array[1..m, 1..m] of var 0..n: w; % Linealización entera: w[i,k] = q[i] * y[k]
var 0.0..int2float(n): pol; %Función objetivo 
var float: median; % Opinión mediana de la población

% Definición de la nueva distribución q
constraint forall(j in 1..m)(
  q[j] = p[j] - sum(k in 1..m where k != j)(x[j,k]) + sum(i in 1..m where i != j)(x[i,j])
);

% Definición de costo total
constraint CostoTotal = sum(i in 1..m, j in 1..m where i != j)(
  int2float(x[i,j]) * costo[i,j] * (1.0 + (int2float(p[i]) / int2float(n)))
) + sum(i in 1..m, j in 1..m where i != j /\ p[j] == 0)(
  ce[j] * int2float(x[i,j])
);

% Definición iterativa de S
constraint S[0] = 0;
constraint forall(i in 1..m)(S[i] = S[i-1] + q[i]);

% Unicidad de opinión de la persona r
constraint sum(i in 1..m)(bool2int(y[i])) = 1;

% Restricciones de borde Big-M
constraint forall(i in 1..m)(
  S[i] >= r - n * (1 - bool2int(y[i])) /\
  S[i-1] <= r - 1 + n * (1 - bool2int(y[i]))
);

% Valor de la mediana
constraint median = sum(i in 1..m)(v[i] * int2float(bool2int(y[i])));


% --- 3.2 Variables de linealización y Función objetivo ---

% Restricciones de linealización
constraint forall(i in 1..m, k in 1..m)(
  w[i,k] <= n * bool2int(y[k]) /\
  w[i,k] <= q[i] /\
  w[i,k] >= q[i] - n * (1 - bool2int(y[k]))
);

% Valor de la función objetivo linealizada
constraint pol = sum(i in 1..m, k in 1..m)(abs(v[i] - v[k]) * int2float(w[i,k]));

% --- 4. Restricciones principales ---

% No es posible mover más personas desde i que la población inicial de opinión i
constraint forall(i in 1..m)(
  sum(j in 1..m)(x[i,j]) <= p[i]
);

% El costo total de la solución no puede sobrepasar el presupuesto máximo
constraint CostoTotal <= ct;

% Número máximo de movimientos
constraint sum(i in 1..m, j in 1..m where i != j)(x[i,j] * abs(j - i)) <= MaxMovs;

% --- 4.1 Restricciones redundantes ---

% Relevancia de movimientos
constraint forall(i in 1..m)(x[i,i] = 0);

% Minimización de movimientos redundantes
constraint forall(i in 1..m-1, j in i+1..m)(
  x[i,j] = 0 \/ x[j,i] = 0
);
% --- 5. Estrategia de solución ---
solve :: seq_search([
  bool_search(y, input_order, indomain_max, complete),
  int_search(x, first_fail, indomain_min, complete)
]) minimize pol;

% --- 6. Salida ---
output [
  "=== RESULTADOS MINPOL ===\n",
  "Polarizacion final: ", show_float(0, 4, pol), "\n",
  "Mediana final:      ", show_float(0, 4, median), "\n",
  "Costo total:        ", show_float(0, 2, CostoTotal), " / ", show_float(0, 2, ct), "\n",
  "Movimientos usados: ", show(sum(i in 1..m, j in 1..m where i != j)(x[i,j] * abs(j - i))), " / ", show(MaxMovs), "\n\n",
  "--- Distribucion final (q) ---\n"
] ++
[
  "Opinion " ++ show(i) ++ " (v=" ++ show_float(0, 2, v[i]) ++ "): " ++
  show(p[i]) ++ " -> " ++ show(q[i]) ++ "\n"
  | i in 1..m
] ++
[
  "\n--- Movimientos realizados (x[i,j] > 0) ---\n"
] ++
[
  if fix(x[i,j]) > 0 then
    "  De opinion " ++ show(i) ++ " a " ++ show(j) ++ ": " ++ show(x[i,j]) ++ " personas\n"
  else
    ""
  endif
  | i in 1..m, j in 1..m
] ++
[
  if sum(i in 1..m, j in 1..m)(fix(x[i,j])) == 0 then
    "  (Ningun movimiento realizado)\n"
  else
    ""
  endif
] ++
[
  "\n--- Verificacion de restricciones ---\n",
  "  Poblacion conservada (sum(q) == n): ",
    if sum(i in 1..m)(fix(q[i])) == n then "[OK] (" ++ show(sum(i in 1..m)(fix(q[i]))) ++ " == " ++ show(n) ++ ")\n" else "[FALLA]\n" endif,
  "  Disponibilidad por opinion (sum x[i,j] <= p[i]): ",
    if forall(i in 1..m)(sum(j in 1..m)(fix(x[i,j])) <= p[i]) then "[OK]\n" else "[FALLA]\n" endif,
  "  Presupuesto (CostoTotal <= ct): ",
    if fix(CostoTotal) <= ct + 1e-6 then "[OK] (" ++ show_float(0, 2, CostoTotal) ++ " <= " ++ show_float(0, 2, ct) ++ ")\n" else "[FALLA]\n" endif,
  "  Limite de movimientos (<= MaxMovs): ",
    if sum(i in 1..m, j in 1..m where i != j)(fix(x[i,j]) * abs(j - i)) <= MaxMovs then
      "[OK] (" ++ show(sum(i in 1..m, j in 1..m where i != j)(fix(x[i,j]) * abs(j - i))) ++ " <= " ++ show(MaxMovs) ++ ")\n"
    else
      "[FALLA]\n"
    endif
];