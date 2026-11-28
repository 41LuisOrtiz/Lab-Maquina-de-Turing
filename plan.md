# Plan de implementación — Laboratorio de máquinas de Turing

> **Instrucciones para el agente:** lee primero `primer_avance.md` (especificación completa). Este plan define el orden de trabajo. Ejecuta **una fase a la vez**, verifica sus criterios de aceptación y espera confirmación antes de pasar a la siguiente. Si algo de la especificación es ambiguo, pregunta antes de asumir.

## Contexto

Simulador didáctico de máquinas de Turing en **Python 3**, con interfaz de consola y GUI en **Tkinter**, sin dependencias externas (solo `pytest` opcional para pruebas). Debe distinguir tres resultados: **acepta**, **rechaza** e **interrumpida** (límite `max_steps`). Incluye una variante de **2 cintas** para mostrar la mejora de O(n²) a O(n) en 0ⁿ1ⁿ.

## Restricciones

- Solo biblioteca estándar de Python (Tkinter incluido).
- Las máquinas se definen en JSON; agregar una máquina no debe requerir tocar código.
- Si no existe transición definida, la máquina **rechaza**.
- Si se alcanza `max_steps`, el resultado es **interrumpida**.
- Cada paso guarda una configuración (estado, cinta, posición del cabezal, número de paso) en una traza exportable.

## Estructura objetivo

```text
turing_lab/
├── core/
│   ├── tape.py          # Cinta infinita (dict disperso) + cabezal + blanco
│   ├── machine.py       # TuringMachine, Transition (7-tupla)
│   ├── simulator.py     # step(), run(max_steps), resultado de 3 tipos
│   └── multitape.py     # Variante de 2 cintas
├── machines/            # anbn.json, palindromes.json, binary_inc.json, loop.json
├── ui/
│   ├── cli.py
│   └── gui.py
├── analysis/
│   └── metrics.py
├── tests/
└── docs/
```

---

## Fase 1 — Núcleo de la máquina estándar

**Tareas**
- [ ] Crear la estructura de carpetas y archivos vacíos con `__init__.py`.
- [ ] `core/tape.py`: cinta infinita con `dict` disperso, símbolo blanco, cabezal, lectura/escritura y movimiento (L/R/S).
- [ ] `core/machine.py`: clases `Transition` y `TuringMachine` (estados, alfabetos, blanco, inicial, aceptación, rechazo, función de transición).
- [ ] `core/simulator.py`: `step()` y `run(max_steps)`; resultado en 3 tipos (acepta / rechaza / interrumpida); traza de configuraciones por paso.

**Criterios de aceptación**
- Una máquina trivial hecha a mano acepta, rechaza e interrumpe correctamente.
- La falta de transición produce rechazo.
- La traza contiene estado, cinta, posición del cabezal y número de paso en cada paso.

## Fase 2 — Carga desde JSON y máquinas base

**Tareas**
- [ ] Loader JSON con campos `states`, `input_alphabet`, `tape_alphabet`, `blank`, `start`, `accept`, `reject`, `transitions` (`[estado, lee, estado_nuevo, escribe, L/R/S]`).
- [ ] Validación del JSON (estados y símbolos existentes, movimientos válidos) con mensajes de error claros.
- [ ] `machines/anbn.json` (M1: 0ⁿ1ⁿ, n ≥ 1): marca 0→X, busca el primer 1→Y, regresa y repite.
- [ ] `machines/palindromes.json` (M2: palíndromos sobre {a,b}).
- [ ] `machines/binary_inc.json` y `machines/loop.json` (este último para demostrar `interrumpida`).

**Criterios de aceptación**
- Las cuatro máquinas cargan sin tocar código Python.
- `loop.json` termina con resultado `interrumpida` al alcanzar `max_steps`.

## Fase 3 — Pruebas de las máquinas M1 y M2

**Tareas**
- [ ] Implementar en `tests/` los casos 1–9 de la tabla siguiente.

| #  | Máquina | Entrada       | Esperado                   |
| -- | ------- | ------------- | -------------------------- |
| 1  | M1      | `01`          | Acepta                     |
| 2  | M1      | `0011`        | Acepta                     |
| 3  | M1      | `000111`      | Acepta                     |
| 4  | M1      | (vacía)       | Rechaza (límite n ≥ 1)     |
| 5  | M1      | `001`         | Rechaza                    |
| 6  | M1      | `10`          | Rechaza                    |
| 7  | M2      | `abba`, `aba` | Acepta                     |
| 8  | M2      | `ab`          | Rechaza                    |
| 9  | M2      | (vacía)       | Acepta (límite)            |

**Criterios de aceptación**
- Todos los tests pasan.
- Hay un test adicional que verifica el resultado `interrumpida` con `loop.json`.

## Fase 4 — Variante de 2 cintas

**Tareas**
- [ ] `core/multitape.py`: máquina de 2 cintas con función de transición sobre pares de símbolos y movimientos independientes por cinta.
- [ ] Definición de M1′ (0ⁿ1ⁿ en 2 cintas): copia los 0 a la cinta 2 y compara con los 1. Debe correr en O(n) pasos.
- [ ] Tests para los casos 10 y 11:
  - 10: M1′ con `0011` acepta, con menos pasos que M1.
  - 11: para n = 1…100, M1 y M1′ dan el mismo veredicto.

**Criterios de aceptación**
- Los casos 10 y 11 pasan.
- El número de pasos de M1′ crece de forma lineal y el de M1 de forma cuadrática (verificable en la Fase 5).

## Fase 5 — Métricas y análisis empírico

**Tareas**
- [ ] `analysis/metrics.py`: contar pasos y celdas usadas por ejecución.
- [ ] Exportar resultados a CSV (entrada, n, máquina, pasos, celdas, veredicto).
- [ ] Script que corra M1 y M1′ para n = 1…100 y genere el CSV comparativo.
- [ ] Exportación de la traza de una ejecución (CSV o JSON).

**Criterios de aceptación**
- El CSV muestra la diferencia de crecimiento entre M1 (≈ n²) y M1′ (≈ n).
- La traza exportada se puede abrir y revisar paso a paso.

## Fase 6 — Interfaces

**Tareas**
- [ ] `ui/cli.py`: cargar máquina, ingresar cadena, ejecutar, mostrar la traza y el resultado; opción para `max_steps`.
- [ ] `ui/gui.py` (Tkinter): cinta animada, estado actual, botones **Paso / Ejecutar / Reiniciar**, selector de máquina y campo de entrada.

**Criterios de aceptación**
- Desde la CLI se ejecuta cualquier máquina de `machines/` de punta a punta.
- La GUI permite avanzar paso a paso y muestra aceptación, rechazo o interrupción.

## Fase 7 — Documentación y cierre

**Tareas**
- [ ] `docs/`: guía de instalación y uso, y diagramas de las máquinas.
- [ ] Tabla de casos de prueba con columnas **Esperado** y **Obtenido** rellenadas con los resultados reales.
- [ ] Nota conceptual sobre la MT no determinista y su relación con NP (solo explicación, sin implementar).
- [ ] Revisión final: correr toda la suite de tests y confirmar que no hay dependencias externas.

**Criterios de aceptación**
- Un tercero puede instalar y ejecutar el proyecto siguiendo solo la guía.
- Todos los casos de prueba tienen resultado obtenido documentado.

---

## Reglas de trabajo para el agente

1. Una fase a la vez; al terminar, resume qué hiciste y qué verificaste.
2. Escribe los tests junto con el código, no al final.
3. No agregues dependencias externas sin preguntar.
4. No modifiques `primer_avance.md`; si detectas un error en la especificación, repórtalo.
