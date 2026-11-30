# Semana 14 — Patrones OBSERVER, STATE y VISITOR

## 1. Patrón OBSERVER

### ¿Qué es?

Es un patrón de **comportamiento** que define una **dependencia uno-a-muchos**:
cuando el sujeto cambia de estado, **notifica automáticamente** a todos sus
observadores suscritos, sin conocerlos concretamente.

**¿Por qué en un banco?** Una misma transacción interesa a MUCHOS actores:
notificaciones, auditoría interna, recálculo de riesgo AML, control de
fraude. Acoplar la operación a cada actor haría el código rígido; con el
bus, agregar un nuevo oyente no toca la transacción.

### ¿Dónde está en el código?

Archivo: **`observer.py`**

| Pieza del patrón | Código |
|---|---|
| Sujeto (observable) | `BusEventos` (Singleton, `bus`) — `suscribir()` / `quitar()` / `publicar()` |
| Observador (base) | `Observador` con `actualizar(evento, datos)` |
| Observador 1 | `ObservadorNotificaciones` — registra cada evento en el log |
| Observador 2 | `ObservadorAuditoria` — bitácora persistente (`bitacora_auditoria`) |
| Observador 3 | `ObservadorRiesgoAML` — sube el cliente a riesgo MEDIO si opera ≥ 5000 |
| Observador 4 | `ObservadorFraude` — contador de operaciones grandes |

### Código clave

```python
class BusEventos(metaclass=SingletonMeta):
    def publicar(self, evento, datos=None):
        self._historial.appendleft(aviso)                 # historial para la vista
        for observador in self._suscripciones.get(evento, []):
            observador.actualizar(evento, aviso["datos"]) # uno-a-muchos, en caliente
```

### ¿Cómo funciona en el sistema?

- El MEDIATOR (semana 13) publica `TRANSACCION` en el bus después de cada
  operación; el cierre diario (semana 15) publica `CIERRE_DIARIO`.
- **Observador** (`/observador`): panel con los suscriptores del evento y el
  historial de los últimos 30 avisos; permite **suscribir y quitar oyentes
  en caliente** (suscripción dinámica en ejecución).
- Efecto visible: si un cliente BAJO hace una operación de 5000+, su ficha
  aparece como riesgo **MEDIO** en `/cumplimiento` sin que nadie tocara la
  transacción para eso.

---

## 2. Patrón STATE

### ¿Qué es?

Es un patrón de **comportamiento** que convierte cada **estado interno** de
un objeto en una **clase**: el comportamiento (qué se permite, hacia dónde se
puede avanzar) cambia al cambiar de objeto estado, sin cadenas de `if/else`.

**¿Por qué en un banco?** Una cuenta no siempre está igual: `ACTIVA`,
`EN_REVISION`, `BLOQUEADA` o `CERRADA`. En cada estado cambian las
operaciones admitidas y las transiciones válidas, y esas reglas no deben
duplicarse en cada pantalla.

### ¿Dónde está en el código?

Archivo: **`state.py`** (+ columna `estado_cuenta` en la tabla `cuentas`)

| Pieza del patrón | Código |
|---|---|
| Contexto | `transicionar(cuenta_id, nuevo_estado)` — valida la transición |
| Estado (interfaz) | `EstadoCuenta` — `permitir_transaccion(tipo)` / `transiciones()` |
| Estados concretos | `EstadoActiva`, `EstadoEnRevision`, `EstadoBloqueada`, `EstadoCerrada` |
| Fábrica de estados | `obtener_estado(nombre)` |

### Código clave

```python
class EstadoEnRevision(EstadoCuenta):
    def permitir_transaccion(self, tipo):
        if tipo == "DEPOSITO":
            return True, None
        return False, "Cuenta EN_REVISION: solo se permiten depositos"

    def transiciones(self):
        return ["ACTIVA", "BLOQUEADA", "CERRADA"]   # la vista solo ofrece estas
```

### ¿Cómo funciona en el sistema?

- **Cuentas** (`/cuentas`): cada fila muestra el estado y un selector con las
  transiciones que el estado actual **autoriza**; una transición inválida se
  rechaza sin tocar la base de datos (`CERRADA` es terminal).
- **Transacciones** (`/transacciones`): antes de procesar se pregunta al
  estado si la operación procede (p. ej. `BLOQUEADA` rechaza todo y
  `EN_REVISION` solo admite depósitos).

---

## 3. Patrón VISITOR

### ¿Qué es?

Es un patrón de **comportamiento** que separa una **estructura de objetos**
de las **operaciones** que se aplican sobre ella: cada operación vive en un
"visitante" y el doble despacho (`aceptar()`) dirige la llamada al método
correcto sin preguntar "¿de qué tipo eres?".

**¿Por qué en un banco?** Sobre el árbol de cartera (Composite, semana 8)
hay que correr análisis distintos — impuestos, riesgo de concentración,
informe consolidado — y agregar uno nuevo no debe obligar a modificar las
clases del árbol.

### ¿Dónde está en el código?

Archivo: **`visitor.py`** (+ método `aceptar()` en `composite.py`)

| Pieza del patrón | Código |
|---|---|
| Elemento (estructura) | `ComponenteFinanciero` con `aceptar(visitante)` (doble despacho) |
| Visitante (base) | `VisitanteFinanciero` — `visita_cuenta` / `visita_prestamo` / `visita_inversion` |
| Visitante 1 | `VisitanteImpuestos` — 0.20% sobre activos |
| Visitante 2 | `VisitanteRiesgo` — exposición ponderada (préstamos 60%, inversiones 40%, cuentas 5%) |
| Visitante 3 | `VisitanteInforme` — conteo y suma por tipo de producto |

### Código clave

```python
# composite.py (doble despacho)
def aceptar(self, visitante):
    visitante.visita_cuenta(self)        # cada clase concreta sabe a quien llamar

# banco_service.py (los 3 visitantes recorren el MISMO arbol)
for visitante in (VisitanteImpuestos(), VisitanteRiesgo(), VisitanteInforme()):
    raiz.aceptar(visitante)
```

### ¿Cómo funciona en el sistema?

- **Cartera** (`/cartera`): panel "Análisis con visitantes" muestra el
  impuesto patrimonial estimado, el nivel de riesgo con su exposición
  ponderada y el informe consolidado (cantidad y valor por tipo de producto).
- Los compuestos solo **agregan** (`visita_compuesto` propaga a los hijos);
  las hojas ejecutan su método específico.

---

## 4. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Observer: bus de eventos real / State: ciclo de vida de la cuenta / Visitor: análisis de la cartera |
| Bajo acoplamiento | Agregar un oyente o un visitante no modifica la transacción ni el Composite |
| Cumplimiento / auditoría | Bitácora `bitacora_auditoria` alimentada por el ObservadorAuditoria |
| Consistencia de reglas | Las reglas de estados viven en UNA clase por estado, no repetidas por pantalla |
