"""
=================================================================
 SEMANA 13 - PATRON MEMENTO (aplicacion: DESHACER TRANSACCIONES)
=================================================================
 En un banco un error en una operacion debe poder REVERTIRSE sin
 exponer el estado interno de la cuenta. El MEMENTO captura y
 restaura el estado de un objeto (el saldo de una cuenta) sin
 violar su encapsulamiento.

 Estructura clasica del patron:
   - Memento   : 'MementoSaldo' (foto inmutable del saldo).
   - Originator: 'OriginadorCuenta' (crea y restaura mementos).
   - Caretaker : 'GestorMementos' (pila de mementos por cuenta;
                 nunca mira el contenido, solo los guarda).

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 13) ====
 - El MEDIADOR (semana 13) guarda un memento ANTES de mover saldos.
 - Ruta /transacciones (POST accion=deshacer): revierte la ultima
   operacion de una cuenta usando el memento guardado.
 - Los COMANDOS (semana 15) usan el mismo gestor para su undo.
=================================================================
"""

from datetime import datetime

from database import Database
from logger import logger


# =================================================================
# MEMENTO: foto INMUTABLE del estado de una cuenta.
# =================================================================
class MementoSaldo:
    """No expone metodos de escritura: solo lectura. El cuidado del
    encapsulamiento es lo que distingue al Memento de un clon."""

    def __init__(self, numero, saldo, fecha, transaccion_id=None):
        self._numero = numero
        self._saldo = saldo
        self._fecha = fecha
        self._transaccion_id = transaccion_id

    @property
    def numero(self):
        return self._numero

    @property
    def saldo(self):
        return self._saldo

    @property
    def fecha(self):
        return self._fecha

    @property
    def transaccion_id(self):
        return self._transaccion_id

    def describir(self):
        return f"Memento de {self._numero} ({self._fecha}): saldo {self._saldo:.2f}"


# =================================================================
# ORIGINATOR: quien CREA y RESTAURA los mementos (la cuenta).
# =================================================================
class OriginadorCuenta:
    """Envuelve la fila de la BD y sabe hacerse una foto y volver
    atras. Al restaurar, ademas marca la transaccion como REVERTIDA."""

    def __init__(self, fila_cuenta):
        self._fila = dict(fila_cuenta)

    # ----- creacion del memento -----
    def crear_memento(self):
        ultima = Database().consulta_una(
            "SELECT id FROM transacciones WHERE numero_cuenta = ? AND estado = 'APROBADA' "
            "ORDER BY id DESC LIMIT 1",
            (self._fila["numero"],),
        )
        return MementoSaldo(
            numero=self._fila["numero"],
            saldo=self._fila["saldo"],
            fecha=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            transaccion_id=ultima["id"] if ultima else None,
        )

    # ----- restauracion del memento -----
    def restaurar(self, memento):
        Database().ejecutar(
            "UPDATE cuentas SET saldo = ? WHERE numero = ?",
            (memento.saldo, memento.numero),
        )
        if memento.transaccion_id:
            Database().ejecutar(
                "UPDATE transacciones SET estado = 'REVERTIDA' WHERE id = ?",
                (memento.transaccion_id,),
            )
        self._fila["saldo"] = memento.saldo
        logger.evento("MEMENTO", f"Restaurado {memento.numero} a saldo {memento.saldo:.2f}")


# =================================================================
# CARETAKER: guarda los mementos SIN conocer su contenido.
# =================================================================
class GestorMementos:
    """Pila de mementos por numero de cuenta (maximo 5 por cuenta)."""

    MAXIMO_POR_CUENTA = 5

    def __init__(self):
        self._pila = {}   # {numero_cuenta: [MementoSaldo, ...]}

    def guardar(self, fila_cuenta):
        """El originador crea su foto y el caretaker la almacena."""
        memento = OriginadorCuenta(fila_cuenta).crear_memento()
        historial = self._pila.setdefault(memento.numero, [])
        historial.append(memento)
        if len(historial) > self.MAXIMO_POR_CUENTA:
            historial.pop(0)     # se descartan las fotos mas viejas
        logger.info(f"[MEMENTO] Guardado: {memento.describir()}")
        return memento

    def deshacer(self, numero_cuenta):
        """Saca el ultimo memento de la cuenta y lo restaura."""
        historial = self._pila.get(numero_cuenta)
        if not historial:
            return None
        memento = historial.pop()
        cuenta = Database().consulta_una(
            "SELECT * FROM cuentas WHERE numero = ?", (numero_cuenta,)
        )
        if cuenta is None:
            return None
        OriginadorCuenta(cuenta).restaurar(memento)
        return memento

    def pendientes(self):
        """Mementos disponibles por cuenta (para la interfaz)."""
        return {numero: len(historial) for numero, historial in self._pila.items()}


# Caretaker unico para toda la aplicacion (pila global).
gestor_mementos = GestorMementos()
