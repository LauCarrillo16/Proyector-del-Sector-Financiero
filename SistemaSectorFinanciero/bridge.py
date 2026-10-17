"""
=================================================================
 SEMANA 7 - PATRON BRIDGE (aplicacion: REPORTES MULTIFORMATO)
=================================================================
 Los reportes del banco (cuentas, transacciones, cartera) pueden
 presentarse en VARIOS FORMATOS (HTML, CSV, texto). Sin Bridge
 habria una clase por cada combinacion (ReporteCuentasHTML,
 ReporteCuentasCSV, ReporteTransaccionesHTML...) -> explosion de
 clases.

 El BRIDGE separa dos dimensiones que cambian de forma indepen-
 diente y las une por COMPOSICION:
   - ABSTRACCION  : 'Reporte' + refinamientos (que datos mostrar).
   - IMPLEMENTACION: 'FormatoSalida' (como pintar esos datos).

 Estructura clasica del patron:
   - Abstraccion      : 'Reporte'      (tiene un FormatoSalida).
   - Refinamientos    : 'ReporteCuentas', 'ReporteTransacciones',
                        'ReporteCartera'.
   - Implementador    : 'FormatoSalida'.
   - Implementaciones : 'FormatoHTML', 'FormatoCSV', 'FormatoTexto'.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 7) ====
 - Ruta /reportes (app.py): el usuario elige TIPO y FORMATO y el
   puente los combina en tiempo de ejecucion.
=================================================================
"""

from database import Database


# =================================================================
# IMPLEMENTADOR: como se pinta un reporte.
# =================================================================
class FormatoSalida:
    """Interfaz del 'puente' hacia el formato de salida."""

    def renderizar(self, titulo, encabezados, filas):
        raise NotImplementedError


class FormatoHTML(FormatoSalida):
    """Implementacion concreta: tabla HTML para el navegador."""

    def renderizar(self, titulo, encabezados, filas):
        lineas = [f"<h3>{titulo}</h3>", "<table class='tabla'>"]
        lineas.append("<tr>" + "".join(f"<th>{h}</th>" for h in encabezados) + "</tr>")
        for fila in filas:
            lineas.append("<tr>" + "".join(f"<td>{c}</td>" for c in fila) + "</tr>")
        lineas.append("</table>")
        return "\n".join(lineas)


class FormatoCSV(FormatoSalida):
    """Implementacion concreta: CSV para descargar/Excel."""

    def renderizar(self, titulo, encabezados, filas):
        lineas = [f"# {titulo}"]
        lineas.append(",".join(encabezados))
        for fila in filas:
            lineas.append(",".join(str(c).replace(",", " ") for c in fila))
        return "\n".join(lineas)


class FormatoTexto(FormatoSalida):
    """Implementacion concreta: texto plano alineado."""

    def renderizar(self, titulo, encabezados, filas):
        celdas = [list(map(str, fila)) for fila in filas]
        anchos = [len(str(h)) for h in encabezados]
        for fila in celdas:
            for i, celda in enumerate(fila):
                anchos[i] = max(anchos[i], len(celda))
        linea = lambda celdas_fila: "  ".join(
            str(c).ljust(anchos[i]) for i, c in enumerate(celdas_fila)
        )
        salida = [titulo, "-" * sum(anchos), linea(encabezados), "-" * sum(anchos)]
        salida += [linea(f) for f in celdas]
        return "\n".join(salida)


FORMATOS = {"HTML": FormatoHTML, "CSV": FormatoCSV, "TEXTO": FormatoTexto}


# =================================================================
# ABSTRACCION: que datos muestra el reporte.
# =================================================================
class Reporte:
    """Abstraccion del Bridge: posee una referencia al implementador
    (el formato). Las subclases solo definen LOS DATOS."""

    titulo = "Reporte"

    def __init__(self, formato):
        self.formato = formato  # <- el PUENTE entre ambas jerarquias

    def encabezados(self):
        raise NotImplementedError

    def filas(self):
        raise NotImplementedError

    def generar(self):
        return self.formato.renderizar(self.titulo, self.encabezados(), self.filas())


class ReporteCuentas(Reporte):
    """Refinamiento: estado de todas las cuentas."""

    titulo = "Reporte de Cuentas"

    def encabezados(self):
        return ["Numero", "Tipo", "Cliente", "Saldo", "Canal"]

    def filas(self):
        filas = Database().consultar(
            "SELECT c.numero, c.tipo, cl.nombre, c.saldo, c.canal "
            "FROM cuentas c LEFT JOIN clientes cl ON cl.id = c.cliente_id "
            "ORDER BY c.id"
        )
        return [(f["numero"], f["tipo"], f["nombre"], f"{f['saldo']:.2f}", f["canal"]) for f in filas]


class ReporteTransacciones(Reporte):
    """Refinamiento: movimientos del periodo."""

    titulo = "Reporte de Transacciones"

    def encabezados(self):
        return ["Fecha", "Cuenta", "Tipo", "Monto", "Canal", "Estado"]

    def filas(self):
        filas = Database().consultar(
            "SELECT t.fecha, t.numero_cuenta, t.tipo, t.monto, t.canal, t.estado "
            "FROM transacciones t ORDER BY t.id DESC LIMIT 50"
        )
        return [
            (f["fecha"], f["numero_cuenta"], f["tipo"], f"{f['monto']:.2f}", f["canal"], f["estado"])
            for f in filas
        ]


class ReporteCartera(Reporte):
    """Refinamiento: resumen de cartera por cliente."""

    titulo = "Reporte de Cartera por Cliente"

    def encabezados(self):
        return ["Cliente", "AML", "Cuentas", "Saldo total", "Prestamos", "Inversiones"]

    def filas(self):
        filas = Database().consultar(
            "SELECT cl.nombre, cl.aml_riesgo, "
            "  (SELECT COUNT(*) FROM cuentas c WHERE c.cliente_id = cl.id) AS n_cuentas, "
            "  (SELECT COALESCE(SUM(c.saldo),0) FROM cuentas c WHERE c.cliente_id = cl.id) AS saldo, "
            "  (SELECT COUNT(*) FROM prestamos p WHERE p.cliente_id = cl.id) AS n_prestamos, "
            "  (SELECT COUNT(*) FROM inversiones i WHERE i.cliente_id = cl.id) AS n_inversiones "
            "FROM clientes cl ORDER BY cl.id"
        )
        return [
            (
                f["nombre"], f["aml_riesgo"], f["n_cuentas"],
                f"{f['saldo']:.2f}", f["n_prestamos"], f["n_inversiones"],
            )
            for f in filas
        ]


TIPOS_REPORTE = {"CUENTAS": ReporteCuentas, "TRANSACCIONES": ReporteTransacciones, "CARTERA": ReporteCartera}


def obtener_reporte(tipo, formato):
    """Fabrica del Bridge: combina cualquier abstraccion con
    cualquier implementacion EN TIEMPO DE EJECUCION."""
    clase_reporte = TIPOS_REPORTE.get(tipo, ReporteCuentas)
    clase_formato = FORMATOS.get(formato, FormatoHTML)
    return clase_reporte(clase_formato())
