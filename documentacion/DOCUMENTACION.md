# Documentación del Sistema Bancario Core

La documentación detallada está separada en un archivo por cada semana del
proyecto progresivo. En la interfaz gráfica **no se muestran los patrones**:
estos viven en el código con comentarios `SEMANA X - PATRON`.

## Documentación semanal

| Semana | Patrón | Documento |
|---|---|---|
| 1 | Singleton | [Semana_1_Singleton.md](documentacion/Semana_1_Singleton.md) |
| 2 | Factory Method | [Semana_2_Factory_Method.md](documentacion/Semana_2_Factory_Method.md) |
| 3 | Abstract Factory | [Semana_3_Abstract_Factory.md](documentacion/Semana_3_Abstract_Factory.md) |
| 4 | Builder | [Semana_4_Builder.md](documentacion/Semana_4_Builder.md) |
| 7 | Adapter / Bridge | [Semana_7_Adapter_Bridge.md](documentacion/Semana_7_Adapter_Bridge.md) |
| 8 | Composite / Decorator | [Semana_8_Composite_Decorator.md](documentacion/Semana_8_Composite_Decorator.md) |
| 9 | Decorator (profundización) / Facade | [Semana_9_Decorador_Facade.md](documentacion/Semana_9_Decorador_Facade.md) |
| 10 | Flyweight / Proxy | [Semana_10_Flyweight_Proxy.md](documentacion/Semana_10_Flyweight_Proxy.md) |

Con las semanas 7-10 el sistema reúne **11 patrones GoF**: 4 creacionales
(Singleton, Factory Method, Abstract Factory, Builder) y 7 estructurales
(Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy). Faltan
las semanas futuras de patrones de comportamiento.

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
| **Cuentas** (`/cuentas`) | Todos | Crear y listar cuentas con beneficios opcionales. (Semanas 2 + 3 + 8 + 10) |
| **Transacciones** (`/transacciones`) | Todos | Depósitos, retiros y transferencias con fraude en tiempo real. (Semana 1 + 3) |
| **Préstamos** (`/prestamos`) | Todos | Solicitud con evaluación integral paso a paso. (Semanas 1 + 4 + 7 + 9) |
| **Inversiones** (`/inversiones`) | Todos | Crear inversiones por perfil de riesgo. (Semana 4) |
| **Cartera** (`/cartera`) | Todos | Árbol de productos del cliente con patrimonio neto. (Semana 8 - Composite) |
| **Reportes** (`/reportes`) | Todos | Reporte elegido en cualquier formato: tipo × formato. (Semana 7 - Bridge) |
| **Fraude** (`/fraude`) | Todos | Alertas de fraude; marcarlas como revisadas. (Semana 1) |
| **Cumplimiento** (`/cumplimiento`) | Solo ADMIN | Tablero KYC/AML y recálculo de riesgo. |
| **Panel admin** (`/admin`) | Solo ADMIN | Crear usuarios, cambiar roles, activar/desactivar. |

**Roles:** `ADMIN` administra el sistema y ve todo; `CLIENTE` solo ve y opera su
propia cartera.
