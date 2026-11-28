# Laboratorio de máquinas de Turing — Primer avance

## Introducción

El presente documento detalla la planificación y el diseño arquitectónico del proyecto "Laboratorio de máquinas de Turing", desarrollado para la asignatura de Teoría de la Computación. Este proyecto consiste en la construcción de un simulador didáctico, programado en Python 3, diseñado para observar el comportamiento de las máquinas de Turing y explorar los límites computacionales. Mediante una interfaz gráfica y de consola, la herramienta permitirá representar la cinta, los estados y las transiciones, facilitando la ejecución paso a paso de diferentes autómatas para distinguir entre la aceptación, el rechazo o la interrupción de una cadena. Además, el proyecto trasciende el modelo clásico al incorporar una variante de máquina multicinta, lo que permitirá analizar y contrastar en la práctica los conceptos de complejidad computacional y el uso de recursos.

## Objetivos

### Objetivo general

- Diseñar y desarrollar una solución computacional funcional centrada en un simulador de máquinas de Turing que aplique conceptos de computabilidad y complejidad, sustentando sus resultados mediante simulaciones, análisis de decidibilidad y la evaluación empírica de los recursos computacionales.

### Objetivos específicos

- Implementar la arquitectura base de una máquina de Turing estándar que incluya cinta infinita, estados, cabezal, símbolo blanco y función de transición, permitiendo la generación de una traza detallada de la configuración en cada paso.
- Modelar al menos tres máquinas de Turing específicas (tales como el reconocimiento del lenguaje $0^n1^n$ y palíndromos), estableciendo y validando casos de prueba tanto positivos como negativos.
- Desarrollar una variante de máquina de Turing multicinta (2 cintas) para comparar su capacidad de cómputo con la máquina estándar, demostrando empíricamente la mejora en la complejidad temporal (reducción de $O(n^2)$ a $O(n)$).

## 1. Decisiones iniciales

- **Lenguaje:** Python 3. Es rápido de prototipar, no tiene costo y permite una GUI con Tkinter, que ya viene incluido, sin dependencias externas.
- **Núcleo funcional:** un simulador de MT con cinta, estados, símbolo blanco, cabezal y función de transición. Ejecuta paso a paso y distingue **aceptación, rechazo e interrupción** por límite de pasos.
- **Variante:** MT **multicinta (2 cintas)**. Es fácil de implementar y permite mostrar la mejora de $O(n^2)$ a $O(n)$ en $0^n1^n$. La MT no determinista se explica en el informe como variante conceptual, porque conecta con NP.

## 2. Arquitectura propuesta

```text
turing_lab/
├── core/
│   ├── tape.py          Cinta infinita (dict disperso) + cabezal + blanco
│   ├── machine.py       TuringMachine, Transition (7-tupla)
│   ├── simulator.py     step(), run(max_steps), resultado de 3 tipos
│   └── multitape.py     Variante de 2 cintas
├── machines/            Definiciones en JSON
│   └── anbn.json  palindromes.json  binary_inc.json  loop.json
├── ui/
│   ├── cli.py           Consola: cargar máquina, ejecutar, traza
│   └── gui.py           Tkinter: cinta animada, botones Paso/Ejecutar/Reiniciar
├── analysis/
│   └── metrics.py       Conteo de pasos y celdas usadas, exporta CSV
├── tests/               pytest o unittest
└── docs/                Guía de instalación y uso, diagramas
```

### Formato JSON de cada máquina

Cada máquina se define con los campos `states`, `input_alphabet`, `tape_alphabet`, `blank`, `start`, `accept`, `reject` y `transitions`, donde cada transición tiene la forma `[estado, lee, estado_nuevo, escribe, L/R/S]`. Así se pueden agregar máquinas sin tocar código.

### Reglas del simulador

- Si no existe transición definida, la máquina **rechaza**.
- Si se alcanza `max_steps`, el resultado es **interrumpida**. Es la forma práctica de mostrar que no se puede decidir la parada.
- Cada paso guarda una configuración (estado, cinta, posición del cabezal, número de paso) en una traza exportable.

## 3. Máquinas a modelar

| ID  | Máquina               | Propósito                                                                  |
| --- | --------------------- | -------------------------------------------------------------------------- |
| M1  | $0^n1^n$, n ≥ 1       | Ejemplo obligatorio. Marca 0→X, busca el primer 1→Y, regresa y repite.     |
| M2  | Palíndromos sobre {a,b} | Reconocedor. Es un caso de espacio L.                                    |
| M1′ | $0^n1^n$ en 2 cintas  | Variante: copia los 0 a la cinta 2 y compara. Tiene O(n) pasos.            |

## 4. Casos de prueba

| #  | Máquina   | Entrada      | Esperado                      | Obtenido |
| -- | --------- | ------------ | ----------------------------- | -------- |
| 1  | M1        | `01`         | Acepta                        |          |
| 2  | M1        | `0011`       | Acepta                        |          |
| 3  | M1        | `000111`     | Acepta                        |          |
| 4  | M1        | (vacía)      | Rechaza (límite n ≥ 1)        |          |
| 5  | M1        | `001`        | Rechaza                       |          |
| 6  | M1        | `10`         | Rechaza                       |          |
| 7  | M2        | `abba` / `aba` | Acepta                      |          |
| 8  | M2        | `ab`         | Rechaza                       |          |
| 9  | M2        | (vacía)      | Acepta (límite)               |          |
| 10 | M1′       | `0011`       | Acepta, con menos pasos que M1 |         |
| 11 | M1 vs M1′ | n = 1…100    | Mismo veredicto en ambas      |          |

> Cada caso debe tener columnas de resultado esperado y obtenido en el informe.

## Conclusiones

- La elección de Python 3 junto con la biblioteca Tkinter asegura un prototipado eficiente y el desarrollo de una interfaz gráfica funcional, cumpliendo con la restricción técnica de no depender de servicios de pago o dependencias externas complejas.
- La incorporación de un límite de pasos (`max_steps`) en el motor del simulador constituye una solución práctica para ilustrar de forma didáctica la indecidibilidad del problema de la parada, permitiendo interrumpir la simulación y evitar ciclos infinitos.
- El diseño de la arquitectura modular, que separa el núcleo funcional de la definición de las máquinas mediante archivos en formato JSON, garantizará la escalabilidad del sistema, permitiendo agregar o modificar autómatas fácilmente sin alterar el código fuente principal.
