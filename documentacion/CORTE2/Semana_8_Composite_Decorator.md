# Semana 8 — Patrones COMPOSITE y DECORATOR

## 1. Patrón COMPOSITE

### ¿Qué es?

Es un patrón **estructural** que compone objetos en **estructuras de árbol** y
permite tratar a los objetos individuales (hojas) y a las composiciones
(compuestos) de la **misma manera**.

**¿Por qué en un banco?** El patrimonio de un cliente está formado por
productos distintos: cuentas (activos), préstamos (pasivos) e inversiones
(activos estimados). Al tratar todo como `ComponenteFinanciero`, el
**patrimonio neto** se calcula con el mismo algoritmo recursivo para un
cliente o para todo el banco.

### ¿Dónde está en el código?

Archivo: **`composite.py`**

| Pieza del patrón | Código |
|---|---|
| Componente (interfaz común) | `ComponenteFinanciero` (`valor()`, `resumen()`) |
| Hojas | `HojaCuenta`, `HojaPrestamo` (resta), `HojaInversion` |
| Compuestos | `CarteraCliente`, `CarteraGlobal` |
| Constructor del árbol | `construir_cartera(cliente_id)` |

### Código clave

```python
class ComponenteFinanciero:
    def valor(self): raise NotImplementedError   # activos +, pasivos -
    def resumen(self, nivel=0):                  # recorrido recursivo comun
        return [(nivel, self.nombre, self.valor())] + \
               [r for hijo in self.hijos() for r in hijo.resumen(nivel + 1)]

class CarteraCliente(ComponenteFinanciero):      # COMPUESTO
    def valor(self):
        return sum(hijo.valor() for hijo in self._hijos)
```

### ¿Cómo funciona en el sistema?

- Nueva página **Cartera** (`/cartera`): árbol de productos con su valor y el
  **patrimonio neto**.
- El CLIENTE ve su cartera; el ADMIN ve la `CarteraGlobal` (cartera de
  carteras, un compuesto dentro de otro compuesto).

---

## 2. Patrón DECORATOR

### ¿Qué es?

Es un patrón **estructural** que agrega **responsabilidades dinámicamente** a
un objeto envolviéndolo, sin modificar su clase. Es más flexible que la
herencia porque los adornos se **apilan en ejecución** y en cualquier orden.

**¿Por qué en un banco?** Las cuentas se venden con **servicios opcionales**:
seguro de depósitos, cashback, exención de comisiones, atención prioritaria.
Con herencia habría una clase por combinación; con Decorator la cuenta base
(quien la crea es el Factory Method de la semana 2) se envuelve con los
beneficios elegidos.

### ¿Dónde está en el código?

Archivo: **`decorator.py`**

| Pieza del patrón | Código |
|---|---|
| Componente | `ComponenteCuenta` (`descripcion`, `costo_mensual`) |
| Componente concreto | `CuentaBase` |
| Decorador base | `DecoradorBeneficio` (delega y permite `tipo_base()`) |
| Decoradores concretos | `ConSeguroDeposito`, `ConCashback`, `ConSinComisiones`, `ConPrioridad` |
| Reconstrucción de la cadena | `armar_cuenta(tipo, saldo, codigos)` |

### Código clave

```python
cuenta = CuentaBase("CORRIENTE", 45000)          # base (semana 2 la crea)
cuenta = ConSeguroDeposito(cuenta)               # decoro...
cuenta = ConCashback(cuenta)                     # ...y decoro otra vez
cuenta.descripcion()      # "Cuenta CORRIENTE (...) + Seguro de depositos + Cashback..."
cuenta.costo_mensual()    # 5.0 + 2.0 + 1.0 = 8.0
```

La cadena elegida se **persiste** en la columna `beneficios` de la tabla
`cuentas` (códigos separados por coma) y se **reconstruye** con
`armar_cuenta()` al mostrarla: los decoradores sobreviven al reinicio.

### ¿Cómo funciona en el sistema?

- En **Cuentas** (`/cuentas`): checkboxes de beneficios al crear la cuenta.
- La tabla muestra el paquete completo (descripcion) y la **cuota mensual**
  resultante de sumar cada adorno; `ConSinComisiones` neutraliza el costo
  base de mantenimiento.

---

## 3. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Composite: cartera del cliente / Decorator: paquetes de cuenta |
| Mantenibilidad | Agregar un producto o beneficio nuevo NO modifica clases existentes (abierto/cerrado) |
| Documentación UML | Diagrama de clases en `documentacion/` |
