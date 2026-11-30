"""
=================================================================
 SEMANA 14 - PATRON OBSERVER (aplicacion: BUS DE EVENTOS BANCARIO)
=================================================================
 Una operacion bancaria interesa a MUCHOS actores a la vez:
 notificaciones al cliente, auditoria interna, recalcular el
 riesgo AML, el panel de fraude... Acoplar la operacion a cada
 uno haria el codigo rigido: agregar un nuevo "oyente" exigiria
 tocar la transaccion.

 El OBSERVER invierte la dependencia: los sujetos interesados se
 SUSCRIBEN al bus y el bus les avisa cuando ocurre un evento.

 Estructura clasica del patron:
   - Sujeto (observable) : 'BusEventos' (singleton, tabla de
                           suscripciones + historial).
   - Observador (base)   : 'Observador' con `actualizar()`.
   - Observadores        : 'ObservadorNotificaciones',
                           'ObservadorAuditoria', 'ObservadorRiesgoAML',
                           'ObservadorFraude'.
   - Suscripcion dinamica: la ruta /observador permite suscribir y
                           quitar oyentes en caliente.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 14) ====
 - El MEDIADOR (semana 13) publica los eventos por el bus.
 - Ruta /observador: panel de suscriptores + historial de eventos.
=================================================================
"""

from collections import deque
from datetime import datetime

from singleton import SingletonMeta
from database import Database
from logger import logger


# =================================================================
# SUJETO / BUS: unico canal por el que circulan los eventos.
# =================================================================
class BusEventos(metaclass=SingletonMeta):
    """Sujeto observable: registra suscripciones por tipo de evento
    y publica avisos a todos los oyentes activos."""

    def __init__(self):
        # Solo se inicializa una vez (Singleton).
        self._suscripciones = {}   # {evento: [Observador, ...]}
        self._historial = deque(maxlen=200)

    def suscribir(self, evento, observador):
        self._suscripciones.setdefault(evento, []).append(observador)
        logger.info(f"[OBSERVER] {observador.nombre} suscrito a '{evento}'")

    def quitar(self, evento, observador):
        oyentes = self._suscripciones.get(evento, [])
        if observador in oyentes:
            oyentes.remove(observador)
            logger.info(f"[OBSERVER] {observador.nombre} quitado de '{evento}'")
            return True
        return False

    def publicar(self, evento, datos=None):
        """Notifica el evento a TODOS los oyentes suscritos."""
        aviso = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "evento": evento,
            "datos": dict(datos or {}),
        }
        self._historial.appendleft(aviso)
        for observador in self._suscripciones.get(evento, []):
            observador.actualizar(evento, aviso["datos"])
        return aviso

    # ----- Consultas para la interfaz grafica -----
    def suscriptores(self, evento):
        return list(self._suscripciones.get(evento, []))

    def eventos(self, limite=20):
        return list(self._historial)[:limite]


# =================================================================
# OBSERVADOR base: contrato de los oyentes.
# =================================================================
class Observador:
    """Cada oyente decide QUE hacer con el evento. El emisor no
    conoce la respuesta concreta (bajo acoplamiento)."""

    nombre = "Observador"

    def actualizar(self, evento, datos):
        raise NotImplementedError


# =================================================================
# OBSERVADORES CONCRETOS
# =================================================================
class ObservadorNotificaciones(Observador):
    """Registra en el log cada evento del bus (trazabilidad)."""

    nombre = "Notificaciones"

    def actualizar(self, evento, datos):
        logger.evento(f"EVENTO-{evento}", str(datos))


class ObservadorAuditoria(Observador):
    """Guarda la operacion en una bitacora persistente (auditoria
    interna independiente del canal usado)."""

    nombre = "Auditoria"

    def actualizar(self, evento, datos):
        Database().ejecutar(
            "INSERT INTO bitacora_auditoria(evento, numero_cuenta, tipo, monto, detalle, fecha) "
            "VALUES (?,?,?,?,?,?)",
            (
                evento, datos.get("numero_cuenta", "-"), datos.get("tipo", "-"),
                datos.get("monto", 0.0), str(datos),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )


class ObservadorRiesgoAML(Observador):
    """Recalcula el riesgo AML del cliente cuando la operacion es
    grande: la ficha puede subir de BAJO a MEDIO/ALTO en caliente."""

    nombre = "RiesgoAML"
    UMBRAL = 5000.0

    def actualizar(self, evento, datos):
        if evento != "TRANSACCION" or datos.get("monto", 0) < self.UMBRAL:
            return
        cuenta_id = datos.get("cuenta_id")
        fila = Database().consulta_una(
            "SELECT cl.id AS cliente_id, cl.aml_riesgo FROM cuentas c "
            "JOIN clientes cl ON cl.id = c.cliente_id WHERE c.id = ?",
            (cuenta_id,),
        )
        if fila and fila["aml_riesgo"] == "BAJO":
            Database().ejecutar(
                "UPDATE clientes SET aml_riesgo = 'MEDIO' WHERE id = ?",
                (fila["cliente_id"],),
            )
            logger.advertir(
                f"[OBSERVER-RiesgoAML] Cliente {fila['cliente_id']} "
                f"sube a riesgo MEDIO por operacion de {datos['monto']:.2f}"
            )


class ObservadorFraude(Observador):
    """Lleva un contador de operaciones grandes: si se acumulan
    demasiado seguido emite una alerta preventiva."""

    nombre = "Fraude"
    UMBRAL = 4000.0

    def __init__(self):
        self.contador_grandes = 0

    def actualizar(self, evento, datos):
        if evento == "TRANSACCION" and datos.get("monto", 0) >= self.UMBRAL:
            self.contador_grandes += 1
            logger.advertir(
                f"[OBSERVER-Fraude] Operacion grande #{self.contador_grandes}: "
                f"{datos['tipo']} {datos['monto']:.2f} en {datos.get('numero_cuenta')}"
            )


# Bus unico del sistema.
bus = BusEventos()

# Oyentes base registrados al arrancar (suscripcion inicial).
_observador_notificaciones = ObservadorNotificaciones()
_observador_auditoria = ObservadorAuditoria()
_observador_riesgo = ObservadorRiesgoAML()
_observador_fraude = ObservadorFraude()

bus.suscribir("TRANSACCION", _observador_notificaciones)
bus.suscribir("TRANSACCION", _observador_auditoria)
bus.suscribir("TRANSACCION", _observador_riesgo)
bus.suscribir("TRANSACCION", _observador_fraude)

# Oyentes que la interfaz puede suscribir/quitar en caliente.
OBSERVADORES_DISPONIBLES = {
    "Notificaciones": _observador_notificaciones,
    "Auditoria": _observador_auditoria,
    "RiesgoAML": _observador_riesgo,
    "Fraude": _observador_fraude,
}
