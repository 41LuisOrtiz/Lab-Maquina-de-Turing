# Casos de prueba

| # | Máquina | Entrada | Esperado | Obtenido |
|---|---|---|---|---|
| 1 | M1 | `01` | Acepta | Acepta |
| 2 | M1 | `0011` | Acepta | Acepta |
| 3 | M1 | `000111` | Acepta | Acepta |
| 4 | M1 | vacía | Rechaza | Rechaza |
| 5 | M1 | `001` | Rechaza | Rechaza |
| 6 | M1 | `10` | Rechaza | Rechaza |
| 7 | M2 | `abba` / `aba` | Acepta | Acepta |
| 8 | M2 | `ab` | Rechaza | Rechaza |
| 9 | M2 | vacía | Acepta | Acepta |
| 10 | M1′ | `0011` | Acepta y menos pasos | Acepta y menos pasos |
| 11 | M1 vs M1′ | n = 1…100 | Mismo veredicto | Mismo veredicto |

# Nota conceptual

Una máquina de Turing no determinista puede elegir entre varias transiciones en cada configuración. Una ejecución constituye una rama de cómputo y se acepta si alguna rama alcanza un estado de aceptación. Esta idea permite modelar la verificabilidad de NP: en tiempo polinómico no determinista se pueden explorar certificados o ramas, mientras que P corresponde a soluciones deterministas polinomiales. Aquí no se implementa una máquina no determinista.
