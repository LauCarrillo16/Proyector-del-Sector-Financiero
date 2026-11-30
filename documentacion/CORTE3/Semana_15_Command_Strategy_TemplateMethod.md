# Semana 15 — Patrones COMMAND, STRATEGY y TEMPLATE METHOD

## 1. Patrón COMMAND

### ¿Qué es?

Es un patrón de **comportamiento** que **encapsula una petición como
objeto**: una operación queda definida por sus datos, su acción de
ejecución y su acción de reversión. Eso permite **encolarla**, registrarla
en un historial y **deshacerla**.

**¿Por qué en un banco?** Las operaciones bancarias se procesan en lote al
final del día y deben poder revertirse. Con COMANDOS, "depositar" o
"transferir" son objetos que la cola trata a todos por igual, y el
deshacer se apoya en el MEMENTO de la semana 13.

### ¿Dónde está en el código?

Archivo: **`command.py`**

| Pieza del patrón | Código |
|---|---|
| Comando (interfaz) | `ComandoBancario` — `ejecutar()` / `deshacer()` / `descripcion()` |
| Comandos concretos | `ComandoDeposito`, `ComandoRetiro`, `ComandoTransferencia` |
| Fábrica simple | `armar_comando(tipo, ...)` — la cola no conoce clases concretas |
| Invoker | `ColaComandos` (`cola_comandos`) — cola FIFO + historial + deshacer |
| Receptor | `MediadorBancario` (semana 13) hace el trabajo real |

### Código clave

```python
class ColaComandos:
    def ejecutar_cola(self):
        while self._pendientes:
            comando = self._pendientes.pop(0)      # FIFO
            ok, mensaje = comando.ejecutar()       # cada comando sabe ejecutarse
            self._ejecutados.append((comando, ok, mensaje))

    def deshacer_ultimo(self):
        for i in range(len(self._ejecutados) - 1, -1, -1):   # el ultimo aprobado
            if ok and self._ejecutados[i][0].deshacer():     # via MEMENTO (sem. 13)
                return self._ejecutados[i][0]
```

### ¿Cómo funciona en el sistema?

- **Operaciones** (`/operaciones`): se **encolan** comandos (con validación
  de negocio: saldo suficiente, destino válido), se **ejecuta la cola
  completa** en orden y se puede **deshacer el último comando aprobado**.
- Cada ejecución pasa por el mediador (fraude + memento + saldos + eventos),
  igual que una transacción directa: dos caminos, un solo core.

---

## 2. Patrón STRATEGY

### ¿Qué es?

Es un patrón de **comportamiento** que define una familia de
**algoritmos intercambiables**: el contexto elige la estrategia en
ejecución y el cálculo vive fuera del flujo principal.

**¿Por qué en un banco?** La tasa de un préstamo no es la misma para todos:
un cliente PRIME con buen score merece descuento, uno con riesgo un
recargo. Meter esos criterios en `if/else` dentro de la fachada haría
imposible sumar un nuevo esquema de precios.

### ¿Dónde está en el código?

Archivo: **`strategy.py`** (aplicado en `facade.py`, paso 4 del crédito)

| Pieza del patrón | Código |
|---|---|
| Contexto | `FachadaCredito` (semana 9) aplica la estrategia |
| Estrategia (interfaz) | `EstrategiaTasa` con `ajustar(tasa_base)` |
| Estrategia 1 | `TasaPrime` — score ≥ 750 y AML BAJO → tasa × 0.85 |
| Estrategia 2 | `TasaEstandar` — mantiene la tasa del Director (semana 4) |
| Estrategia 3 | `TasaRiesgoAlto` — score regular o AML medio/alto → tasa × 1.25 |
| Selector | `obtener_estrategia_tasa(cliente, scoring)` |

### Código clave

```python
# facade.py — el Builder (semana 4) deja la tasa prefabricada; la
# STRATEGY la personaliza segun score (semana 7) y riesgo AML (semana 1)
prestamo = builder.construir()
estrategia = obtener_estrategia_tasa(cliente, scoring)
prestamo.tasa = estrategia.ajustar(prestamo.tasa)
pasos.append(("4. Tasa (STRATEGY)", "OK", f"Politica {estrategia.nombre} ..."))
```

### ¿Cómo funciona en el sistema?

- **Préstamos** (`/prestamos`): la evaluación paso a paso muestra el paso
  "4. Tasa (STRATEGY)" con la política elegida (PRIME / ESTANDAR / RIESGO) y
  la tasa resultante; la cuota final se calcula con esa tasa.

---

## 3. Patrón TEMPLATE METHOD

### ¿Qué es?

Es un patrón de **comportamiento** que **fija el esqueleto de un algoritmo**
en una clase base y deja que las subclases redefinan pasos concretos (y un
hook opcional) **sin alterar el orden** de la secuencia.

**¿Por qué en un banco?** El cierre del día es SIEMPRE la misma secuencia:
prerequisitos → riesgo → conciliación → reporte → (hook) → notificación. Lo
único que cambia entre un cierre operativo y uno regulatorio es CÓMO se
genera el reporte y si se revisan las alertas.

### ¿Dónde está en el código?

Archivo: **`template_method.py`**

| Pieza del patrón | Código |
|---|---|
| Clase abstracta | `ProcesoCierreDiario` — método plantilla `ejecutar()` (secuencia fija) |
| Pasos comunes | `validar_prerequisitos`, `recalcular_riesgo`, `conciliar_operaciones`, `notificar` |
| Paso personalizable | `generar_reporte` (abstracto en la base) |
| Hook | `paso_adicional` — por defecto no hace nada |
| Subclase 1 | `CierreDiarioEstandar` — reporte de saldos consolidados |
| Subclase 2 | `CierreDiarioRegulatorio` — reporte AML + hook de alertas sin cerrar |

### Código clave

```python
def ejecutar(self):                    # METODO PLANTILLA: la subclase no lo cambia
    pasos = []
    self.validar_prerequisitos(pasos)
    self.recalcular_riesgo(pasos)
    self.conciliar_operaciones(pasos)
    self.generar_reporte(pasos)        # cada subclase decide COMO
    self.paso_adicional(pasos)         # HOOK (solo el regulatorio revisa alertas)
    self.notificar(pasos)              # publica CIERRE_DIARIO en el bus (sem. 14)
    return pasos
```

### ¿Cómo funciona en el sistema?

- **Cumplimiento** (`/cumplimiento`, solo ADMIN): se elige la variante
  ESTANDAR o REGULATORIO y se ejecuta el cierre; la interfaz muestra cada
  paso con su estado (`1. Prerequisitos ... 5. Notificacion`), incluido el
  hook `4c` cuando la variante lo usa.

---

## 4. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Command: cola de operaciones / Strategy: precios de crédito / Template Method: cierre diario |
| Reversibilidad | El deshacer del Command reutiliza el Memento (13) y el mediador (13) |
| Extensibilidad | Nueva estrategia de tasa o nueva variante de cierre: solo una clase nueva |
| Consistencia | Dos caminos (transacción directa y cola de comandos) comparten el mismo core |
