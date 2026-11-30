# Documentación del Sistema Bancario Core

La documentación detallada está separada en un archivo por cada semana del
proyecto progresivo. En la interfaz gráfica **no se muestran los patrones**:
estos viven en el código con comentarios `SEMANA X - PATRON`.

## Documentación semanal

| Semana | Patrón | Documento |
|---|---|---|
| 1 | Singleton | [Semana_1_Singleton.docx](CORTE1/Semana_1_Singleton.docx) |
| 2 | Factory Method | [Semana_2_FactoryMethod.docx](CORTE1/Semana_2_FactoryMethod.docx) |
| 3 | Abstract Factory | [Semana_3_Abstract_Factory.docx](CORTE1/Semana_3_Abstract_Factory.docx) |
| 4 | Builder | [Semana_4_Builder.docx](CORTE1/Semana_4_Builder.docx) |
| 7 | Adapter / Bridge | [Semana_7_Adapter_Bridge.md](CORTE2/Semana_7_Adapter_Bridge.md) |
| 8 | Composite / Decorator | [Semana_8_Composite_Decorator.md](CORTE2/Semana_8_Composite_Decorator.md) |
| 9 | Decorator (profundización) / Facade | [Semana_9_Decorador_Facade.md](CORTE2/Semana_9_Decorador_Facade.md) |
| 10 | Flyweight / Proxy | [Semana_10_Flyweight_Proxy.md](CORTE2/Semana_10_Flyweight_Proxy.md) |
| 12 | Comportamiento (introducción) | [Semana_12_Comportamiento.md](CORTE2/Semana_12_Comportamiento.md) |
| 13 | Iterator / Mediator / Memento | [Semana_13_Iterator_Mediator_Memento.md](CORTE2/Semana_13_Iterator_Mediator_Memento.md) |
| 14 | Observer / State / Visitor | [Semana_14_Observer_State_Visitor.md](CORTE2/Semana_14_Observer_State_Visitor.md) |
| 15 | Command / Strategy / Template Method | [Semana_15_Command_Strategy_TemplateMethod.md](CORTE2/Semana_15_Command_Strategy_TemplateMethod.md) |

Con las semanas 12-15 el sistema reúne **20 patrones GoF**: 4 creacionales
(Singleton, Factory Method, Abstract Factory, Builder), 7 estructurales
(Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy) y 9 de
comportamiento (Iterator, Mediator, Memento, Observer, State, Visitor,
Command, Strategy, Template Method). Solo faltan Prototype, Chain of
Responsability e Interpreter para el catálogo completo.

Cada archivo explica el patrón trabajado, dónde está en el código, qué hace
dentro del sistema, las páginas relacionadas y cómo probarlo.

---

# Anexo — Funciones de la página (resumen general)

| Página | Quién la usa | Qué hace |
|---|---|---|
| **Login** (`/login`) | Todos | Ingreso con usuario y contraseña. |
| **Registro** (`/registro`) | Público | Abre ficha de cliente (KYC/AML automático) + credenciales. |
| **Dashboard** (`/`) | Todos | Contadores, alertas pendientes, últimos préstamos e inversiones. |
| **Mi ficha / Clientes** (`/clientes`) | Todos | Ficha financiera con KYC y riesgo AML + reporte crediticio protegido. (Semana 10 - Proxy) |
| **Cuentas** (`/cuentas`) | Todos | Crear y listar cuentas con beneficios opcionales y estado del ciclo de vida con transiciones válidas. (Semanas 2 + 3 + 8 + 10 + 14 State) |
| **Transacciones** (`/transacciones`) | Todos | Depósitos, retiros y transferencias con fraude en tiempo real, filtro/paginación del historial y deshacer última operación. (Semanas 1 + 3 + 13 Mediator/Memento/Iterator + 14 State) |
| **Préstamos** (`/prestamos`) | Todos | Solicitud con evaluación integral paso a paso y tasa personalizada por estrategia. (Semanas 1 + 4 + 7 + 9 + 15 Strategy) |
| **Inversiones** (`/inversiones`) | Todos | Crear inversiones por perfil de riesgo. (Semana 4) |
| **Cartera** (`/cartera`) | Todos | Árbol de productos con patrimonio neto, recorrido con iterador y análisis de visitantes (impuesto, riesgo, informe). (Semanas 8 Composite + 13 Iterator + 14 Visitor) |
| **Operaciones** (`/operaciones`) | Todos | Cola de comandos: enclar operaciones, ejecutar en lote y deshacer el último comando aprobado. (Semanas 15 Command + 13 Mediator/Memento + 14 Observer) |
| **Observador** (`/observador`) | Todos | Bus de eventos: suscribir/quitar oyentes en caliente e historial de eventos publicados. (Semana 14 - Observer) |
| **Reportes** (`/reportes`) | Todos | Reporte elegido en cualquier formato: tipo × formato. (Semana 7 - Bridge) |
| **Fraude** (`/fraude`) | Todos | Alertas de fraude; marcarlas como revisadas. (Semana 1) |
| **Cumplimiento** (`/cumplimiento`) | Solo ADMIN | Tablero KYC/AML, recálculo de riesgo y cierre diario con variantes ESTANDAR/REGULATORIO. (Semanas 1 + 15 Template Method) |
| **Panel admin** (`/admin`) | Solo ADMIN | Crear usuarios, cambiar roles, activar/desactivar. |

**Roles:** `ADMIN` administra el sistema y ve todo; `CLIENTE` solo ve y opera su
propia cartera.
