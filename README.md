# 🏦 Sistema Bancario Core

Sistema bancario desarrollado como un proyecto progresivo para aplicar e integrar diferentes **patrones de diseño de software**.

El sistema permite gestionar clientes, cuentas bancarias, transacciones, préstamos, inversiones, alertas de fraude, cumplimiento KYC/AML y administración de usuarios.

Los patrones de diseño se implementan directamente en el código fuente. Para mantener una interfaz gráfica limpia, **los nombres de los patrones no se muestran en las páginas del sistema**. Cada implementación se encuentra identificada mediante comentarios como:

```text
SEMANA X - PATRON
```

Este documento explica qué patrón fue trabajado cada semana, dónde se encuentra implementado y cómo participa en las funcionalidades del sistema.

---

# 📋 Funcionalidades principales

El sistema cuenta con los siguientes módulos:

* 🔐 Autenticación y registro de usuarios.
* 👥 Gestión de clientes.
* 💳 Creación y administración de cuentas bancarias.
* 💸 Depósitos, retiros y transferencias.
* 🚨 Detección de fraude en tiempo real.
* 🏦 Solicitud de préstamos.
* 📈 Creación de inversiones.
* 📋 Gestión de cumplimiento KYC/AML.
* 👨‍💼 Administración de usuarios y roles.
* 📊 Dashboard general del sistema.

---

# 🗓️ Documentación por semanas

---

# Semana 1 — Singleton

## 📌 Patrón implementado

El patrón **Singleton** garantiza que exista una única instancia compartida de un objeto crítico dentro del sistema.

Este patrón es utilizado para servicios globales que deben ser compartidos por todos los módulos, evitando la creación de múltiples instancias innecesarias.

---

## 📂 Ubicación en el código

| Archivo              | Clase                  | Función                                                 |
| -------------------- | ---------------------- | ------------------------------------------------------- |
| `singleton.py`       | `SingletonMeta`        | Metaclase thread-safe encargada de crear los Singletons |
| `config_manager.py`  | `ConfigManager`        | Gestión de la configuración global                      |
| `database.py`        | `Database`             | Conexión única a SQLite                                 |
| `logger.py`          | `LoggerService`        | Registro centralizado de eventos                        |
| `fraud_detector.py`  | `FraudDetector`        | Motor único de detección de fraude                      |
| `auth_service.py`    | `AuthService`          | Gestión única de autenticación y roles                  |
| `kyc_aml_service.py` | `ServicioCumplimiento` | Gestión centralizada de políticas KYC/AML               |

---

## ⚙️ Funcionamiento dentro del sistema

Todos los módulos comparten:

* La misma configuración.
* La misma conexión a la base de datos.
* El mismo sistema de registro de eventos.
* El mismo motor de detección de fraude.
* El mismo servicio de autenticación.
* El mismo servicio de cumplimiento KYC/AML.

El componente más importante en esta implementación es el **FraudDetector**, ya que existe una única instancia encargada de analizar las operaciones realizadas en el sistema.

Antes de aprobar una transacción, el sistema verifica condiciones como:

* Límites máximos permitidos.
* Destinos inválidos.
* Clientes con nivel de riesgo ALTO.
* Operaciones sospechosas.

Cuando se detecta una situación de riesgo, la operación puede ser bloqueada y se genera una alerta de fraude.

---

## 🖥️ Funcionalidades relacionadas

| Página               | Uso del Singleton                                                    |
| -------------------- | -------------------------------------------------------------------- |
| **Todas**            | Comparten la misma configuración, base de datos y logger             |
| **Transacciones**    | Cada depósito, retiro o transferencia pasa por el detector de fraude |
| **Fraude**           | Muestra las alertas generadas por el motor de fraude                 |
| **Login / Registro** | Utiliza el servicio único de autenticación                           |
| **Cumplimiento**     | Utiliza el servicio único de KYC/AML                                 |

<img width="1536" height="1024" alt="ChatGPT Image 12 sept 2026, 01_16_44 p m" src="https://github.com/user-attachments/assets/9dd8b8bb-fe59-469a-8cba-ccca03827132" />

---

# Semana 2 — Factory Method

## 📌 Patrón implementado

El patrón **Factory Method** permite delegar la creación de objetos a diferentes fábricas.

La clase base define el proceso general para crear un objeto, mientras que las fábricas concretas determinan qué tipo específico de objeto será creado.

---

## 📂 Ubicación en el código

| Elemento            | Implementación                                                            |
| ------------------- | ------------------------------------------------------------------------- |
| Productos           | `Cuenta`, `CuentaAhorro`, `CuentaCorriente`, `CuentaInversion`            |
| Creador abstracto   | `FabricaCuentas`                                                          |
| Método principal    | `registrar_cuenta()`                                                      |
| Fábricas concretas  | `FabricaCuentaAhorro`, `FabricaCuentaCorriente`, `FabricaCuentaInversion` |
| Selector de fábrica | `obtener_fabrica(tipo)`                                                   |
| Archivo             | `factory_method.py`                                                       |

---

## ⚙️ Funcionamiento dentro del sistema

Cuando un usuario crea una cuenta bancaria, selecciona el tipo de cuenta que desea registrar.

El sistema identifica el tipo seleccionado y utiliza la fábrica correspondiente.

Los tipos disponibles son:

* Cuenta de Ahorro.
* Cuenta Corriente.
* Cuenta de Inversión.

Cada fábrica es responsable de crear su tipo de cuenta específico.

Además, cada tipo utiliza un prefijo diferente para su identificación:

```text
AHO- → Cuenta de Ahorro
CTE- → Cuenta Corriente
INV- → Cuenta de Inversión
```

La fábrica base se encarga de los pasos comunes, como:

1. Generar el número de cuenta.
2. Crear el objeto correspondiente.
3. Guardar la información en la base de datos.

---

## 🖥️ Funcionalidades relacionadas

| Página      | Uso del Factory Method                                                             |
| ----------- | ---------------------------------------------------------------------------------- |
| **Cuentas** | Al seleccionar Ahorro, Corriente o Inversión se utiliza la fábrica correspondiente |

<img width="1536" height="1024" alt="ChatGPT Image 12 sept 2026, 01_16_44 p m" src="https://github.com/user-attachments/assets/6753fba7-19db-442b-a293-5ea5f6f0d1de" />

---

# Semana 3 — Abstract Factory

## 📌 Patrón implementado

El patrón **Abstract Factory** permite crear familias de objetos relacionados entre sí.

En este proyecto se utiliza para gestionar las diferentes familias correspondientes a los canales bancarios.

Los canales disponibles son:

* 🌐 Web.
* 📱 Móvil.
* 🏧 Cajero.
* 🏢 Sucursal.

---

## 📂 Ubicación en el código

| Elemento           | Implementación                                                   |
| ------------------ | ---------------------------------------------------------------- |
| Fábrica abstracta  | `FabricaAbstractaCanal`                                          |
| Fábricas concretas | `FabricaWeb`, `FabricaMovil`, `FabricaCajero`, `FabricaSucursal` |
| Productos          | `OperacionCanal`, `NotificacionCanal`, `AuditoriaCanal`          |
| Selector           | `obtener_fabrica_canal(canal)`                                   |
| Archivo            | `abstract_factory.py`                                            |

---

## ⚙️ Funcionamiento dentro del sistema

Cuando un usuario realiza una operación desde un canal determinado, el sistema crea una familia completa de objetos relacionados con ese canal.

Cada operación incluye:

1. Una operación bancaria.
2. Una notificación.
3. Un registro de auditoría.

Por ejemplo, dependiendo del canal utilizado, la notificación puede ser:

| Canal    | Tipo de notificación     |
| -------- | ------------------------ |
| Web      | Correo electrónico       |
| Móvil    | Notificación Push o SMS  |
| Cajero   | Comprobante impreso      |
| Sucursal | Atención mediante asesor |

Esto evita que se mezclen elementos de diferentes canales.

Por ejemplo, una operación realizada desde un cajero no debería generar una notificación correspondiente al canal web.

---

## 🖥️ Funcionalidades relacionadas

| Página            | Uso del Abstract Factory                                                        |
| ----------------- | ------------------------------------------------------------------------------- |
| **Transacciones** | Al seleccionar Web, Móvil, Cajero o Sucursal se crea la familia correspondiente |
| **Cuentas**       | La apertura de una cuenta puede quedar asociada al canal seleccionado           |

<img width="1536" height="1024" alt="ChatGPT Image 12 sept 2026, 01_22_09 p m" src="https://github.com/user-attachments/assets/2c814ff3-abf8-40c1-b6f3-c20cd072eceb" />

---

# Semana 4 — Builder

## 📌 Patrón implementado

El patrón **Builder** permite construir objetos complejos paso a paso.

Este patrón evita tener constructores demasiado grandes con muchos parámetros opcionales.

En el sistema se utiliza principalmente para:

* Préstamos.
* Inversiones.

---

# 🏦 Construcción de préstamos

## 📂 Ubicación en el código

| Elemento | Implementación     |
| -------- | ------------------ |
| Producto | `Prestamo`         |
| Builder  | `PrestamoBuilder`  |
| Director | `PrestamoDirector` |
| Archivo  | `builders.py`      |

---

## ⚙️ Funcionamiento

El Director determina la secuencia de construcción dependiendo del tipo de préstamo.

Los tipos disponibles son:

* Personal.
* Hipotecario.
* Vehicular.

Durante la construcción se agregan elementos como:

* Monto solicitado.
* Plazo.
* Tasa de interés.
* Garantía.
* Seguro.
* Cálculo de cuota mensual.

Finalmente, el préstamo construido puede ser almacenado en el sistema.

---

# 📈 Construcción de inversiones

## 📂 Ubicación en el código

| Elemento | Implementación      |
| -------- | ------------------- |
| Producto | `Inversion`         |
| Builder  | `InversionBuilder`  |
| Director | `InversionDirector` |
| Archivo  | `builders.py`       |

<img width="1535" height="1024" alt="ChatGPT Image 12 sept 2026, 01_35_52 p m" src="https://github.com/user-attachments/assets/353a3538-d8a5-4217-bc0a-5b2498c4723f" />

---

## ⚙️ Funcionamiento

La inversión se construye según el perfil de riesgo del cliente.

Los perfiles disponibles son:

* Conservador.
* Moderado.
* Agresivo.

Dependiendo del perfil, el sistema selecciona características como:

* Tipo de producto.
* Tasa estimada.
* Nivel de riesgo.
* Rentabilidad esperada.

Los productos pueden incluir:

* Plazo fijo.
* Fondo mixto.
* Bonos.

Finalmente, el sistema calcula la rentabilidad estimada de la inversión.

---

## 🖥️ Funcionalidades relacionadas

| Página          | Uso del Builder                                 |
| --------------- | ----------------------------------------------- |
| **Préstamos**   | Construye préstamos según tipo, monto y plazo   |
| **Inversiones** | Construye inversiones según el perfil de riesgo |

---

# Semana 7 — Adapter + Bridge

## 📌 Patrones implementados

### Adapter

El patrón **Adapter** convierte la interfaz de un sistema externo en la que
el resto del código espera. Permite que sistemas con interfaces
incompatibles trabajen juntos sin modificarlos.

En el banco se usa para consultar el **buró de crédito externo** (sistema
legado que responde un formato de texto plano incompatible) y traducirlo a
la interfaz interna de scoring usada en la evaluación de créditos.

### Bridge

El patrón **Bridge** separa una abstracción de su implementación para que
ambas evolucionen de forma independiente. Evita la explosión de clases
cuando hay dos dimensiones variables.

En el banco se usa para los **reportes**: el *tipo* de reporte (cuentas,
transacciones, cartera) es independiente del *formato* de salida (HTML,
CSV, texto). Cualquier combinación se ensambla en tiempo de ejecución.

---

## 📂 Ubicación en el código

**Adapter — `adapter.py`**

| Elemento       | Implementación                                      |
| -------------- | --------------------------------------------------- |
| Target         | `ProveedorScoring`                                   |
| Adaptee legado | `SistemaExternoBuro` (formato `SCORE|PAGOS|DEUDA|…`) |
| Adapter        | `AdaptadorBuroCredito`                               |
| Adapter online | `AdaptadorScoreInterno` (respaldo sin conexión)      |
| Selector       | `obtener_proveedor()`                                |

**Bridge — `bridge.py`**

| Elemento                  | Implementación                                     |
| ------------------------- | -------------------------------------------------- |
| Abstracción               | `Reporte` (posee un `FormatoSalida`)               |
| Refinamientos (qué datos) | `ReporteCuentas`, `ReporteTransacciones`, `ReporteCartera` |
| Implementador (cómo pintar)| `FormatoHTML`, `FormatoCSV`, `FormatoTexto`        |
| Ensamblado                | `obtener_reporte(tipo, formato)`                   |

---

## ⚙️ Funcionamiento dentro del sistema

- **Adapter**: al evaluar un préstamo (fachada de la semana 9) o ver un
  reporte crediticio (proxy de la semana 10) se consulta el scoring; si el
  buró externo no responde, el Adapter interno mantiene el sistema en
  funcionamiento.
- **Bridge**: en la página **Reportes** se eligen tipo y formato y el puente
  los combina: 3 reportes × 3 formatos sin multiplicar clases.

## 🖥️ Funcionalidades relacionadas

| Página              | Uso del patrón                                                      |
| ------------------- | ------------------------------------------------------------------- |
| **Préstamos**       | El Adapter aporta el score crediticio al proceso de la fachada      |
| **Clientes**        | El reporte crediticio usa el Adapter para el puntaje                |
| **Reportes** (nueva)| El Bridge combina tipo de reporte con formato de salida             |

---

# Semana 8 — Composite + Decorator

## 📌 Patrones implementados

### Composite

El patrón **Composite** compone objetos en estructuras de árbol y trata de
igual manera a las hojas (productos individuales) y a los compuestos
(carteras completas).

En el banco modela la **cartera financiera**: cuentas (activos), préstamos
(pasivos) e inversiones (activos estimados); el patrimonio neto se calcula
con el mismo recorrido recursivo para un cliente o todo el banco.

### Decorator

El patrón **Decorator** agrega responsabilidades dinámicamente envolviendo
el objeto, sin herencia por combinación.

En el banco representa los **beneficios opcionales de las cuentas**: seguro
de depósitos, cashback, sin comisiones y atención prioritaria; se apilan
sobre la cuenta base creada por el Factory Method (semana 2) y la cadena
elegida se guarda en la base de datos.

---

## 📂 Ubicación en el código

**Composite — `composite.py`**

| Elemento    | Implementación                                             |
| ----------- | ---------------------------------------------------------- |
| Componente  | `ComponenteFinanciero` (`valor()`, `resumen()`)            |
| Hojas       | `HojaCuenta`, `HojaPrestamo` (resta), `HojaInversion`      |
| Compuestos  | `CarteraCliente`, `CarteraGlobal`                          |
| Constructor | `construir_cartera(cliente_id)`                            |

**Decorator — `decorator.py`**

| Elemento            | Implementación                                                    |
| ------------------- | ----------------------------------------------------------------- |
| Componente          | `ComponenteCuenta` (`descripcion`, `costo_mensual`)               |
| Componente concreto | `CuentaBase`                                                      |
| Decorador           | `DecoradorBeneficio`                                              |
| Decoradores         | `ConSeguroDeposito`, `ConCashback`, `ConSinComisiones`, `ConPrioridad` |
| Reconstrucción      | `armar_cuenta()` desde la columna `beneficios` de la BD           |

---

## ⚙️ Funcionamiento dentro del sistema

- **Composite**: la página **Cartera** muestra el árbol de productos por
  nivel y el patrimonio neto; el ADMIN ve la `CarteraGlobal` (un compuesto
  que contiene compuestos).
- **Decorator**: al crear una cuenta se eligen beneficios con checkboxes;
  la tabla muestra la composición resultante y su costo mensual total
  (`ConSinComisiones` neutraliza el mantenimiento base).

## 🖥️ Funcionalidades relacionadas

| Página            | Uso del patrón                                     |
| ----------------- | -------------------------------------------------- |
| **Cartera** (nueva)| Composite: árbol de la cartera y patrimonio neto  |
| **Cuentas**       | Decorator: paquetes de beneficios con cuota mensual |

---

# Semana 9 — Decorator (profundización) + Facade

## 📌 Patrón implementado

### Decorator (profundización)

Refuerzo de las reglas del patrón trabajado la semana anterior: interfaz
común, delegación, apilamiento, orden de los adornos y reconstrucción de la
cadena desde la base de datos con `armar_cuenta()`.

### Facade

El patrón **Facade** expone una interfaz simple y unificada para un
subsistema complejo, reduciendo el acoplamiento de los clientes con las
partes internas.

En el banco es la **ventanilla única del crédito**
(`FachadaCredito`) una sola llamada coordina todo el proceso de aprobación
de un préstamo:

1. **KYC/AML** (Singleton de la semana 1): rechaza fichas sin verificación.
2. **Buro de crédito** vía Adapter (semana 7): rechaza scores MALO.
3. **Antifraude** (Singleton de la semana 1): riesgo AML ALTO → bloqueo con alerta.
4. **Capacidad de pago**: la cuota no puede superar el 50% de los saldos.
5. **Formalización**: el Builder (semana 4) construye y registra el préstamo.

---

## 📂 Ubicación en el código

| Elemento       | Implementación                                            |
| -------------- | --------------------------------------------------------- |
| Fachada        | `FachadaCredito` (`facade.py`, instancia en `app.py`)     |
| Subsistemas    | `servicio_cumplimiento`, `obtener_proveedor()`, `detector_fraude`, `PrestamoBuilder`/`PrestamoDirector` |
| Resultado      | Decision + evaluación paso a paso trazable en el logger   |

---

## ⚙️ Funcionamiento dentro del sistema

La solicitud de préstamo entra por la fachada; la vista muestra la
evaluación numerada (KYC → buró → AML → capacidad → formalización) con la
decisión y el motivo de cada rechazo.

## 🖥️ Funcionalidades relacionadas

| Página        | Uso de la Facade                                  |
| ------------- | ------------------------------------------------- |
| **Préstamos** | Evaluación integral del crédito en una llamada    |

---

# Semana 10 — Flyweight + Proxy

## 📌 Patrones implementados

### Flyweight

El patrón **Flyweight** comparte el estado común (intrínseco) entre miles de
objetos para ahorrar memoria; el estado propio (extrínseco) viaja por
parámetro en cada uso.

En el banco es el **catálogo comercial de productos**: todas las cuentas del
mismo tipo comparten su ficha (tasa, comisión, requisitos, plazos). Existe
una sola instancia por producto y el contexto propio (número, saldo,
titular) se pasa en cada uso.

### Proxy

El patrón **Proxy** controla el acceso a otro objeto, actuando como
sustituto: puede proteger (protection proxy), cachear (caching proxy) o
registrar (logging proxy).

En el banco protege el **reporte crediticio** (dato sensible y costoso de
generar): valida permisos por rol, cachea el cálculo 2 minutos y audita
cada intento de acceso.

---

## 📂 Ubicación en el código

**Flyweight — `flyweight.py`**

| Elemento       | Implementación                                              |
| -------------- | ----------------------------------------------------------- |
| Flyweight      | `FlyweightProducto`                                          |
| Fábrica + caché| `FabricaFlyweights` (Singleton, `fabrica_flyweights`)        |
| Intrínseco     | `CATALOGO` (9 productos: 3 cuentas, 3 préstamos, 3 inversiones) |
| Extrínseco     | `contexto` en `mostrar()`, `monto`/`meses` en `interes()`    |

**Proxy — `proxy.py`**

| Elemento            | Implementación                                            |
| ------------------- | --------------------------------------------------------- |
| Sujeto real (costoso)| `SistemaReportesCrediticios.generar()`                   |
| Proxy               | `ProxyReportesCrediticios` (`proxy_reportes`)             |
| Protección          | ADMIN ve todo; CLIENTE solo su reporte (`PermissionError`)|
| Caché               | TTL 120 s por cliente; la vista indica si viene de caché  |
| Auditoría           | Access logs de accesos y denegados en el logger           |

---

## ⚙️ Funcionamiento dentro del sistema

- **Flyweight**: las vistas de cuentas/prestamos/inversiones enriquecen cada
  fila con su ficha compartida; un panel muestra las estadísticas de reuso
  (N usos servidos por M instancias).
- **Proxy**: en Fichas hay un botón "Ver reporte" por cliente; el CLIENTE
  solo accede al suyo y las consultas repetidas se sirven desde caché.

## 🖥️ Funcionalidades relacionadas

| Página                       | Uso del patrón                                   |
| ---------------------------- | ------------------------------------------------ |
| **Cuentas/Inversiones**      | Flyweight: ficha comercial compartida por producto |
| **Clientes** (nuevo botón)   | Proxy: reporte crediticio con permisos y caché   |

---

# 🖥️ Módulos del sistema

| Página                     | Ruta             | Quién puede acceder   | Función                                                    |
| -------------------------- | ---------------- | --------------------- | ---------------------------------------------------------- |
| 🔐 Login                   | `/login`         | Todos                 | Permite iniciar sesión                                     |
| 📝 Registro                | `/registro`      | Público               | Registra clientes y realiza validaciones iniciales KYC/AML |
| 📊 Dashboard               | `/`              | Usuarios autenticados | Muestra información general, alertas y movimientos         |
| 👥 Clientes                | `/clientes`      | Usuarios autenticados | Permite consultar información financiera y nivel de riesgo |
| 💳 Cuentas                 | `/cuentas`       | Usuarios autenticados | Crear y consultar cuentas bancarias (con beneficios)       |
| 💸 Transacciones           | `/transacciones` | Usuarios autenticados | Depósitos, retiros y transferencias                        |
| 🏦 Préstamos               | `/prestamos`     | Usuarios autenticados | Solicitud con evaluación integral (fachada)                |
| 📈 Inversiones             | `/inversiones`   | Usuarios autenticados | Creación y consulta de inversiones                         |
| 🌳 Cartera                 | `/cartera`       | Usuarios autenticados | Árbol de la cartera y patrimonio neto                      |
| 📑 Reportes                | `/reportes`      | Usuarios autenticados | Reportes multiformato (tipo × formato)                     |
| 🚨 Fraude                  | `/fraude`        | Usuarios autenticados | Consulta y revisión de alertas de fraude                   |
| 📋 Cumplimiento            | `/cumplimiento`  | ADMIN                 | Gestión de KYC/AML y niveles de riesgo                     |
| 👨‍💼 Panel administrativo | `/admin`         | ADMIN                 | Gestión de usuarios, roles y estados                       |

---

# 👤 Roles del sistema

El sistema cuenta con dos roles principales.

## 👨‍💼 ADMIN

El administrador tiene acceso completo a las funcionalidades del sistema.

Puede:

* Administrar usuarios.
* Crear usuarios.
* Cambiar roles.
* Activar o desactivar cuentas.
* Consultar información de clientes.
* Gestionar cumplimiento KYC/AML.
* Consultar alertas de fraude.
* Acceder a los módulos administrativos.

---

## 👤 CLIENTE

El cliente tiene acceso únicamente a la información relacionada con su propia cartera.

Puede:

* Consultar su información.
* Crear cuentas.
* Realizar transacciones.
* Solicitar préstamos.
* Crear inversiones.
* Consultar sus productos financieros.

---

# 🧩 Relación entre patrones y funcionalidades

| Semana   | Patrón           | Funcionalidad principal                                 |
| -------- | ---------------- | ------------------------------------------------------- |
| Semana 1 | Singleton        | Servicios globales, autenticación y detección de fraude |
| Semana 2 | Factory Method   | Creación de diferentes tipos de cuentas                 |
| Semana 3 | Abstract Factory | Gestión de operaciones por canales bancarios            |
| Semana 4 | Builder          | Construcción paso a paso de préstamos e inversiones     |
| Semana 7 | Adapter          | Buró de crédito externo traducido a la interfaz interna |
| Semana 7 | Bridge           | Reportes multiformato (tipo de reporte × formato)       |
| Semana 8 | Composite        | Cartera financiera en árbol con patrimonio neto         |
| Semana 8 | Decorator        | Beneficios opcionales apilables a las cuentas           |
| Semana 9 | Facade           | Ventanilla única del proceso de crédito                 |
| Semana 10| Flyweight        | Ficha comercial compartida por producto financiero      |
| Semana 10| Proxy            | Reporte crediticio con permisos, caché y auditoría      |

Con las semanas 7-10 el proyecto reúne **11 patrones GoF:
creacionales (4)** — Singleton, Factory Method, Abstract Factory, Builder —
y **estructurales (7)** — Adapter, Bridge, Composite, Decorator, Facade,
Flyweight y Proxy, superando el mínimo requerido de 8 patrones con al menos
dos por categoría.

---

# 🔄 Flujo general de una operación

Una operación dentro del sistema puede seguir el siguiente flujo:

```text
Usuario
   │
   ▼
Selecciona una funcionalidad
   │
   ▼
Selecciona canal
(Web / Móvil / Cajero / Sucursal)
   │
   ▼
Abstract Factory crea la familia del canal
   │
   ▼
Singleton FraudDetector analiza la operación
   │
   ├── Operación válida
   │       │
   │       ▼
   │   Se procesa y registra
   │
   └── Operación sospechosa
           │
           ▼
      Se bloquea y genera alerta
```

---

# 📁 Estructura relacionada con los patrones

```text
proyecto/
│
├── singleton.py            (S1: metaclase de instancias únicas)
├── config_manager.py
├── database.py
├── logger.py
├── fraud_detector.py
├── auth_service.py
├── kyc_aml_service.py
│
├── factory_method.py       (S2: familias de tipos de cuenta)
│
├── abstract_factory.py     (S3: familia completa por canal)
│
├── builders.py             (S4: préstamos e inversiones paso a paso)
│
├── adapter.py              (S7: buró de crédito externo → interfaz interna)
├── bridge.py               (S7: reportes tipo × formato)
│
├── composite.py            (S8: cartera financiera en árbol)
├── decorator.py            (S8: beneficios apilables de cuenta)
│
├── facade.py               (S9: ventanilla única del crédito)
│
├── flyweight.py            (S10: ficha comercial compartida)
├── proxy.py                (S10: reporte crediticio protegido)
│
├── app.py                  (rutas Flask que integran todo)
├── templates/              (vistas, incluidas cartera/reportes/reportes crediticios)
└── README.md
```

---

# 🎯 Objetivo del proyecto

El objetivo del Sistema Bancario Core es desarrollar progresivamente un sistema funcional que permita aplicar patrones de diseño en situaciones reales dentro de un contexto bancario.

Cada patrón se incorpora para resolver una necesidad específica:

* **Singleton:** controlar servicios únicos y compartidos.
* **Factory Method:** crear diferentes tipos de cuentas.
* **Abstract Factory:** manejar familias completas según el canal bancario.
* **Builder:** construir productos financieros complejos paso a paso.
* **Adapter:** integrar sistemas externos (buró de crédito) sin acoplarse.
* **Bridge:** desacoplar qué reporte se muestra y en qué formato.
* **Composite:** tratar cuentas, préstamos e inversiones como una cartera.
* **Decorator:** agregar beneficios a una cuenta sin cambiar su clase.
* **Facade:** simplificar el proceso de crédito tras una sola llamada.
* **Flyweight:** compartir la ficha comercial entre miles de productos.
* **Proxy:** proteger, cachear y auditar el acceso al reporte crediticio.

De esta manera, los patrones no se implementan únicamente como ejemplos aislados, sino como parte del funcionamiento real del sistema.

---

# 📚 Documentación de patrones

Cada semana del proyecto incorpora un nuevo patrón de diseño.

Los patrones están documentados:

* En el código mediante comentarios.
* En este README mediante su explicación funcional.
* En las funcionalidades visibles del sistema mediante su integración.

La interfaz gráfica está enfocada en el funcionamiento del sistema bancario, mientras que la implementación de los patrones permanece organizada dentro del código fuente.

```text
SEMANA 1 - SINGLETON
SEMANA 2 - FACTORY METHOD
SEMANA 3 - ABSTRACT FACTORY
SEMANA 4 - BUILDER
SEMANA 7 - ADAPTER / BRIDGE
SEMANA 8 - COMPOSITE / DECORATOR
SEMANA 9 - DECORATOR (PROFUNDIZACION) / FACADE
SEMANA 10 - FLYWEIGHT / PROXY
```

---

## 👩‍💻 Proyecto académico

**Sistema Bancario Core**

Proyecto progresivo orientado a la aplicación práctica de patrones de diseño de software dentro de un sistema bancario.

Cada semana incorpora una nueva solución arquitectónica al sistema, permitiendo que el proyecto evolucione progresivamente mientras se aplican conceptos de diseño y programación orientada a objetos.
