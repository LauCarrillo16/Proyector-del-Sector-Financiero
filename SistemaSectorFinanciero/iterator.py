"""
=================================================================
 SEMANA 13 - PATRON ITERATOR (aplicacion: RECORRIDO DE LA CARTERA)
=================================================================
 La cartera financiera (SEMANA 8 - Composite) es un ARBOL de
 productos: cuentas, prestamos e inversiones agrupados por
 cliente. La vista necesita RECORRERLO de principio a fin sin
 conocer la estructura interna ni usar recursion en la plantilla.

 El ITERATOR separa "como se recorre" de "que se hace con cada
 elemento": la coleccion (el arbol) expone un iterador y la vista
 solo avanza elemento a elemento.

 Estructura clasica del patron:
   - Iterador     : 'IteradorCartera' (recorrido en preorden con
                    PILA explicita, sin recursion).
   - Agregado     : 'ComponenteFinanciero' y compuestos del arbol.
   - Iterador 2   : 'IteradorTransacciones' (recorre la lista de
                    operaciones paginando y filtrando).

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 13) ====
 - banco_service.cartera(): las filas de la vista /cartera ya no
   salen de la recursion del Composite, salen del ITERADOR.
 - banco_service.listar_transacciones(): paginacion con iterador.
=================================================================
"""

from database import Database


# =================================================================
# ITERADOR 1: recorrido del ARBOL de cartera (Composite, semana 8).
# =================================================================
class IteradorCartera:
    """Recorre la cartera financiera en PREORDEN (padre antes que
    hijos) usando una pila explicita: la vista no ve recursion.

    Se puede usar como objeto clasico (primero()/siguiente()) o
    como iterador de Python (for fila in IteradorCartera(raiz)).
    """

    def __init__(self, raiz):
        self._raiz = raiz
        self._pila = []

    # ----- Interfaz clasica del patron GoF -----
    def primero(self):
        """Reinicia el recorrido colocando la raiz en la pila."""
        self._pila = [(0, self._raiz)]
        return self.siguiente()

    def siguiente(self):
        """Avanza un elemento. Devuelve None al terminar."""
        if not self._pila:
            return None
        nivel, componente = self._pila.pop()
        # Los hijos se apilan al reves para respetar el orden original.
        for hijo in reversed(componente.hijos()):
            self._pila.append((nivel + 1, hijo))
        return (nivel, componente.nombre, componente.valor())

    # ----- Interfaz de iterador de Python -----
    def __iter__(self):
        return self

    def __next__(self):
        fila = self.siguiente()
        if fila is None:
            raise StopIteration
        return fila

    def recorrer(self):
        """Recorrido completo: lista de (nivel, nombre, valor)."""
        return [fila for fila in self]


# =================================================================
# ITERADOR 2: recorrido PAGINADO de la lista de transacciones.
# =================================================================
class IteradorTransacciones:
    """Itera las transacciones mostrando solo una pagina y,
    opcionalmente, solo un tipo de operacion. La vista pide
    `pagina()` y no consulta la base de datos completa."""

    def __init__(self, filas, pagina=1, por_pagina=10, tipo=None):
        self._filas = filas
        self._por_pagina = max(1, por_pagina)
        self._pagina = max(1, pagina)
        self._tipo = tipo
        self._indice = 0

    def filtradas(self):
        if self._tipo:
            return [f for f in self._filas if f["tipo"] == self._tipo]
        return list(self._filas)

    def total_paginas(self):
        total = len(self.filtradas())
        return max(1, -(-total // self._por_pagina))

    def pagina(self):
        """Bloque de filas de la pagina pedida."""
        datos = self.filtradas()
        inicio = (self._pagina - 1) * self._por_pagina
        return datos[inicio:inicio + self._por_pagina]

    def es_primera(self):
        return self._pagina <= 1

    def es_ultima(self):
        return self._pagina >= self.total_paginas()

    @property
    def pagina_actual(self):
        return self._pagina

    @property
    def filtro_actual(self):
        return self._tipo

    # ----- Interfaz de iterador de Python sobre la pagina actual -----
    def __iter__(self):
        for fila in self.pagina():
            yield fila
