"""
=================================================================
 SEMANA 7 - PATRON ADAPTER (aplicacion: BUREO DE CREDITO EXTERNO)
=================================================================
 El banco necesita el historial crediticio del cliente para evaluar
 prestamos, pero esa informacion vive en un SISTEMA EXTERNO (buro)
 con una interfaz INCOMPATIBLE: responde un texto plano legado con
 otro formato de campos y otra nomenclatura.

 El ADAPTER traduce esa interfaz externa a la interfaz interna
 `ProveedorScoring`, de modo que el core bancario siempre trabaja
 con la misma estructura sin importar de donde venga el dato.

 Estructura clasica del patron:
   - Target (objetivo) : 'ProveedorScoring'  -> interfaz del core.
   - Adaptee (legado)  : 'SistemaExternoBuro' -> webservice externo.
   - Adapter           : 'AdaptadorBuroCredito' -> traduce legado->core.
   - Adapter alterno   : 'AdaptadorScoreInterno' -> modo sin conexion.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 7) ====
 - La FachadaCredito (semana 9) lo usa al evaluar un prestamo.
 - El ProxyReporteCrediticio (semana 10) lo usa para el score.
=================================================================
"""

import hashlib

from logger import logger


# =================================================================
# TARGET: interfaz que el core bancario SI entiende.
# =================================================================
class ProveedorScoring:
    """Contrato interno de scoring crediticio.

    Toda consulta devuelve SIEMPRE:
      {"score": 0..900, "nivel": "BUENO|REGULAR|MALO",
       "deuda_total": float, "fuente": str}
    """

    def consultar(self, cliente):
        raise NotImplementedError


# =================================================================
# ADAPTEE: sistema externo legado (interfaz INCOMPATIBLE).
# =================================================================
class SistemaExternoBuro:
    """Simula el webservice del buro de credito.

    Respuesta legado (texto plano separado por pipes):
        SCORE|PAGOS_A_TIEMPO|DEUDA_TOTAL|COMENTARIO
    Ejemplo:  "680|11|1500.00|SIN IMPUGNACIONES"
    """

    def fetch_reporte(self, documento):
        # Resultado determinista por documento (simula el servicio real).
        semilla = int(hashlib.md5(documento.encode()).hexdigest(), 16)
        score = 520 + (semilla % 380)              # 520..899
        pagos = 6 + (semilla // 7 % 19)            # 6..24 pagos a tiempo
        deuda = round((semilla % 90) * 137.5, 2)   # 0.0 .. 12 375.0
        comentario = "SIN IMPUGNACIONES" if semilla % 3 else "CON RETRASOS MENORES"
        return f"{score}|{pagos}|{deuda:.2f}|{comentario}"


# =================================================================
# ADAPTER 1: traduce el legado del buro a la interfaz del core.
# =================================================================
class AdaptadorBuroCredito(ProveedorScoring):
    """ADAPTER principal: SistemaExternoBuro -> ProveedorScoring."""

    def __init__(self):
        self._externo = SistemaExternoBuro()

    def consultar(self, cliente):
        documento = cliente["identificacion"]
        crudo = self._externo.fetch_reporte(documento)
        logger.info(f"[ADAPTER] Buro externo consultado para {documento}: {crudo}")

        # --- Traduccion del formato legado al formato del core ---
        partes = [p.strip() for p in crudo.split("|")]
        score = int(partes[0])
        deuda = float(partes[2])
        if score >= 750:
            nivel = "BUENO"
        elif score >= 600:
            nivel = "REGULAR"
        else:
            nivel = "MALO"
        return {
            "score": score,
            "nivel": nivel,
            "deuda_total": deuda,
            "fuente": "BuroExterno",
        }


# =================================================================
# ADAPTER 2: mismo Target, otra fuente (modo sin conexion).
# =================================================================
class AdaptadorScoreInterno(ProveedorScoring):
    """ADAPTER alternativo: calcula el score con datos internos
    (KYC/AML) cuando el buro externo no esta disponible."""

    def consultar(self, cliente):
        kyc = cliente.get("kyc_nivel") or "NIVEL_1"
        aml = cliente.get("aml_riesgo") or "BAJO"
        base = {"NIVEL_3": 780, "NIVEL_2": 700, "NIVEL_1": 620}.get(kyc, 620)
        ajuste = {"BAJO": 40, "MEDIO": -30, "ALTO": -120}.get(aml, 0)
        score = max(300, min(900, base + ajuste))
        nivel = "BUENO" if score >= 750 else ("REGULAR" if score >= 600 else "MALO")
        logger.info(f"[ADAPTER] Score interno calculado para {cliente['nombre']}: {score}")
        return {
            "score": score,
            "nivel": nivel,
            "deuda_total": 0.0,
            "fuente": "ScoreInterno",
        }


# =================================================================
# Selector de adapter (el resto del sistema no sabe cual se usa).
# =================================================================
def obtener_proveedor():
    """Devuelve el adapter activo. Si el buro externo 'cae'
    (simulacion), el core sigue funcionando con el interno."""
    adapter = AdaptadorBuroCredito()
    try:
        # Prueba de conectividad contra el sistema externo.
        adapter._externo.fetch_reporte("TEST-CONN")
        return adapter
    except Exception as exc:
        logger.advertir(f"[ADAPTER] Buro externo no disponible ({exc}); usando score interno")
        return AdaptadorScoreInterno()
