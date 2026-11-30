# Sistema Bancario Core - Proyecto Progresivo de Patrones de Diseño

> **Documentación completa** (funciones de la página y relación con cada patrón):
> ver `../documentacion/DOCUMENTACION.md` (un documento por semana en
> `../documentacion/CORTE1/` y `../documentacion/CORTE2/`).
> En la interfaz gráfica no se muestran los patrones; están en el código con
> comentarios `SEMANA X - PATRON`.

Sistema bancario core en **Python + Flask** con interfaz grafica web.
Modulos del negocio: gestion de cuentas, transacciones, prestamos e inversiones,
multiples canales (Web, Movil, Cajero, Sucursal), deteccion de fraude en
tiempo real y cumplimiento regulatorio (KYC / AML).

## Como ejecutar

```bash
pip install flask
python app.py
```

Abrir <http://127.0.0.1:5000> en el navegador.
En el primer arranque se crea la base `banco.db` con datos de ejemplo.

> Si quieres empezar de cero borra el archivo `banco.db` y vuelve a ejecutar.

## Roles y credenciales de demostracion

| Usuario | Clave | Rol | Que ve y hace |
|---|---|---|---|
| `admin` | `admin123` | ADMIN | Gestion global: todos los clientes, datos y alertas + panel de usuarios |
| `maria` | `1234` | CLIENTE | Solo su cartera (ficha Maria Perez) |
| `luis` | `1234` | CLIENTE | Solo su cartera (ficha Luis Gomez) |

Tambien puedes **registrarte** desde la pagina `/registro`: se crea tu ficha financiera
(KYC/AML) y un usuario CLIENTE con el que entras a operar tu propia cartera.
Las contraseñas se guardan con hash (werkzeug).

## Estructura del proyecto

| Archivo | Contenido |
|---|---|
| `app.py` | Servidor Flask y rutas de la interfaz |
| `singleton.py` | Metaclase base del Singleton (semana 1) |
| `config_manager.py` | Configuracion global (Singleton) |
| `database.py` | Conexion unica a SQLite (Singleton) |
| `logger.py` | Logger compartido (Singleton) |
| `fraud_detector.py` | Motor de fraude en tiempo real (Singleton) |
| `auth_service.py` | Login, registro y gestion de roles (Singleton) |
| `factory_method.py` | Creacion de cuentas (semana 2) |
| `abstract_factory.py` | Familias multicanal (semana 3) |
| `builders.py` | Prestamos e inversiones (semana 4) |
| `adapter.py` | Buro de credito externo (semana 7) |
| `bridge.py` | Reportes multiformato (semana 7) |
| `composite.py` | Cartera financiera en arbol (semana 8) |
| `decorator.py` | Beneficios de cuenta apilables (semana 8) |
| `facade.py` | Ventanilla unica del credito (semana 9) |
| `flyweight.py` | Ficha comercial compartida (semana 10) |
| `proxy.py` | Reporte crediticio protegido (semana 10) |
| `iterator.py` | Recorrido de cartera y paginacion (semana 13) |
| `mediator.py` | Coordinador central de transacciones (semana 13) |
| `memento.py` | Deshacer operaciones con foto de saldo (semana 13) |
| `observer.py` | Bus de eventos con oyentes (semana 14) |
| `state.py` | Ciclo de vida de la cuenta (semana 14) |
| `visitor.py` | Analisis de la cartera (semana 14) |
| `command.py` | Cola de operaciones con undo (semana 15) |
| `strategy.py` | Estrategias de tasa de credito (semana 15) |
| `template_method.py` | Cierre diario del banco (semana 15) |
| `banco_service.py` | Capa de servicio que orquesta los patrones |
| `kyc_aml_service.py` | Cumplimiento regulatorio (KYC/AML) |
| `templates/`, `static/` | Interfaz grafica |

---

## Semana 1 - Singleton

**Encontrar el patron:**
- `singleton.py`: `SingletonMeta` (metaclase thread-safe con `threading.Lock`).
- `config_manager.py`: `class ConfigManager(metaclass=SingletonMeta)`.
- `database.py`: `class Database(metaclass=SingletonMeta)` (una sola conexion SQLite).
- `logger.py`: `class LoggerService(metaclass=SingletonMeta)`.
- `fraud_detector.py`: `class FraudDetector(metaclass=SingletonMeta)`.

**Como se nota en el sistema:** todos los canales y servicios llaman
`ConfigManager()`, `Database()`, `FraudDetector()`, etc., y siempre reciben la
misma instancia. En la interfaz se ve reflejado en el panel de **Fraude**, donde
el unico motor supervisa cada transaccion.

## Semana 2 - Factory Method

**Encontrar el patron:** `factory_method.py`
- Productos: `Cuenta`, `CuentaAhorro`, `CuentaCorriente`, `CuentaInversion`.
- Creador abstracto: `FabricaCuentas` con el **metodo plantilla**
  `registrar_cuenta()` que llama al metodo abstracto `crear_cuenta()`.
- Creadores concretos: `FabricaCuentaAhorro`, `FabricaCuentaCorriente`,
  `FabricaCuentaInversion`.
- Selector: `obtener_fabrica(tipo)`.

**Ruta de la interfaz:** `/cuentas`. La vista solo elige tipo; la fabrica
decide el producto.

## Semana 3 - Abstract Factory

**Encontrar el patron:** `abstract_factory.py`
- Fabrica abstracta: `FabricaAbstractaCanal` (contrato de la familia).
- Fabricas concretas por canal: `FabricaWeb`, `FabricaMovil`, `FabricaCajero`,
  `FabricaSucursal`.
- Productos por familia: `OperacionCanal`, `NotificacionCanal`, `AuditoriaCanal`
  (cada canal tiene sus variantes).
- Selector: `obtener_fabrica_canal(canal)`.

**Ruta de la interfaz:** `/transacciones` y apertura de cuentas (`/cuentas`).
Se garantiza que una operacion de Cajero nunca se mezcle con notificaciones Web,
etc.

## Semana 4 - Builder

**Encontrar el patron:** `builders.py`
- `PrestamoBuilder` (pasos encadenables: monto, plazo, tasa, garantia, seguro)
  + `PrestamoDirector` (recetas: Personal, Hipotecario, Vehicular).
- `InversionBuilder` (inversor, tipo, monto, tasa, plazo, perfil)
  + `InversionDirector` (perfiles: Conservador, Moderado, Agresivo).

**Rutas de la interfaz:** `/prestamos` y `/inversiones`.

---

## Semana 12 - Patrones de Comportamiento (introduccion)

A partir de esta semana se trabaja la familia de **patrones de comportamiento**:
patrones que se ocupan de los ALGORITMOS y la COMUNICACION entre objetos (quien
responde a que evento, quien coordina a quien, como cambia el comportamiento segun
el estado). En este proyecto todos se aplican sobre los modulos del negocio ya
construidos: cuentas, transacciones, prestamos y cartera.

## Semana 13 - Iterator / Mediator / Memento

**Encontrar el patron:**
- `iterator.py`: `IteradorCartera` (recorre el arbol de la cartera en preorden
  con pila explicita, sin recursion) e `IteradorTransacciones` (filtro + paginacion).
- `mediator.py`: `MediadorBancario` (singleton) coordina fraude (semana 1),
  memento, saldos, registro y publicacion de eventos; los colegas nunca se
  conocen entre si.
- `memento.py`: `MementoSaldo` (foto inmutable del saldo), `OriginadorCuenta`
  (crea/restaura) y `GestorMementos` (caretaker con pila por cuenta).

**Como se nota en el sistema:**
- `/cartera`: el listado del arbol sale del ITERATOR (antes de la recursion del Composite).
- `/transacciones`: el boton **Deshacer ultima operacion** restaura el saldo desde
  el MEMENTO guardado antes de cada operacion.
- `/transacciones`: cada operacion pasa por el MEDIATOR (semana 13), que ya no
  coordina los subsistemas desde la vista ni el servicio.

## Semana 14 - Observer / State / Visitor

**Encontrar el patron:**
- `observer.py`: `BusEventos` (sujeto observable, singleton) + observadores
  `Notificaciones`, `Auditoria` (bitacora), `RiesgoAML` y `Fraude`.
- `state.py`: estados de cuenta `ACTIVA`, `EN_REVISION`, `BLOQUEADA`, `CERRADA`
  con sus transiciones validas y el contexto `transicionar()`.
- `visitor.py`: `VisitanteImpuestos`, `VisitanteRiesgo` y `VisitanteInforme`
  recorren el Composite (semana 8) via doble despacho `aceptar()`.

**Como se nota en el sistema:**
- `/observador`: panel del bus; puedes **suscribir y quitar oyentes en caliente**
  y ver el historial de eventos publicados.
- `/cuentas`: cada cuenta muestra su estado y las transiciones permitidas; el
  cambio rechaza transiciones invalidas.
- `/transacciones`: el estado de la cuenta puede bloquear la operacion
  (p. ej. `EN_REVISION` solo admite depositos).
- `/cartera`: el impuesto patrimonial, el riesgo y el informe consolidado
  salen de los TRES VISITANTES sobre el mismo arbol.

## Semana 15 - Command / Strategy / Template Method

**Encontrar el patron:**
- `command.py`: `ComandoBancario` + `ComandoDeposito`, `ComandoRetiro`,
  `ComandoTransferencia` y el invoker `ColaComandos` (encolar, ejecutar cola,
  deshacer ultimo aprobado via MEMENTO de la semana 13).
- `strategy.py`: `TasaPrime`, `TasaEstandar`, `TasaRiesgoAlto` y el selector
  `obtener_estrategia_tasa()` usado por la fachada (semana 9).
- `template_method.py`: `ProcesoCierreDiario` (metodo plantilla `ejecutar()`
  con la secuencia fija) y las subclases `CierreDiarioEstandar` y
  `CierreDiarioRegulatorio` (con hook de alertas).

**Como se nota en el sistema:**
- `/operaciones`: cola de comandos — encolar operaciones, **ejecutar la cola
  en lote** y **deshacer el ultimo comando aprobado**.
- `/prestamos`: la tasa del prestamo se personaliza con la STRATEGY segun el
  score del buro y el riesgo AML (paso 4 de la evaluacion).
- `/cumplimiento`: el admin lanza el **cierre diario** ESTANDAR o REGULATORIO;
  la secuencia de pasos es la misma (template method) y cambia el reporte y
  el hook.

---

### Nota para la entrega

Cada archivo contiene comentarios de cabecera tipo
`SEMANA X - PATRON` que marcan textualmente **donde** se trabaja el patron.
Revísalos antes de la presentación para explicar cada decisión de diseño.