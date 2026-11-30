"""
=================================================================
 SEMANA 14 - PATRON STATE (aplicacion: CICLO DE VIDA DE LA CUENTA)
=================================================================
 Una cuenta no siempre esta igual: ACTIVA, EN_REVISION, BLOQUEADA
 o CERRADA. En cada estado cambia QUE se puede hacer y HACIA que
 otros estados se puede pasar. Programar eso con if/else en cada
 pantalla termina en reglas duplicadas e inconsistentes.

 El STATE convierte cada estado en una CLASE: la cuenta delega en
 el objeto estado el "permitir" y las transiciones validas, y al
 cambiar de estado simplemente cambia de objeto.

 Estructura clasica del patron:
   - Contexto : 'CuentaEstado' (guarda el estado actual).
   - Estado   : 'EstadoCuenta' (interfaz comun).
   - Estados  : 'EstadoActiva', 'EstadoEnRevision', 'EstadoBloqueada',
                'EstadoCerrada'.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 14) ====
 - Ruta /transacciones: antes de operar se pregunta al ESTADO si
   la operacion esta permitida.
 - Ruta /cuentas/<id>/estado: transiciones validas desde el estado
   actual (la vista solo ofrece las que el estado autoriza).
=================================================================
"""

from database import Database
from logger import logger


# =================================================================
# ESTADO: interfaz comun de todos los estados de cuenta.
# =================================================================
class EstadoCuenta:
    nombre = "ESTADO"

    def permitir_transaccion(self, tipo):
        """Devuelve (permitido, motivo)."""
        raise NotImplementedError

    def transiciones(self):
        """Estados hacia los que SE PUEDE pasar desde aqui."""
        raise NotImplementedError


# =================================================================
# ESTADOS CONCRETOS
# =================================================================
class EstadoActiva(EstadoCuenta):
    """Cuenta operativa: permite todo y puede pasar a revision,
    bloqueo o cierre."""

    nombre = "ACTIVA"

    def permitir_transaccion(self, tipo):
        return True, None

    def transiciones(self):
        return ["EN_REVISION", "BLOQUEADA", "CERRADA"]


class EstadoEnRevision(EstadoCuenta):
    """En revision (por KYC/AML o reclamo): solo se permiten
    depósitos; retiros y transferencias quedan congelados."""

    nombre = "EN_REVISION"

    def permitir_transaccion(self, tipo):
        if tipo == "DEPOSITO":
            return True, None
        return False, "Cuenta EN_REVISION: solo se permiten depositos"

    def transiciones(self):
        return ["ACTIVA", "BLOQUEADA", "CERRADA"]


class EstadoBloqueada(EstadoCuenta):
    """Bloqueada (fraude / medida cautelar): ninguna operacion
    entra ni sale. Solo puede pasar a revision o cierre."""

    nombre = "BLOQUEADA"

    def permitir_transaccion(self, tipo):
        return False, "Cuenta BLOQUEADA: operaciones suspendidas"

    def transiciones(self):
        return ["EN_REVISION", "CERRADA"]


class EstadoCerrada(EstadoCuenta):
    """Cerrada: estado terminal, sin operaciones ni transiciones."""

    nombre = "CERRADA"

    def permitir_transaccion(self, tipo):
        return False, "Cuenta CERRADA: no admite operaciones"

    def transiciones(self):
        return []


# =================================================================
# FABRICAS Y CONTEXTO
# =================================================================
ESTADOS = {
    "ACTIVA": EstadoActiva(),
    "EN_REVISION": EstadoEnRevision(),
    "BLOQUEADA": EstadoBloqueada(),
    "CERRADA": EstadoCerrada(),
}


def obtener_estado(nombre):
    """Devuelve el objeto ESTADO correspondiente al nombre."""
    return ESTADOS.get(nombre or "ACTIVA", ESTADOS["ACTIVA"])


def transicionar(cuenta_id, nuevo_estado):
    """Contexto: cambia el estado de la cuenta VALIDANDO que la
    transicion este permitida por el estado actual."""
    cuenta = Database().consulta_una(
        "SELECT * FROM cuentas WHERE id = ?", (cuenta_id,)
    )
    if cuenta is None:
        raise ValueError("Cuenta inexistente")

    actual = obtener_estado(cuenta["estado_cuenta"])
    if nuevo_estado not in actual.transiciones():
        raise ValueError(
            f"Transicion invalida: {actual.nombre} -> {nuevo_estado}"
        )

    Database().ejecutar(
        "UPDATE cuentas SET estado_cuenta = ? WHERE id = ?",
        (nuevo_estado, cuenta_id),
    )
    logger.evento(
        "STATE", f"Cuenta {cuenta['numero']}: {actual.nombre} -> {nuevo_estado}"
    )
    return actual.nombre
