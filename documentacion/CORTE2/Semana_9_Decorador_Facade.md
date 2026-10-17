# Semana 9 — DECORATOR (profundización) y FACADE

## 1. DECORATOR — profundización (repaso y reglas)

La semana 8 introdujo el Decorator con los beneficios de cuenta
(`decorator.py`). Esta semana se refuerzan las **reglas del patrón**:

1. **El decorador implementa la MISMA interfaz** que el objeto envuelto
   (`ComponenteCuenta`): por eso una cuenta decorada puede seguir
   decorándose (apilamiento).
2. **Delegación**: `DecoradorBeneficio` guarda el componente
   (`self._componente`) y delega cada método antes de agregar su aporte.
3. **Orden relevante**: cada adorno transforma el resultado del anterior
   (`ConSinComisiones` recalcula el costo neutralizando la cuota base).
4. **Reconstrucción**: la cadena se reconstruye desde la BD con
   `armar_cuenta()`; el código guardado es la configuración, no la clase.

---

## 2. Patrón FACADE

### ¿Qué es?

Es un patrón **estructural** que provee una **interfaz unificada y simple**
para un subsistema complejo, reduciendo el acoplamiento del cliente con las
partes internas.

**¿Por qué en un banco?** Aprobar un crédito coordina **4 subsistemas**
distintos: KYC/AML (semana 1), buro de credito externo vía Adapter (semana
7), detección de fraude (semana 1) y el Builder de préstamos (semana 4). Sin
una fachada, cada pantalla tendría que conocerlos y ordenarlos; con la
fachada hay **una sola llamada auditable**.

### ¿Dónde está en el código?

Archivo: **`facade.py`**

| Pieza del patrón | Código |
|---|---|
| Fachada | `FachadaCredito` (`fachada_credito` en `app.py`) |
| Subsistema 1 | `servicio_cumplimiento` (KYC/AML — Singleton, semana 1) |
| Subsistema 2 | `obtener_proveedor().consultar()` (Adapter — semana 7) |
| Subsistema 3 | `detector_fraude` (Singleton, semana 1) |
| Subsistema 4 | `PrestamoBuilder` + `PrestamoDirector` (Builder, semana 4) |

### Código clave

```python
# app.py - ruta /prestamos: UNA llamada para TODO el proceso
resultado = fachada_credito.evaluar_solicitud(cliente_id, tipo, monto, plazo)
# dentro de la fachada:
#   1. KYC: rechaza NIVEL_1
#   2. Buro (Adapter): rechaza score "MALO"
#   3. Antifraude/AML: riesgo ALTO -> bloquea y alerta
#   4. Capacidad: la cuota no puede superar el 50% de los saldos del cliente
#   5. Formalizacion: el Builder construye y registra el prestamo
```

### ¿Cómo funciona en el sistema?

- En **Préstamos** (`/prestamos`): la solicitud entra por la fachada y la
  vista muestra la **evaluación paso a paso** (KYC → buró → AML → capacidad
  → formalización) con la decisión final y su motivo.
- Los casos de rechazo (score bajo, AML ALTO, capacidad insuficiente) quedan
  trazados en el logger para cumplimiento.

### ¿Por qué Facade y no otra cosa?

- **No repite** el Abstract Factory (semana 3, familias por canal) ni el
  Builder (semana 4, construcción paso a paso): la fachada los **coordina**
  sin sustituirlos.
- El cliente de la fachada (la ruta `/prestamos`) ya no importa 4 módulos:
  solo usa la interfaz simple, que es exactamente el objetivo del patrón.

---

## 3. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Facade: evaluación integral de crédito |
| Reuso entre semanas | La fachada encadena Builder (S4), Adapter (S7), Singletons (S1) |
| Documentación UML | Diagrama de secuencia del proceso en `documentacion/` |
