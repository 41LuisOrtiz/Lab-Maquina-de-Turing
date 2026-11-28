# Guia de uso

## Requisitos

- Python 3
- Tkinter (incluido normalmente con Python)
- No se requieren paquetes externos

## Ejecutar pruebas

```powershell
python -m unittest discover -s tests -v
```

## Interfaz de consola

Ejemplo:

```powershell
python ui/cli.py anbn.json 0011 --max-steps 10000 --trace
```

También puede ejecutarse sin argumentos:

```powershell
python ui/cli.py
```

## Interfaz grafica

```powershell
python ui/gui.py
```

Seleccione una máquina, escriba la cadena y use Paso, Ejecutar o Reiniciar.

## Exportar métricas

```powershell
python -c "from analysis.metrics import run_comparison; run_comparison('analysis/comparacion.csv', 100)"
```
