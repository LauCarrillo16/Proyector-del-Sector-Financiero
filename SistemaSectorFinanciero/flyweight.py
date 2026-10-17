"""
=================================================================
 SEMANA 10 - PATRON FLYWEIGHT (aplicacion: CATALOGO DE PRODUCTOS)
=================================================================
 El banco comparte la MISMA ficha comercial (tasa, requisitos,
 comision, plazo maximo) entre TODAS las cuentas/prestamos del
 mismo tipo. Guardar esos datos repetidos en millones de objetos
 seria un desperdicio de memoria.

 El FLYWEIGHT separa:
   - Estado INTRINSECO (compartido): tasa, comision, requisitos,
     descripcion, plazos... ¡una sola instancia por producto!
   - Estado EXTRINSECO (propio de cada objeto): numero de cuenta,
     saldo, titular... se pasa por PARÁMETRO en cada uso.

 Estructura clasica del patron:
   - Flyweight        : 'FlyweightProducto'.
   - Fabrica/Cache    : 'FabricaFlyweights' (devuelve y reutiliza).
   - No compartido    : el "contexto" (saldo, numero, titular...).

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 10) ====
 - Las vistas de cuentas/prestamos/inversiones (app.py) enriquecen
   cada fila con su flyweight compartido.
 - Panel de estadisticas: cuantos objetos comparte el sistema.
=================================================================
"""

from singleton import SingletonMeta
from logger import logger


# =================================================================
# CATÁLOGO: el estado intrinseco de cada producto comercial.
# =================================================================
CATALOGO = {
    ("CUENTA", "AHORRO"): {
        "tasa": 0.02, "comision_mensual": 0.0, "plazo_max": None,
        "requisitos": "DNI + NIVEL_1 de KYC", "descripcion": "Depositos de ahorro con retiro libre",
    },
    ("CUENTA", "CORRIENTE"): {
        "tasa": 0.01, "comision_mensual": 5.0, "plazo_max": None,
        "requisitos": "DNI + ingreso demostrable", "descripcion": "Operativa comercial con chequera",
    },
    ("CUENTA", "INVERSION"): {
        "tasa": 0.04, "comision_mensual": 2.0, "plazo_max": None,
        "requisitos": "NIVEL_2 de KYC como minimo", "descripcion": "Cuenta vinculada a productos de inversion",
    },
    ("PRESTAMO", "PERSONAL"): {
        "tasa": 0.12, "comision_mensual": 0.0, "plazo_max": 60,
        "requisitos": "Score >= 600", "descripcion": "Credito de libre disposicion",
    },
    ("PRESTAMO", "HIPOTECARIO"): {
        "tasa": 0.08, "comision_mensual": 0.0, "plazo_max": 300,
        "requisitos": "Garantia hipotecaria + score >= 700", "descripcion": "Financiamiento de vivienda",
    },
    ("PRESTAMO", "VEHICULAR"): {
        "tasa": 0.10, "comision_mensual": 0.0, "plazo_max": 72,
        "requisitos": "Prenda del vehiculo", "descripcion": "Financiamiento de automotor",
    },
    ("INVERSION", "CONSERVADOR"): {
        "tasa": 0.05, "comision_mensual": 0.5, "plazo_max": 36,
        "requisitos": "Perfil de riesgo bajo", "descripcion": "Plazo fijo a tasa garantizada",
    },
    ("INVERSION", "MODERADO"): {
        "tasa": 0.08, "comision_mensual": 1.0, "plazo_max": 48,
        "requisitos": "Perfil de riesgo medio", "descripcion": "Fondo mixto renta fija + variable",
    },
    ("INVERSION", "AGRESIVO"): {
        "tasa": 0.14, "comision_mensual": 1.5, "plazo_max": 60,
        "requisitos": "Aceptacion de riesgo alto declarada", "descripcion": "Bonos de alto rendimiento",
    },
}


# =================================================================
# FLYWEIGHT: objeto compartido e inmutable.
# =================================================================
class FlyweightProducto:
    """Unica instancia por producto (categoria, tipo). El estado
    EXTRINSECO llega siempre por parametro a `mostrar()`."""

    def __init__(self, categoria, tipo, datos):
        self.categoria = categoria
        self.tipo = tipo
        self.datos = datos

    def mostrar(self, contexto=None):
        """Presenta la ficha comercial aplicada a un CONTEXTO
        propio (ej.: una cuenta concreta con su saldo)."""
        texto = (
            f"{self.tipo}: {self.datos['descripcion']} | "
            f"Tasa {self.datos['tasa']*100:.1f}% | "
            f"Comision {self.datos['comision_mensual']:.2f} | "
            f"Requisitos: {self.datos['requisitos']}"
        )
        if contexto:
            texto = f"[{contexto}] {texto}"
        return texto

    def tasa(self):
        return self.datos["tasa"]

    def admite_plazo(self, meses):
        maximo = self.datos["plazo_max"]
        return maximo is None or meses <= maximo

    def interes(self, monto, meses):
        """Interes estimado para un monto EXTRINSECO concreto."""
        return monto * self.datos["tasa"] * meses / 12.0


# =================================================================
# FABRICA + CACHE: garantiza UNA instancia por producto.
# =================================================================
class FabricaFlyweights(metaclass=SingletonMeta):
    """Devuelve SIEMPRE el mismo flyweight para la misma clave."""

    def __init__(self):
        # Solo se ejecuta una vez (Singleton, semana 1).
        self._flyweights = {}
        self._usos = 0

    def obtener(self, categoria, tipo):
        self._usos += 1
        clave = (categoria, tipo)
        if clave not in self._flyweights:
            datos = CATALOGO.get(clave)
            if datos is None:
                raise ValueError(f"Producto no catalogado: {categoria}/{tipo}")
            self._flyweights[clave] = FlyweightProducto(categoria, tipo, datos)
            logger.info(f"[FLYWEIGHT] Nueva instancia compartida: {categoria}/{tipo}")
        return self._flyweights[clave]

    def estadisticas(self):
        """Impacto del patron: N usos servidos por M instancias."""
        return {
            "instancias": len(self._flyweights),
            "usos": self._usos,
            "ahorro": self._usos - len(self._flyweights),
            "catalogo": len(CATALOGO),
        }


fabrica_flyweights = FabricaFlyweights()
