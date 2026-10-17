# Semana 10 — Patrones FLYWEIGHT y PROXY

## 1. Patrón FLYWEIGHT

### ¿Qué es?

Es un patrón **estructural** que compartir el **estado intrínseco** (común)
entre miles de objetos para ahorrar memoria, trasladando el estado único
(extrínseco) a los parámetros de cada uso.

**¿Por qué en un banco?** Todas las cuentas del mismo tipo comparten su
**ficha comercial** (tasa, comisión, requisitos, plazos): no conviene
replicarla en cada objeto de cuenta. Con el Flyweight existe **una sola
instancia por producto** y el contexto propio (número de cuenta, saldo,
titular) viaja por parámetro.

### ¿Dónde está en el código?

Archivo: **`flyweight.py`**

| Pieza del patrón | Código |
|---|---|
| Flyweight | `FlyweightProducto` |
| Fábrica + caché | `FabricaFlyweights` (Singleton, `fabrica_flyweights`) |
| Estado intrínseco | `CATALOGO` (9 productos: 3 cuentas, 3 préstamos, 3 inversiones) |
| Estado extrínseco | `contexto` en `mostrar()`, `monto`/`meses` en `interes()` |

### Código clave

```python
class FabricaFlyweights(metaclass=SingletonMeta):
    def obtener(self, categoria, tipo):
        clave = (categoria, tipo)
        if clave not in self._flyweights:          # crea UNA vez y cachea
            self._flyweights[clave] = FlyweightProducto(categoria, tipo, CATALOGO[clave])
        return self._flyweights[clave]             # SIEMPRE la misma instancia

ficha = fabrica_flyweights.obtener("CUENTA", "AHORRO")
ficha.mostrar(contexto="AHO-1001")     # el contexto extrinseco viaja por parametro
```

### ¿Cómo funciona en el sistema?

- Las vistas de **Cuentas/Prestamos/Inversiones** enriquecen cada fila con su
  flyweight (ficha comercial compartida).
- Panel en `/cuentas` con las **estadísticas de reuso**: N usos servidos por
  M instancias — la evidencia del ahorro de memoria.

---

## 2. Patrón PROXY

### ¿Qué es?

Es un patrón **estructural** que ofrece un **sustituto o representante** de
otro objeto para **controlar el acceso** a él (protection proxy), cachear
resultados (caching proxy) o registrar usos.

**¿Por qué en un banco?** El **reporte crediticio** es un dato sensible y su
generación es costosa (consulta cuentas, préstamos, historial y el buro).
Un proxy protege quién puede verlo, cachea el cálculo y **audita cada
intento** — clave para el cumplimiento regulatorio.

### ¿Dónde está en el código?

Archivo: **`proxy.py`**

| Pieza del patrón | Código |
|---|---|
| Sujeto (interfaz) | `obtener_reporte(cliente_id)` |
| Sujeto real (costoso) | `SistemaReportesCrediticios.generar()` |
| Proxy | `ProxyReportesCrediticios` (`proxy_reportes`) |
| Protección | rol ADMIN o cliente propio; si no → `PermissionError` |
| Caché | TTL de 120 s por cliente (`desde_cache` visible en la vista) |
| Auditoría | registro de accesos y denegaciones en el logger centralizado |

### Código clave

```python
class ProxyReportesCrediticios:
    def obtener_reporte(self, solicitante_id, rol, cliente_objetivo):
        if rol != "ADMIN" and solicitante_id != cliente_objetivo:
            logger.advertir("[PROXY] DENEGADO ...")        # auditoria del denegado
            raise PermissionError("No puede consultar el reporte de otro cliente")
        if cache_valido:
            return cache                                   # caching proxy
        return self._cachear_y_devolver(self._real.generar(cliente_objetivo))
```

### ¿Cómo funciona en el sistema?

- En **Fichas** (`/clientes`): botón "Ver reporte" por cliente ->
  `/clientes/reporte/<id>`.
- El CLIENTE solo puede ver el **suyo**; si intenta el de otro, el proxy
  bloquea con mensaje claro y deja registro.
- La segunda consulta del mismo cliente en 2 minutos se sirve **desde
  caché** (la vista lo indica).

---

## 3. Relación con el proyecto

| Requisito del proyecto | Cumplimiento |
|---|---|
| Integración de patrones en funciones reales | Flyweight: catálogo comercial compartido / Proxy: acceso seguro a reportes |
| Cumplimiento / auditoría | El Proxy registra cada acceso al dato sensible |
| Escalabilidad | Miles de cuentas comparten 3 fichas de cuenta (Flyweight) |
| Documentación UML | Diagramas de clases en `documentacion/` |
