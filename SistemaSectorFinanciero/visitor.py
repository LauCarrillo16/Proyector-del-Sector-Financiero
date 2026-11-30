"""
=================================================================
 SEMANA 14 - PATRON VISITOR (aplicacion: ANALISIS DE LA CARTERA)
=================================================================
 Sobre el arbol de cartera (Composite, semana 8) hay que correr
 analisis DISTINTOS: impuestos, riesgo de concentracion, informe
 consolidado. Si esos calculos se pusieran dentro de las clases
 del arbol, cada nuevo analisis exigiria modificar TODAS las
 clases del Composite.

 El VISITOR separa la ESTRUCTURA (el arbol) de las OPERACIONES
 (los visitantes): cada producto acepta un visitante con doble
 despacho y el visitante acumula su propio resultado.

 Estructura clasica del patron:
   - Elemento    : 'ComponenteFinanciero' con `aceptar(visitante)`.
   - Visitante   : 'VisitanteFinanciero' (metodos por tipo).
   - Visitantes  : 'VisitanteImpuestos', 'VisitanteRiesgo',
                   'VisitanteInforme'.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 14) ====
 - Ruta /cartera: los tres visitantes recorren el arbol y la
   vista muestra impuesto estimado, concentracion de riesgo y
   conteo/valor por tipo de producto.
=================================================================
"""


# =================================================================
# VISITANTE base: un metodo por clase concreta del Composite.
# =================================================================
class VisitanteFinanciero:
    """La doble despacha vive en `aceptar()` de cada elemento:
    el visitante nunca pregunta 'de que tipo eres?'. """

    def visita_cuenta(self, hoja):
        raise NotImplementedError

    def visita_prestamo(self, hoja):
        raise NotImplementedError

    def visita_inversion(self, hoja):
        raise NotImplementedError

    def visita_compuesto(self, compuesto):
        """Los compuestos SOLO agregan: propagan al visitante por sus hijos."""
        for hijo in compuesto.hijos():
            hijo.aceptar(self)

    def resultado(self):
        raise NotImplementedError


# =================================================================
# VISITANTE 1: impuesto patrimonial sobre los ACTIVOS.
# =================================================================
class VisitanteImpuestos(VisitanteFinanciero):
    """Impuesto estimado: 0.20% sobre cuentas e inversiones
    (los prestamos son pasivos y no se gravan)."""

    TASA = 0.002

    def __init__(self):
        self.base_gravable = 0.0
        self.items_gravados = 0

    def visita_cuenta(self, hoja):
        self.base_gravable += max(0.0, hoja.valor())
        self.items_gravados += 1

    def visita_inversion(self, hoja):
        self.base_gravable += hoja.valor()
        self.items_gravados += 1

    def visita_prestamo(self, hoja):
        pass  # el prestamo es deuda: no tributa

    def resultado(self):
        impuesto = self.base_gravable * self.TASA
        return {
            "titulo": "Impuesto patrimonial",
            "detalle": f"{self.items_gravados} productos gravados, base {self.base_gravable:.2f}",
            "valor": impuesto,
        }


# =================================================================
# VISITANTE 2: riesgo por concentracion de productos.
# =================================================================
class VisitanteRiesgo(VisitanteFinanciero):
    """Riesgo ponderado: prestamos pesan 0.60, inversiones agresivas
    0.40, cuentas 0.05. Suma la exposicion ponderada del arbol."""

    PESO_PRESTAMO = 0.60
    PESO_INVERSION = 0.40
    PESO_CUENTA = 0.05

    def __init__(self):
        self.exposicion = 0.0
        self.monto_prestamos = 0.0

    def visita_cuenta(self, hoja):
        self.exposicion += max(0.0, hoja.valor()) * self.PESO_CUENTA

    def visita_inversion(self, hoja):
        self.exposicion += hoja.valor() * self.PESO_INVERSION

    def visita_prestamo(self, hoja):
        self.monto_prestamos += hoja._fila["monto"]
        self.exposicion += hoja._fila["monto"] * self.PESO_PRESTAMO

    def resultado(self):
        nivel = "ALTO" if self.monto_prestamos > 100000 else (
            "MEDIO" if self.monto_prestamos > 0 else "BAJO"
        )
        return {
            "titulo": f"Riesgo de cartera ({nivel})",
            "detalle": f"Deuda total {self.monto_prestamos:.2f} ponderada 60%",
            "valor": self.exposicion,
        }


# =================================================================
# VISITANTE 3: informe consolidado por tipo de producto.
# =================================================================
class VisitanteInforme(VisitanteFinanciero):
    """Cuenta y suma por TIPO de producto sin conocer la jerarquia."""

    def __init__(self):
        self.conteo = {}
        self.suma = {}

    def _registrar(self, tipo, valor):
        self.conteo[tipo] = self.conteo.get(tipo, 0) + 1
        self.suma[tipo] = self.suma.get(tipo, 0.0) + valor

    def visita_cuenta(self, hoja):
        self._registrar("Cuentas", hoja.valor())

    def visita_prestamo(self, hoja):
        self._registrar("Prestamos", hoja.valor())

    def visita_inversion(self, hoja):
        self._registrar("Inversiones", hoja.valor())

    def resultado(self):
        filas = [
            (tipo, self.conteo[tipo], self.suma[tipo])
            for tipo in ["Cuentas", "Prestamos", "Inversiones"]
            if tipo in self.conteo
        ]
        return {
            "titulo": "Informe consolidado",
            "detalle": f"{sum(self.conteo.values())} productos en el arbol",
            "filas": filas,
        }
