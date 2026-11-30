"""
=================================================================
 SEMANA 15 - PATRON TEMPLATE METHOD (aplicacion: CIERRE DIARIO)
=================================================================
 El cierre del dia del banco es SIEMPRE la misma SECUENCIA de
 pasos: validar prerequisitos, recalcular riesgo, conciliar
 operaciones, generar reporte y notificar. Lo unico que cambia
 entre un cierre estandar y uno regulatorio es COMO se ejecutan
 algunos pasos.

 El TEMPLATE METHOD fija el ESQUELETO del proceso en la clase
 base y deja que las subclases redefinan los pasos concretos
 (y un hook opcional), sin tocar el orden del algoritmo.

 Estructura clasica del patron:
   - Clase abstracta : 'ProcesoCierreDiario' con `ejecutar()`
                       (el metodo plantilla, final).
   - Metodos de paso : 'recalcular_riesgo', 'conciliar',
                       'generar_reporte', 'notificar'.
   - Hook            : 'paso_adicional' (por defecto no hace nada).
   - Subclases       : 'CierreDiarioEstandar', 'CierreDiarioRegulatorio'.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 15) ====
 - Ruta /cumplimiento (app.py): el admin lanza cualquiera de los
   dos cierres; la vista muestra la lista de pasos ejecutados.
=================================================================
"""

from datetime import datetime

from database import Database
from logger import logger
from kyc_aml_service import servicio_cumplimiento
from observer import bus


# =================================================================
# CLASE ABSTRACTA: fija el esqueleto del proceso.
# =================================================================
class ProcesoCierreDiario:
    """La secuencia vive AQUI y las subclases no pueden cambiarla:
    solo personalizan cada paso."""

    nombre = "Cierre diario"

    # ----- METODO PLANTILLA: el esqueleto del algoritmo -----
    def ejecutar(self):
        """Secuencia fija del cierre diario (template method)."""
        pasos = []
        self.validar_prerequisitos(pasos)
        self.recalcular_riesgo(pasos)
        self.conciliar_operaciones(pasos)
        self.generar_reporte(pasos)
        self.paso_adicional(pasos)      # HOOK opcional de la subclase
        self.notificar(pasos)
        return pasos

    # ----- PASOS CONCRETOS COMUNES -----
    def validar_prerequisitos(self, pasos):
        cuentas = Database().consulta_una("SELECT COUNT(*) n FROM cuentas")["n"]
        if cuentas == 0:
            raise RuntimeError("No hay cuentas para cerrar el dia")
        pasos.append(("1. Prerequisitos", "OK", f"{cuentas} cuentas activas en el sistema"))

    def recalcular_riesgo(self, pasos):
        servicio_cumplimiento.recalcular_clientes()
        pasos.append(("2. Riesgo AML", "OK", "Riesgo recalculado para todos los clientes"))

    def conciliar_operaciones(self, pasos):
        filas = Database().consulta_una(
            "SELECT COUNT(*) n FROM transacciones WHERE fecha LIKE ?",
            (datetime.now().strftime("%Y-%m-%d") + "%",),
        )
        pasos.append(("3. Conciliacion", "OK", f"{filas['n']} operaciones registradas hoy"))

    def notificar(self, pasos):
        # SEMANA 14 - OBSERVER: el cierre tambien es un evento del bus.
        bus.publicar("CIERRE_DIARIO", {"proceso": self.nombre, "fecha": pasos[-1][2]})
        pasos.append(("5. Notificacion", "OK", f"Evento CIERRE_DIARIO publicado por {self.nombre}"))

    # ----- PASOS QUE LA SUBCLASE PERSONALIZA -----
    def generar_reporte(self, pasos):
        raise NotImplementedError

    def paso_adicional(self, pasos):
        """Hook por defecto: no hace nada (paso 4 de la plantilla)."""


# =================================================================
# SUBCLASE 1: cierre estandar (reporte de saldos).
# =================================================================
class CierreDiarioEstandar(ProcesoCierreDiario):
    """Cierre operativo del dia: resumen de saldos del banco."""

    nombre = "Cierre diario ESTANDAR"

    def generar_reporte(self, pasos):
        fila = Database().consulta_una(
            "SELECT COUNT(*) n, COALESCE(SUM(saldo),0) t FROM cuentas"
        )
        pasos.append((
            "4. Reporte", "OK",
            f"Saldos consolidados: {fila['n']} cuentas por {fila['t']:.2f}",
        ))


# =================================================================
# SUBCLASE 2: cierre regulatorio (reporte AML + alertas) y hook.
# =================================================================
class CierreDiarioRegulatorio(ProcesoCierreDiario):
    """Cierre para el area de cumplimiento: ademas del reporte de
    saldos incluye el detalle de clientes de riesgo y usa el HOOK
    para revisar las alertas de fraude sin cerrar."""

    nombre = "Cierre diario REGULATORIO"

    def generar_reporte(self, pasos):
        fila = Database().consulta_una(
            "SELECT COUNT(*) n, COALESCE(SUM(saldo),0) t FROM cuentas"
        )
        pasos.append((
            "4. Reporte", "OK",
            f"Saldos consolidados: {fila['n']} cuentas por {fila['t']:.2f}",
        ))
        riesgosos = Database().consultar(
            "SELECT nombre, aml_riesgo FROM clientes WHERE aml_riesgo IN ('MEDIO','ALTO') ORDER BY id"
        )
        detalle = ", ".join(f"{c['nombre']} ({c['aml_riesgo']})" for c in riesgosos) or "ninguno"
        pasos.append((
            "4b. Reporte AML", "OK", f"Clientes de riesgo: {detalle}",
        ))

    def paso_adicional(self, pasos):
        # HOOK: solo el cierre regulatorio revisa las alertas pendientes.
        pendientes = Database().consulta_una(
            "SELECT COUNT(*) n FROM alertas_fraude WHERE estado = 'NO_REVISADA'"
        )["n"]
        pasos.append((
            "4c. Hook (alertas)", "OK",
            f"{pendientes} alertas de fraude sin revisar (quedan abiertas)",
        ))
