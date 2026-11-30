"""
=================================================================
 SEMANA 15 - PATRON COMMAND (aplicacion: COLA DE OPERACIONES)
=================================================================
 Una operacion bancaria puede ENCOLARSE (para procesarse en
 lote al final del dia), REGISTRARSE en el historial y
 DESHACERSE. Con funciones sueltas todo eso se pierde: con
 COMANDOS, cada operacion es un OBJETO que sabe ejecutarse,
 describirse y revertirse.

 Estructura clasica del patron:
   - Comando  : 'ComandoBancario' (contrato ejecutar/deshacer).
   - Comandos : 'ComandoDeposito', 'ComandoRetiro',
                'ComandoTransferencia'.
   - Invoker  : 'ColaComandos' (guarda la cola y el historial,
                dispara la ejecucion y el deshacer).
   - Receptor : 'MediadorBancario' (semana 13) hace el trabajo real.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 15) ====
 - Ruta /operaciones: se encolan comandos, se ejecuta la cola y
   se puede deshacer el ultimo comando ejecutado (via MEMENTO).
=================================================================
"""

from datetime import datetime

from database import Database
from logger import logger
from mediator import mediador


# =================================================================
# COMANDO base: contrato del patron.
# =================================================================
class ComandoBancario:
    """Cada comando ENCASULA una operacion: datos + accion +
    reversal. El invoker lo trata a todos por igual."""

    tipo = "OPERACION"

    def __init__(self, fila_cuenta, monto, cuenta_destino=None, canal="OPERACIONES"):
        self._cuenta = dict(fila_cuenta)
        self._monto = float(monto)
        self._destino = cuenta_destino
        self._canal = canal
        self._creado = datetime.now().strftime("%H:%M:%S")

    # ----- acciones del patron -----
    def ejecutar(self):
        """Valida el negocio y delega al RECEPTOR (mediator)."""
        raise NotImplementedError

    def deshacer(self):
        """Revierte via MEMENTO (semana 13) del mediador."""
        memento = mediador.deshacer_ultima(self._cuenta["numero"])
        logger.evento("COMMAND", f"Deshacer {self.descripcion()}: "
                                 f"{'OK' if memento else 'sin memento previo'}")
        return memento is not None

    def descripcion(self):
        destino = f" -> {self._destino}" if self._destino else ""
        return (f"[{self._creado}] {self.tipo} {self._monto:.2f} "
                f"en {self._cuenta['numero']}{destino}")

    def _cliente(self):
        """Ficha KYC del titular (para las reglas de fraude del mediador)."""
        return Database().consulta_una(
            "SELECT * FROM clientes WHERE id = ?", (self._cuenta["cliente_id"],)
        )


# =================================================================
# COMANDOS CONCRETOS (uno por tipo de operacion)
# =================================================================
class ComandoDeposito(ComandoBancario):
    tipo = "DEPOSITO"

    def ejecutar(self):
        if self._monto <= 0:
            return False, "El deposito necesita un monto mayor a cero"
        resultado = mediador.coordinar_transaccion(
            self._cuenta, self.tipo, self._monto, "-", self._canal, self._cliente()
        )
        return resultado["ok"], resultado["mensaje"]


class ComandoRetiro(ComandoBancario):
    tipo = "RETIRO"

    def ejecutar(self):
        if self._monto <= 0:
            return False, "El retiro necesita un monto mayor a cero"
        if self._cuenta["saldo"] < self._monto:
            return False, (f"Saldo insuficiente: {self._cuenta['saldo']:.2f} "
                           f"< {self._monto:.2f}")
        resultado = mediador.coordinar_transaccion(
            self._cuenta, self.tipo, self._monto, "-", self._canal, self._cliente()
        )
        return resultado["ok"], resultado["mensaje"]


class ComandoTransferencia(ComandoBancario):
    tipo = "TRANSFERENCIA"

    def ejecutar(self):
        if self._monto <= 0:
            return False, "La transferencia necesita un monto mayor a cero"
        if not self._destino or self._destino == self._cuenta["numero"]:
            return False, "Cuenta destino invalida"
        destino = Database().consulta_una(
            "SELECT * FROM cuentas WHERE numero = ?", (self._destino,)
        )
        if destino is None:
            return False, f"Cuenta destino {self._destino} no existe"
        if self._cuenta["saldo"] < self._monto:
            return False, (f"Saldo insuficiente: {self._cuenta['saldo']:.2f} "
                           f"< {self._monto:.2f}")
        resultado = mediador.coordinar_transaccion(
            self._cuenta, self.tipo, self._monto, self._destino,
            self._canal, self._cliente()
        )
        return resultado["ok"], resultado["mensaje"]


def armar_comando(tipo, fila_cuenta, monto, cuenta_destino=None):
    """FABRICA simple de comandos (la cola no conoce clases concretas)."""
    comandos = {
        "DEPOSITO": ComandoDeposito,
        "RETIRO": ComandoRetiro,
        "TRANSFERENCIA": ComandoTransferencia,
    }
    clase = comandos.get(tipo)
    if clase is None:
        raise ValueError(f"Tipo de comando desconocido: {tipo}")
    return clase(fila_cuenta, monto, cuenta_destino)


# =================================================================
# INVOKER: la cola que dispara los comandos y guarda el historial.
# =================================================================
class ColaComandos:
    """Invoker del patron: no sabe COMO trabaja cada comando, solo
    cuando ejecutarlo y cuando deshacerlo."""

    def __init__(self):
        self._pendientes = []      # comandos en espera de ejecucion
        self._ejecutados = []      # [(comando, ok, mensaje), ...]

    def encolar(self, comando):
        self._pendientes.append(comando)
        logger.info(f"[COMMAND] Encolado: {comando.descripcion()}")

    def ejecutar_cola(self):
        """Procesa la cola en orden FIFO y devuelve los resultados."""
        resultados = []
        while self._pendientes:
            comando = self._pendientes.pop(0)
            ok, mensaje = comando.ejecutar()
            self._ejecutados.append((comando, ok, mensaje))
            resultados.append((comando, ok, mensaje))
        return resultados

    def deshacer_ultimo(self):
        """Deshace el ultimo comando APROBADO del historial."""
        for indice in range(len(self._ejecutados) - 1, -1, -1):
            comando, ok, _mensaje = self._ejecutados[indice]
            if ok and comando.deshacer():
                self._ejecutados.append((comando, False, "REVERTIDO por el usuario"))
                return comando
        return None

    # ----- consultas para la interfaz grafica -----
    def pendientes(self):
        return [(c.descripcion(), c.tipo) for c in self._pendientes]

    def ejecutados(self):
        return [
            (c.descripcion(), ok, mensaje)
            for (c, ok, mensaje) in self._ejecutados[-15:]
        ]


# Invoker unico de la aplicacion (la cola vive durante la sesion).
cola_comandos = ColaComandos()
