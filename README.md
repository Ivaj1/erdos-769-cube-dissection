# Erdős #769 · Disecciones de un hipercubo

**Dimensión 3 · Demostración asistida por ordenador para revisión.** El trabajo acumulado propone $c(3)=48$ para las disecciones en cubos homotéticos del enunciado de Erdős. Se excluyen 47 piezas con cualquier número de longitudes reales. Las construcciones conocidas de 48 a 54 y la subdivisión en ocho cubren todos los recuentos superiores.

[Índice global, dependencias y reproducción](SOLUTION.md) · [Artículo final en inglés](ten-plus/output/pdf/E769-antipodal.pdf) · [Cálculo desde diez tamaños](ten-plus/README.md) · [Comprobaciones adicionales y alcance](ten-plus/independent-audit/README.md)

La geometría se demuestra por escrito y las enumeraciones usan aritmética entera. El trabajo recibió asistencia de OpenAI Codex. No se afirma arbitraje humano ni formalización integral. La tasa asintótica en la dimensión es una cuestión distinta.

## Nota inicial y corrección de rango

Las limitaciones que siguen corresponden a la nota inicial y a la etapa de tres tamaños. El índice global explica cómo se tratan los casos posteriores.

**Ivaj · 27 de diciembre de 2026** · [Preprint en PDF](Erdos-769-Ivaj.pdf) · [Texto y referencias](informe.txt)

**Actualización del 28 de diciembre** · [Clasificación con hasta tres longitudes](three-sizes/README.md) · [PDF](three-sizes/output/pdf/E769-three-sizes.pdf) · [Verificación por una implementación independiente](three-sizes/independent/README.md). En dimensión 3, hasta 47 piezas inclusive, se obtienen 40 perfiles primitivos y 15 totales. No aparece 47. La prueba geométrica está escrita y los cálculos finitos incluyen Lean con evaluación nativa. El [dictamen b59afa](https://erdosproblemaday.com/submission/b59afa) se limita a las dos cotas inferiores. La segunda lectura comunicó también los mismos totales restringidos mediante una búsqueda propia.

**Corrección del §5, página 6.** Agradecemos a los revisores el contraejemplo. Retiramos la afirmación de rango pleno para los recuentos en rectas. En el cubo de lado 6 con 84 piezas, los únicos tipos de recta son (1,1,1) y (1,0,3). Su rango es dos. El camino (2,0,0) cambia de recta. El rango pleno se demuestra para el conjunto de todos los caminos dirigidos completos en los grafos de coordenadas. El argumento de Dehn justifica por separado el paso de longitudes reales a una escala entera.

La [nota corregida, páginas 7–10](three-sizes/output/pdf/E769-three-sizes.pdf) incluye otra enumeración que usa sólo rectas y cubre los rangos deficientes. Exactamente tres perfiles admiten alguna colocación deficiente, uno con 36 piezas y dos con 43. Los tres admiten también colocaciones de rango pleno. Véanse las [tres vías de comprobación, los testigos y los límites de Lean](rank-correction/README.md) y las [versiones anteriores, sustituidas por esta corrección](rank-correction/previous/).

Sea $c(d)$ el umbral a partir del cual todo número de piezas es posible al dividir el cubo unidad en hipercubos paralelos a los ejes de lados positivos. Se admiten lados reales. Véase la [formulación precisa](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/769.lean).

| Alcance | Resultado propuesto | Evidencia |
| --- | --- | --- |
| $d\ge 3$ | $c(d)\ge \lceil 3^d/18\rceil$ | Demostración escrita, páginas 2–4, independiente del código |
| Dimensión 3 | Una disección de 47 piezas requiere al menos cuatro longitudes distintas | Reducción racional y enumeración exacta, páginas 5–6 |
| Dimensión 4 | 51 piezas son imposibles, por tanto $c(4)\ge 52$ | Lema modular, desigualdades y descarte finito, páginas 7–9 |

La primera cota procede de una condición geométrica. Si algún lado no es de la forma $2^{-j}$ para un entero no negativo, hacen falta al menos $3^d/18$ piezas. En caso contrario el volumen impone un único residuo módulo $2^d-1$. El argumento deja abierta la tasa de crecimiento de $c(d)$ y no establece la imposibilidad de 47 piezas sin restricción de longitudes.

## Antecedentes y atribución

Las cotas superiores **ya conocidas** son $c(3)\le48$ y $c(4)\le689$. Para la primera véanse [Prather, §4](https://arxiv.org/pdf/1910.06206), [Connor y Marmorino](https://doi.org/10.1007/s00022-018-0424-4) y la [nota de Hickerson](https://oeis.org/A014544/a014544.txt). Las fuentes discrepan sobre si existe prueba de la exclusión general de 47. Para la segunda, [Josepho](https://github.com/josepho-erdos/erdos-769-c4/blob/main/WRITEUP.md) atribuye su trabajo a Claude Opus 5.5. Se incluyen sus datos geométricos recodificados para comprobar la cobertura. La exclusión de 51 utiliza la [desigualdad plana de Cinna Davis y OpenAI Codex](https://itsdavis.com/solved-conjectures/docs/research-results/erdos-769-cube-dissection/nearest-integer/).

La investigación, redacción, implementación y revisión recibieron asistencia de IA. Es un resultado parcial sin arbitraje humano ni reivindicación de prioridad. La versión inicial carecía de formalización en Lean. Los registros de la carpeta raíz proceden del cálculo original. Para esta corrección se repitieron los cálculos tridimensionales de hasta tres tamaños y se reprodujo el registro de Lean 4.9.0. Los argumentos de las dos cotas generales permanecen iguales.

## Repetición sin red

Se requieren Python 3.9 o posterior y un compilador C++17. Desde una carpeta
nueva con el contenido descomprimido, se ejecutan estos comandos.

```sh
sha256sum -c SHA256SUMS
g++ -O2 -Wall -std=c++17 perfiles.cpp -o perfiles
./perfiles > perfiles.txt
python3 -I verificar.py > salida.local
diff -u salida.txt salida.local
```

En salida.txt se guarda el registro de referencia. Los archivos perfiles.txt
y salida.txt pueden regenerarse sin descargar nada. Mantén activas las
aserciones de Python. El verificador rechaza la opción -O. No hay
paralelización, semillas probabilísticas ni aritmética flotante en la prueba
computacional. Las comparaciones radicales de la exclusión usan enteros.
El autocontrol con isqrt es sólo una comprobación adicional de ejemplos.

## Alcance e instrucciones para auditoría

- La prueba general está en las páginas 2 a 4 de la nota. La desigualdad es
  para todo d ≥ 3. Los ejemplos numéricos de 8 a 200 sólo comprueban las
  constantes y no se usan como inducción. El paso al umbral usa dos enteros
  consecutivos y el margen 101/100 en la estimación de las piezas activas.
- Para 3D, perfiles.cpp enumera 1522 filas posibles y 16 candidatas a fila
  corta para tres tamaños. Para dos tamaños la tercera entrada se fija en
  cero. La primera fila corta procede de una recta y se completa a una base
  con caminos dirigidos que pueden cambiar de recta. Para tres tamaños
  el producto vectorial de dos diferencias tiene coordenadas en valor
  absoluto ≤ 720, 270 y 48. El producto por la fila corta da Q ≤ 2160 antes
  de reducir. Los enteros de 64 bits son holgados. La escala primitiva es
  la del máximo común divisor de las longitudes. El lado exterior también es
  suma de longitudes y por tanto divisible por ese divisor.
- Cada línea de perfiles.txt posterior a la cabecera representa un recuento k,
  un lado Q y hasta tres parejas de multiplicidad y longitud. El programa
  permite perfiles de volumen correcto que no tienen por qué encajar.
  Para un lado umbral s, cualquier intervalo semiabierto de longitud ≥ s
  contiene un punto de la red de paso s. Se toma un desplazamiento que deja
  exactamente floor(Q/s) puntos por eje del recinto. Esto justifica el filtro
  de empaquetamiento en todas las dimensiones que usa el programa.
  La condición de proyección para el segundo tamaño usa la cota más débil
  (47-i)b² ≥ Q² cuando a no divide Q. La suma de áreas proyectadas es al
  menos 2Q² porque una línea completa usa dos o más cubos propios. Dos
  longitudes mayores con suma > Q no caben juntas.
- En verificar.py, feasible enumera perfiles de sección y aplica la
  envolvente convexa por cadenas monótonas con productos cruzados enteros.
  Las coordenadas de las caras son enteras a la escala primitiva por el
  argumento de Dehn y las sumas parciales en rectas. La función plane recorre todos los cuadrados
  posibles en la columna más a la izquierda entre las de altura mínima.
  Un candidato no puede extenderse más a la izquierda ni cubrir una
  columna ya más alta. No se restringe la disección a cortes completos.
  La función compatible mantiene los inicios en las s-1 capas anteriores
  para cada lado s. La entrada a una capa es la diferencia entre el
  perfil pedido y los cubos aún activos. Se permite que las posiciones
  horizontales cambien entre secciones. Eso relaja las condiciones
  necesarias y nunca rechaza un ejemplo real. 426 perfiles pasan el primer
  programa, 87 sobreviven a proyecciones y 37 al apilado. Para 47 quedan
  cuatro perfiles antes del apilado y ninguno después.
- three verifica las siete bases y las realizaciones de todos los números
  de la lista restringida. Para 47 con cuatro o más tamaños no se extrae
  ninguna conclusión de imposibilidad. El caso 54 con cuatro tamaños sirve
  como control positivo adicional del apilado.
- Para 4D, arithmetic y dyadic verifican las partes finitas de las páginas
  8 y 9. El rótulo histórico «K <= 51» indica el límite del parámetro de la función. La llamada usa exactamente K = 51. El presupuesto depende de K módulo 15 y no se excluyen todos los números menores. En dyadic, n es una cota de presupuesto y puede ser mayor que la
  cantidad real de piezas. Si el resto ocupa volumen positivo, necesita al
  menos 16 piezas por la desigualdad modular. Eliminar todas las ternas
  con los presupuestos relajados es suficiente para excluir 51.
- bloques4.json recodifica la geometría de Josepho, sin código de terceros.
  Cada clave da [Q,k,bloques]. Cada bloque [s,o,n] genera cubos de lado s
  en o+s*j para cada entero 0 ≤ j_i < n_i. Las celdas vacías se completan
  por unidades. La función four comprueba los 15 residuos, el recuento,
  los límites, la no superposición y la cobertura. Se exige detectar una
  pieza ausente, un duplicado y una pieza fuera del recinto.
  Fuente de los datos geométricos de Josepho, aportación de 21/12/2026
  https://erdosproblemaday.com/submission/6ag3es
  https://github.com/josepho-erdos/erdos-769-c4/blob/main/certificates/dim4_final.json

## Documento

informe.txt es el original legible de la nota, con superíndices ^{...} y
subíndices _{...}. El carácter @ indica un enlace y la barra vertical separa
el título de su URL. Para maquetar de nuevo el informe con Python se
necesitan ReportLab y las fuentes DejaVu Sans y DejaVu Serif. Se puede
definir DEJAVU_DIR para indicar la carpeta de los ficheros TTF.

```sh
python3 -I maquetar.py
```

La maquetación es opcional e independiente de los cálculos.

