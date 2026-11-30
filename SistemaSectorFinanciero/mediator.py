"""
=================================================================
 SEMANA 13 - PATRON MEDIATOR (aplicacion: OPERACION MULTICANAL)
=================================================================
 Procesar una transaccion exige coordinar VARIOS componentes que
 ya no pueden hablarse entre si de forma directa:
   - el detector de fraude (singleton, semana 1),
   - el gestor de mementos para poder deshacer (semana 13),
   - el ajuste de saldos en la base de datos,
   - el registro de la operacion,
   - el bus de eventos para los observadores (semana 14).

 Si cada componente llamara a los demas, la red de dependencias
 seria imposible de mantener. El MEDIATOR centraliza la
 comunicacion: los colegas solo conocen al mediador.

 Estructura clasica del patron:
   - Mediador  : 'MediadorBancario' (singleton).
   - Colegas   : FraudDetector, GestorMementos, BusEventos,
                 Database (los colegas no se conocen entre si).

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 13) ====
 - banco_service.procesar_transaccion(): una sola llamada al
   mediador coordina TODO el flujo multicanal.
 - Los COMANDOS (semana 15) ejecutan sus operaciones tambien a
   traves del mediador.
=================================================================
"""

from datetime import datetime

from singleton import SingletonMeta
from database import Database
from logger import logger
from fraud_detector import detector_fraude
from memento import gestor_mementos
from observer import bus


class MediadorBancario(metaclass=SingletonMeta):
    """Centro de coordinacion de las operaciones bancarias."""

    def __init__(self):
        # Solo se inicializa una vez (Singleton).
        self._fraude = detector_fraude        # colega 1
        self._mementos = gestor_mementos      # colega 2
        self._bus = bus                       # colega 3

    # ------------------------------------------------------------------
    def coordinar_transaccion(self, cuenta, tipo, monto, cuenta_destino, canal, cliente):
        """Flujo completo de una operacion, coordinando a los colegas:
        1) MEMENTO  : foto del saldo por si hay que deshacer.
        2) FRAUDE   : el singleton decide aprobar o bloquear.
        3) SALDOS   : ajusta origen y destino.
        4) REGISTRO : guarda la operacion en el historial.
        5) OBSERVER : publica el evento 'TRANSACCION' en el bus.
        """
        # ---- 1. MEMENTO (semana 13): guardar foto ANTES de mover saldos ----
        self._mementos.guardar(cuenta)

        # ---- 2. FRAUDE (semana 1): decision en tiempo real ----
        decision, motivo, _nivel = self._fraude.analizar(
            cuenta, tipo, monto, cuenta_destino, cliente
        )
        if decision == "BLOQUEAR":
            self._registrar(cuenta, tipo, monto, cuenta_destino, canal, "BLOQUEADA")
            mensaje = f"Operacion BLOQUEADA: {motivo}"
            self._publicar(cuenta, tipo, monto, cuenta_destino, canal, "BLOQUEADA")
            return {"ok": False, "mensaje": mensaje, "motivo": motivo}

        # ---- 3. SALDOS: el mediador es quien mueve el dinero ----
        if tipo == "RETIRO":
            self._ajustar_saldo(cuenta, -monto)
        elif tipo == "DEPOSITO":
            self._ajustar_saldo(cuenta, monto)
        elif tipo == "TRANSFERENCIA":
            self._ajustar_saldo(cuenta, -monto)
            self._ajustar_saldo_destino(cuenta_destino, monto)

        # ---- 4. REGISTRO ----
        self._registrar(cuenta, tipo, monto, cuenta_destino, canal, "APROBADA")
        logger.evento("MEDIATOR", f"{tipo} {monto:.2f} canal={canal} estado=APROBADA")

        # ---- 5. OBSERVER (semana 14): aviso a los oyentes suscritos ----
        self._publicar(cuenta, tipo, monto, cuenta_destino, canal, "APROBADA")
        return {
            "ok": True,
            "mensaje": f"Transaccion {tipo} de {monto:.2f} registrada con exito.",
            "motivo": None,
        }

    # ------------------------------------------------------------------
    def deshacer_ultima(self, numero_cuenta):
        """Deshacer via MEMENTO: el mediador pide al gestor revertir."""
        memento = self._mementos.deshacer(numero_cuenta)
        if memento is None:
            return None
        # Evento aparte: el undo no es una transaccion y no debe
        # reaccionar en los oyentes de 'TRANSACCION'.
        self._bus.publicar("DES_HACER", {
            "monto": memento.saldo,
            "numero_cuenta": numero_cuenta,
            "canal": "SISTEMA",
        })
        return memento

    # ------------------------------------------------------------------
    def _publicar(self, cuenta, tipo, monto, destino, canal, estado):
        self._bus.publicar("TRANSACCION", {
            "cuenta_id": cuenta["id"],
            "numero_cuenta": cuenta["numero"],
            "tipo": tipo,
            "monto": monto,
            "cuenta_destino": destino,
            "canal": canal,
            "estado": estado,
        })

    def _registrar(self, cuenta, tipo, monto, destino, canal, estado):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        Database().ejecutar(
            "INSERT INTO transacciones(cuenta_id, numero_cuenta, tipo, monto, cuenta_destino, canal, estado, fecha) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (cuenta["id"], cuenta["numero"], tipo, monto, destino, canal, estado, fecha),
        )

    def _ajustar_saldo(self, cuenta, delta):
        if not isinstance(cuenta, dict):
            cuenta = dict(cuenta)  # sqlite3.Row no permite asignacion
        nuevo = cuenta["saldo"] + delta
        Database().ejecutar(
            "UPDATE cuentas SET saldo = ? WHERE id = ?", (nuevo, cuenta["id"])
        )
        cuenta["saldo"] = nuevo

    def _ajustar_saldo_destino(self, numero_destino, monto):
        destino = Database().consulta_una(
            "SELECT * FROM cuentas WHERE numero = ?", (numero_destino,)
        )
        if destino:
            self._ajustar_saldo(destino, monto)


mediador = MediadorBancario()
