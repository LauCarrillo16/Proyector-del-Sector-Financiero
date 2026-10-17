"""
=================================================================
 SEMANA 8 - PATRON DECORATOR (aplicacion: BENEFICIOS DE CUENTA)
=================================================================
 El banco vende cuentas con SERVICIOS ADICIONALES opcionales:
 seguro de depositos, cashback, exencion de comisiones, atencion
 prioritaria... La combinacion es infinita y puede cambiar en
 ejecucion; con herencia clasica habria una clase por combinacion.

 El DECORATOR envuelve el objeto base agregandole capacidades SIN
 modificar su clase. Los beneficios se apilan dinamicamente y en
 cualquier orden.

 Estructura clasica del patron:
   - Componente      : 'ComponenteCuenta' (interfaz comun).
   - ComponenteConcreto: 'CuentaBase'.
   - Decorador       : 'DecoradorBeneficio' (envuelve y delega).
   - Decoradores     : 'ConSeguroDeposito', 'ConCashback',
                       'ConSinComisiones', 'ConPrioridad'.

 La cadena elegida se guarda en la BD (columna beneficios de
 `cuentas`) y se reconstruye con `armar_cuenta()` al mostrarla.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 8) ====
 - Ruta /cuentas (app.py): checkboxes de beneficios al crear una
   cuenta; la vista muestra descripcion, cuota mensual y paquete.
=================================================================
"""


# =================================================================
# COMPONENTE: interfaz comun de cualquier cuenta (decorada o no).
# =================================================================
class ComponenteCuenta:
    def descripcion(self):
        raise NotImplementedError

    def costo_mensual(self):
        raise NotImplementedError

    def beneficios(self):
        return []

    def tipo_base(self):
        """Tipo de la cuenta base (los decoradores la delegan)."""
        return None


# =================================================================
# COMPONENTE CONCRETO: cuenta sin adornos.
# =================================================================
class CuentaBase(ComponenteCuenta):
    """La cuenta pura, tal como la crea el Factory Method (semana 2)."""

    COSTO_BASE = {"AHORRO": 0.0, "CORRIENTE": 5.0, "INVERSION": 2.0}

    def __init__(self, tipo, saldo=0.0):
        self.tipo = tipo
        self.saldo = saldo

    def descripcion(self):
        return f"Cuenta {self.tipo} (saldo {self.saldo:.2f})"

    def costo_mensual(self):
        return self.COSTO_BASE.get(self.tipo, 0.0)

    def tipo_base(self):
        return self.tipo


# =================================================================
# DECORADOR BASE: mantiene la referencia al objeto envuelto.
# =================================================================
class DecoradorBeneficio(ComponenteCuenta):
    """Todo beneficio delega en el objeto envuelto y le suma lo suyo."""

    def __init__(self, componente):
        self._componente = componente

    def descripcion(self):
        return self._componente.descripcion()

    def costo_mensual(self):
        return self._componente.costo_mensual()

    def tipo_base(self):
        return self._componente.tipo_base()


# =================================================================
# DECORADORES CONCRETOS (cada uno agrega SU contribucion).
# =================================================================
class ConSeguroDeposito(DecoradorBeneficio):
    CODIGO = "SEGURO"
    extra = 2.0

    def descripcion(self):
        return self._componente.descripcion() + " + Seguro de depositos"

    def costo_mensual(self):
        return self._componente.costo_mensual() + self.extra


class ConCashback(DecoradorBeneficio):
    CODIGO = "CASHBACK"
    extra = 1.0

    def descripcion(self):
        return self._componente.descripcion() + " + Cashback 1% en consumos"

    def costo_mensual(self):
        return self._componente.costo_mensual() + self.extra


class ConSinComisiones(DecoradorBeneficio):
    CODIGO = "SIN_COMISIONES"
    extra = 3.0

    def descripcion(self):
        return self._componente.descripcion() + " + Exencion de comisiones"

    def costo_mensual(self):
        # Este beneficio NEUTRALIZA el costo base de mantenimiento.
        base = CuentaBase.COSTO_BASE.get(self._componente.tipo_base(), 0.0)
        return max(0.0, self._componente.costo_mensual() + self.extra - base)


class ConPrioridad(DecoradorBeneficio):
    CODIGO = "PRIORIDAD"
    extra = 0.5

    def descripcion(self):
        return self._componente.descripcion() + " + Atencion prioritaria en sucursal"

    def costo_mensual(self):
        return self._componente.costo_mensual() + self.extra


# =================================================================
# Catalogo + reconstruccion de la cadena de decoradores.
# =================================================================
CATALOGO_BENEFICIOS = {
    ConSeguroDeposito.CODIGO: {"clase": ConSeguroDeposito, "etiqueta": "Seguro de depositos", "cuota": ConSeguroDeposito.extra},
    ConCashback.CODIGO: {"clase": ConCashback, "etiqueta": "Cashback en consumos", "cuota": ConCashback.extra},
    ConSinComisiones.CODIGO: {"clase": ConSinComisiones, "etiqueta": "Sin comisiones de mantenimiento", "cuota": ConSinComisiones.extra},
    ConPrioridad.CODIGO: {"clase": ConPrioridad, "etiqueta": "Atencion prioritaria", "cuota": ConPrioridad.extra},
}


def armar_cuenta(tipo, saldo=0.0, codigo_beneficios=None):
    """Pliega los decoradores elegidos sobre la cuenta base.

    codigo_beneficios: lista tipo ['SEGURO', 'CASHBACK'].
    La cuenta DECORADA reconstruye la cadena guardada en la BD.
    """
    componente = CuentaBase(tipo, saldo)
    for codigo in (codigo_beneficios or []):
        entrada = CATALOGO_BENEFICIOS.get(codigo)
        if entrada:
            componente = entrada["clase"](componente)
    return componente
