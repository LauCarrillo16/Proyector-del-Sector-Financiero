# Semana 13 — Patrones ITERATOR, MEDIATOR y MEMENTO

## 1. Patrón ITERATOR

### ¿Qué es?

Es un patrón de **comportamiento** que permite **recorrer una colección**
elemento por elemento **sin exponer su estructura interna** ni duplicar el
algoritmo de recorrido en cada consumidor.

**¿Por qué en un banco?** La cartera financiera (SEMANA 8 - Composite) es un
**árbol** con niveles variables: banco → cliente → productos (cuentas,
préstamos, inversiones). La vista necesita listarlo de principio a fin, y el
historial de transacciones necesita filtrarse y paginarse, sin que la
plantilla conozca la jerarquía ni consulte la base de datos completa.

### ¿Dónde está en el código?

Archivo: **`iterator.py`**

| Pieza del patrón | Código |
|---|---|
| Iterador (GoF) | `IteradorCartera` — `primero()` / `siguiente()` + `__iter__` / `__next__` |
| Recorrido | preorden con **pila explícita** (sin recursión) |
| Agregado | `ComponenteFinanciero` y compuestos del Composite (semana 8) |
| Iterador 2 | `IteradorTransacciones` — filtro por tipo + paginación |

### Código clave

```python
class IteradorCartera:
    def siguiente(self):
        if not self._pila:
            return None
        nivel, componente = self._pila.pop()
        for hijo in reversed(componente.hijos()):
            self._pila.append((nivel + 1, hijo))
        return (nivel, componente.nombre, componente.valor())

filas = IteradorCartera(raiz).recorrer()   # [(nivel, nombre, valor), ...]
```

### ¿Cómo funciona en el sistema?

- **Cartera** (`/cartera`): el listado del árbol sale de
  `banco_service.cartera()` -> `IteradorCartera().recorrer()`; antes salía de
  la recursión del Composite. La vista solo avanza el iterador.
- **Transacciones** (`/transacciones`): el historial se recorre con
  `IteradorTransacciones` (`?tipo=RETIRO&pagina=2` filtra y pagina sin
  recargar toda la tabla).

---

## 2. Patrón MEDIATOR

### ¿Qué es?

Es un patrón de **comportamiento** que **centraliza la comunicación** entre
objetos que de otro modo tendrían que referenciarse directamente, eliminando
la red de dependencias entre ellos (los "colegas" solo conocen al mediador).

**¿Por qué en un banco?** Procesar una transacción exige coordinar VARIOS
componentes a la vez: el detector de fraude (singleton, semana 1), el gestor
de mementos para poder deshacer, la base de datos, el registro de la
operación y el bus de eventos (semana 14). Si cada componente llamara a los
demás, el flujo sería una telaraña imposible de mantener.

### ¿Dónde está en el código?

Archivo: **`mediator.py`**

| Pieza del patrón | Código |
|---|---|
| Mediador | `MediadorBancario` (Singleton, `mediador`) |
| Colega 1 | `FraudDetector` (semana 1) — decide aprobar/bloquear |
| Colega 2 | `GestorMementos` (semana 13) — foto del saldo antes de mover dinero |
| Colega 3 | `BusEventos` (semana 14) — publica el evento `TRANSACCION` |
| Colega 4 | `Database` — saldos y registro de la operación |

### Código clave

```python
def coordinar_transaccion(self, cuenta, tipo, monto, destino, canal, cliente):
    self._mementos.guardar(cuenta)                       # 1. MEMENTO (deshacer)
    decision, motivo, _ = self._fraude.analizar(...)     # 2. FRAUDE (semana 1)
    if decision == "BLOQUEAR": ...                       #    registro + evento
    self._ajustar_saldo(cuenta, ...); ...                # 3. SALDOS
    self._registrar(...)                                 # 4. REGISTRO
    self._bus.publicar("TRANSACCION", {...})             # 5. OBSERVER (semana 14)
```

### ¿Cómo funciona en el sistema?

- **Transacciones** (`/transacciones`): `banco_service.procesar_transaccion()`
  delega TODO el flujo en el mediador; la vista y el servicio ya no coordinan
  subsistemas directamente.
- **Operaciones** (`/operaciones`, semana 15): los COMANDOS usan el mediador
  como receptor, por lo que la cola y la operación directa comparten el mismo
  core.

---

## 3. Patrón MEMENTO

### ¿Qué es?

Es un patrón de **comportamiento** que **captura y restaura el estado
interno** de un objeto **sin violar su encapsulamiento**: el memento es una
foto inmutable que solo el creador puede interpretar.

**¿Por qué en un banco?** Un error en una operación debe poder **revertirse**
con evidencia. Antes de mover un saldo se guarda una **fotografía** del
estado de la cuenta; si hay que deshacer, se restaura esa foto y la
transacción queda marcada como `REVERTIDA` (trazabilidad regulatoria).

### ¿Dónde está en el código?

Archivo: **`memento.py`**

| Pieza del patrón | Código |
|---|---|
| Memento | `MementoSaldo` — solo lectura (propiedades, sin setters) |
| Originator | `OriginadorCuenta` — `crear_memento()` / `restaurar(memento)` |
| Caretaker | `GestorMementos` (`gestor_mementos`) — pila por cuenta, máx. 5 fotos |

### Código clave

```python
class GestorMementos:
    def guardar(self, fila_cuenta):
        memento = OriginadorCuenta(fila_cuenta).crear_memento()   # el caretaker
        self._pila.setdefault(memento.numero, []).append(memento) # no mira el contenido

    def deshacer(self, numero_cuenta):
        memento = self._pila.get(numero_cuenta).pop()
        OriginadorCuenta(cuenta).restaurar(memento)               # saldo anterior + REVERTIDA
```

### ¿Cómo funciona en el sistema?

- El MEDIATOR (semana 13) guarda la foto **antes** de cada transacción.
- **Transacciones** (`/transacciones`): panel "Deshacer última operación"
  lista las cuentas con fotos disponibles; al deshacer, el saldo vuelve a su
  valor previo y la transacción cambia a `REVERTIDA`.
- Los COMANDOS (semana 15) reutilizan el mismo gestor para su "deshacer".

---

## 4. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Iterator: recorridos de cartera e historial / Mediator: núcleo de toda transacción / Memento: reversión de operaciones |
| Bajo acoplamiento | Los colegas (fraude, mementos, bus, BD) nunca se conocen entre sí |
| Auditoría / cumplimiento | El deshacer deja la transacción marcada `REVERTIDA` (no la borra) |
| Escalabilidad | El recorrido del árbol no depende de la cantidad de niveles ni de clientes |
