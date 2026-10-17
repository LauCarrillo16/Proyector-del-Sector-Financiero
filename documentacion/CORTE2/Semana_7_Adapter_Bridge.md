# Semana 7 — Patrones ADAPTER y BRIDGE

## 1. Patrón ADAPTER

### ¿Qué es?

Es un patrón **estructural** que convierte la interfaz de una clase en otra que
el cliente espera. Permite que **sistemas con interfaces incompatibles
trabajen juntos**.

**¿Por qué en un banco?** Para evaluar créditos el banco necesita el
historial crediticio del cliente, que vive en un **buró de crédito externo**.
Ese sistema responde un formato legado incompatible (`SCORE|PAGOS|DEUDA|COMENTARIO`).
El Adapter lo traduce a la interfaz interna del core, sin que el resto del
sistema sepa detalles del proveedor externo.

### ¿Dónde está en el código?

Archivo: **`adapter.py`**

| Pieza del patrón | Código |
|---|---|
| Target (interfaz del core) | `ProveedorScoring` |
| Adaptee (sistema legado) | `SistemaExternoBuro` |
| Adapter principal | `AdaptadorBuroCredito` |
| Adapter alterno (offline) | `AdaptadorScoreInterno` |
| Selector | `obtener_proveedor()` |

### Código clave

```python
class ProveedorScoring:                      # interfaz que el core SI entiende
    def consultar(self, cliente): ...        # -> {score, nivel, deuda_total, fuente}

class AdaptadorBuroCredito(ProveedorScoring):  # ADAPTER: traduce el legado
    def consultar(self, cliente):
        crudo = self._externo.fetch_reporte(cliente["identificacion"])  # "680|11|1500.00|..."
        score, _, deuda, _ = crudo.split("|")
        return {"score": int(score), "nivel": clasificar(score), "deuda_total": float(deuda), ...}
```

### ¿Cómo funciona en el sistema?

- Al evaluar un **préstamo** (Fachada de la semana 9) y al abrir un
  **reporte crediticio** (Proxy de la semana 10) se consulta el scoring.
- `obtener_proveedor()` prueba el buro externo; si 'cae', el sistema sigue
  funcionando con el score interno (resiliencia).
- Si mañana el banco cambia de buró o agrega otro proveedor, solo se crea un
  nuevo Adapter: el resto del código no cambia.

---

## 2. Patrón BRIDGE

### ¿Qué es?

Es un patrón **estructural** que separa una **abstracción** de su
**implementación** para que ambas evolucionen de forma independiente y se
unan por composición, evitando la explosión de clases.

**¿Por qué en un banco?** Los reportes (cuentas, transacciones, cartera) se
pueden presentar en varios formatos (HTML, CSV, Texto). Con herencia habría
3×3 = **9 clases**; con Bridge hay 3 + 3 y cualquier combinación se une al
vuelo.

### ¿Dónde está en el código?

Archivo: **`bridge.py`**

| Pieza del patrón | Código |
|---|---|
| Abstracción | `Reporte` (posee un `FormatoSalida`) |
| Refinamientos (qué datos) | `ReporteCuentas`, `ReporteTransacciones`, `ReporteCartera` |
| Implementador (cómo pintar) | `FormatoSalida` |
| Implementaciones concretas | `FormatoHTML`, `FormatoCSV`, `FormatoTexto` |
| Ensamblado | `obtener_reporte(tipo, formato)` |

### Código clave

```python
class Reporte:                       # ABSTRACCION
    def __init__(self, formato):
        self.formato = formato       # <- el puente
    def generar(self):
        return self.formato.renderizar(self.titulo, self.encabezados(), self.filas())

reporte = obtener_reporte("CARTERA", "CSV")   # combinacion elegida en Runtime
print(reporte.generar())
```

### ¿Cómo funciona en el sistema?

- Nueva página **Reportes** (`/reportes`): el usuario elige *tipo* y
  *formato*; el Bridge combina ambas dimensiones en ejecución.
- Agregar un reporte nuevo (ej. comisiones) o un formato nuevo (ej. PDF)
  solo significa añadir una clase de una de las dos jerarquías.

---

## 3. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Adapter: scoring de créditos / Bridge: reportes |
| Arquitectura mantenible | Los sistemas externos y los formatos quedan aislados tras sus interfaces |
| Documentación UML | Diagrama de clases en `documentacion/` |
