"""
=================================================================
 SEMANA 8 - PATRON COMPOSITE (aplicacion: CARTERA FINANCIERA)
=================================================================
 El patrimonio de un cliente esta formado por productos distintos
 (cuentas, prestamos, inversiones). Para el negocio, todos son
 "componentes con un valor": se trata igual una cuenta sola que
 una cartera completa.

 El COMPOSITE define una estructura de ARBOL donde:
   - Componente : 'ComponenteFinanciero' (operacion comun: valor()).
   - Hojas      : 'HojaCuenta', 'HojaPrestamo', 'HojaInversion'.
   - Compuestos : 'CarteraCliente' (productos de un cliente) y
                  'CarteraGlobal' (carteras de todos los clientes).

 Asi se puede calcular el patrimonio neto de UN cliente o de TODO
 el banco con el mismo algoritmo recursivo.

  ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 8) ====
  - Ruta /cartera (app.py): arbol de productos + patrimonio neto.

  SEMANA 14 - VISITOR: cada componente implementa `aceptar()`
  (doble despacho) para que los visitantes de la semana 14 puedan
  recorrer el arbol sin conocer sus clases concretas.
=================================================================
"""

from database import Database


# =================================================================
# COMPONENTE: interfaz comun para hojas y compuestos.
# =================================================================
class ComponenteFinanciero:
    """Operacion uniforme: todo componente sabe reportar su valor.
    Convencion: activos suman (+) y pasivos restan (-)."""

    def __init__(self, nombre):
        self.nombre = nombre

    def valor(self):
        raise NotImplementedError

    def agregar(self, componente):
        raise NotImplementedError("Una hoja no puede contener hijos")

    def hijos(self):
        return []

    def es_compuesto(self):
        return bool(self.hijos())

    def aceptar(self, visitante):
        """SEMANA 14 - VISITOR: doble despacho. Cada clase concreta
        sabe a que metodo del visitante debe dirigirse."""
        visitante.visita_compuesto(self)

    def resumen(self, nivel=0):
        """Recorrido recursivo del arbol (preorden)."""
        return [(nivel, self.nombre, self.valor())] + [
            r for hijo in self.hijos() for r in hijo.resumen(nivel + 1)
        ]


# =================================================================
# HOJAS: productos individuales (envuelven filas de la BD).
# =================================================================
class HojaCuenta(ComponenteFinanciero):
    """Hoja ACTIVA: el saldo disponible de la cuenta."""

    def __init__(self, fila_cuenta):
        super().__init__(f"Cuenta {fila_cuenta['numero']} ({fila_cuenta['tipo']})")
        self._fila = fila_cuenta

    def valor(self):
        return self._fila["saldo"]

    def aceptar(self, visitante):
        visitante.visita_cuenta(self)


class HojaPrestamo(ComponenteFinanciero):
    """Hoja PASIVA: el prestamo es una deuda, resta patrimonio."""

    def __init__(self, fila_prestamo):
        super().__init__(f"Prestamo {fila_prestamo['tipo']} (cuota {fila_prestamo['cuota']:.2f})")
        self._fila = fila_prestamo

    def valor(self):
        return -self._fila["monto"]

    def aceptar(self, visitante):
        visitante.visita_prestamo(self)


class HojaInversion(ComponenteFinanciero):
    """Hoja ACTIVA: monto invertido + rentabilidad estimada."""

    def __init__(self, fila_inversion):
        super().__init__(f"Inversion {fila_inversion['tipo']} ({fila_inversion['perfil']})")
        self._fila = fila_inversion

    def valor(self):
        f = self._fila
        estimado = f["monto"] * f["tasa"] * f["plazo_meses"] / 12.0
        return f["monto"] + estimado

    def aceptar(self, visitante):
        visitante.visita_inversion(self)


# =================================================================
# COMPUESTOS: contenedores de componentes.
# =================================================================
class CarteraCliente(ComponenteFinanciero):
    """Compuesto: agrupa los productos de UN cliente."""

    def __init__(self, nombre_cliente):
        super().__init__(f"Cartera de {nombre_cliente}")
        self._hijos = []

    def agregar(self, componente):
        self._hijos.append(componente)

    def hijos(self):
        return list(self._hijos)

    def valor(self):
        return sum(hijo.valor() for hijo in self._hijos)

    def activos(self):
        return sum(h.valor() for h in self._hijos if h.valor() >= 0)

    def pasivos(self):
        return sum(h.valor() for h in self._hijos if h.valor() < 0)


class CarteraGlobal(ComponenteFinanciero):
    """Compuesto de compuestos: la cartera de TODO el banco."""

    def __init__(self):
        super().__init__("Cartera Global del Banco")
        self._hijos = []

    def agregar(self, componente):
        self._hijos.append(componente)

    def hijos(self):
        return list(self._hijos)

    def valor(self):
        return sum(hijo.valor() for hijo in self._hijos)


# =================================================================
# Constructor del arbol desde la base de datos.
# =================================================================
def construir_cartera(cliente_id=None):
    """Arma la jerarquia Composite.

    - cliente_id  -> devuelve la CarteraCliente de ese cliente.
    - None (ADMIN)-> devuelve la CarteraGlobal con una cartera por cliente.
    """
    db = Database()
    if cliente_id:
        cliente = db.consulta_una("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        cartera = CarteraCliente(cliente["nombre"] if cliente else f"Cliente {cliente_id}")
        for cta in db.consultar("SELECT * FROM cuentas WHERE cliente_id = ?", (cliente_id,)):
            cartera.agregar(HojaCuenta(cta))
        for pre in db.consultar("SELECT * FROM prestamos WHERE cliente_id = ?", (cliente_id,)):
            cartera.agregar(HojaPrestamo(pre))
        for inv in db.consultar("SELECT * FROM inversiones WHERE cliente_id = ?", (cliente_id,)):
            cartera.agregar(HojaInversion(inv))
        return cartera

    global_cartera = CarteraGlobal()
    for cliente in db.consultar("SELECT * FROM clientes ORDER BY id"):
        global_cartera.agregar(construir_cartera(cliente["id"]))
    return global_cartera
