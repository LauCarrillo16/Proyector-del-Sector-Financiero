# Semana 12 — Patrones de Comportamiento (introducción)

## 1. ¿Qué son los patrones de comportamiento?

Mientras los patrones **creacionales** (semanas 1-4) resuelven CÓMO se crean
los objetos y los **estructurales** (semanas 7-10) resuelven CÓMO se
componen las clases, los patrones de **comportamiento** resuelven CÓMO los
objetos se COMUNICAN y reparten responsabilidades en tiempo de ejecución:

- quién reacciona cuando ocurre algo (Observer),
- quién coordina a quién (Mediator),
- cómo recorrer una colección sin conocer su estructura (Iterator),
- cómo guardar y restaurar estados (Memento),
- cómo cambiar el comportamiento según el estado interno (State),
- cómo aplicar operaciones sobre una estructura sin acoplarlas a sus clases
  (Visitor),
- cómo encapsular una petición como objeto reversible (Command),
- cómo intercambiar algoritmos de un mismo propósito (Strategy) y
- cómo fijar el esqueleto de un proceso dejando pasos personalizables
  (Template Method).

## 2. ¿Por qué en un banco?

Un core bancario es el escenario ideal para esta familia, porque sus
problemas reales son de **comunicación y comportamiento**:

| Problema real del negocio | Patrón que lo resuelve (semana) |
|---|---|
| Recorrer el árbol de cartera del cliente | Iterator (13) |
| Coordinar fraude + saldos + registro + eventos en una transacción | Mediator (13) |
| Revertir una operación errónea sin romper el encapsulamiento | Memento (13) |
| Notificar a muchos actores (auditoría, AML, fraude) de un mismo evento | Observer (14) |
| Una cuenta cambia de comportamiento según su estado (ACTIVA, BLOQUEADA...) | State (14) |
| Calcular impuestos/riesgo/informes sobre la misma estructura sin tocarla | Visitor (14) |
| Encolar operaciones en lote y poder deshacerlas | Command (15) |
| Tasa de crédito distinta según el perfil del cliente | Strategy (15) |
| El cierre diario siempre sigue la misma secuencia de pasos | Template Method (15) |

## 3. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Los 9 patrones de comportamiento operan sobre los módulos ya construidos (cuentas, transacciones, préstamos, cartera) |
| Progresión del sistema | Con las semanas 13-15 el proyecto reúne **20 patrones GoF**: 4 creacionales, 7 estructurales y 9 de comportamiento |
| Documentación | Cada patrón se documenta semana por semana con su ubicación exacta en el código |
