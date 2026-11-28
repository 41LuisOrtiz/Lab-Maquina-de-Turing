# Diagramas conceptuales

## M1 — 0^n1^n

```text
q0 --0/X,R--> q1 --1/Y,L--> q2 --X/R--> q0
 |               |             |
 _/rechaza       _/rechaza     Y/L
 q0 --Y--> qdone --Y--> qdone --_/acepta
```

## M2 — Palindromos

```text
q0 --a/X,R--> qa --hasta "_"--> qca --a/Y,L--> qback
q0 --b/X,R--> qb --hasta "_"--> qcb --b/Y,L--> qback
qback --X,R--> q0
q0 --X,R--> q0
q0 --_/acepta
```
