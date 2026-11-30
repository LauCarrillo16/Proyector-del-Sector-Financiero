"""
=================================================================
 SEMANA 15 - PATRON STRATEGY (aplicacion: TASA DE CREDITO)
=================================================================
 La tasa de interes de un prestamo no es la misma para todos:
 un cliente PRIME con buen score merece tasa preferencial, uno
 estandar la tasa base y uno con riesgo la tasa recargada.
 Meter esos criterios en if/else dentro de la fachada haria
 imposible agregar un nuevo esquema de precios.

 El STRATEGY encapsula cada politica de tasa en una clase
 INTERCAMBIABLE: la fachada elige la estrategia y el calculo
 vive fuera del flujo principal.

 Estructura clasica del patron:
   - Contexto   : FachadaCredito (semana 9) aplica la estrategia.
   - Estrategia : 'EstrategiaTasa' (contrato `ajustar`).
   - Estrategias: 'TasaPrime', 'TasaEstandar', 'TasaRiesgoAlto'.
   - Selector   : 'obtener_estrategia_tasa(cliente, scoring)'.

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 15) ====
 - facade.py (paso 4 del proceso de credito): la tasa del Builder
   se personaliza con la estrategia elegida segun score/KYC.
=================================================================
"""

from logger import logger


# =================================================================
# ESTRATEGIA base: contrato de las politicas de tasa.
# =================================================================
class EstrategiaTasa:
    """Toda estrategia recibe la tasa base del Director (Builder,
    semana 4) y devuelve la tasa final del cliente."""

    nombre = "Estrategia"

    def ajustar(self, tasa_base):
        raise NotImplementedError


# =================================================================
# ESTRATEGIAS CONCRETAS
# =================================================================
class TasaPrime(EstrategiaTasa):
    """Cliente PRIME: buen score y riesgo bajo -> descuento de 15%."""

    nombre = "PRIME (descuento 15%)"

    def ajustar(self, tasa_base):
        return round(tasa_base * 0.85, 4)


class TasaEstandar(EstrategiaTasa):
    """Cliente ESTANDAR: mantiene la tasa prefabricada del Director."""

    nombre = "ESTANDAR (tasa base)"

    def ajustar(self, tasa_base):
        return tasa_base


class TasaRiesgoAlto(EstrategiaTasa):
    """Cliente con riesgo: score regular o AML MEDIO -> recargo 25%."""

    nombre = "RIESGO (recargo 25%)"

    def ajustar(self, tasa_base):
        return round(tasa_base * 1.25, 4)


# =================================================================
# SELECTOR de estrategia (el contexto no sabe cual aplicara).
# =================================================================
def obtener_estrategia_tasa(cliente, scoring):
    """Elige la estrategia segun el score del buro (SEMANA 7
    ADAPTER) y el riesgo AML de la ficha KYC (semana 1)."""
    datos = dict(cliente)  # sqlite3.Row -> dict (para leer claves)
    score = scoring.get("score", 0)
    aml = (datos.get("aml_riesgo") or "BAJO").upper()

    if score >= 750 and aml == "BAJO":
        estrategia = TasaPrime()
    elif score >= 600 and aml != "ALTO":
        estrategia = TasaEstandar()
    else:
        estrategia = TasaRiesgoAlto()

    logger.info(f"[STRATEGY] Estrategia de tasa seleccionada: {estrategia.nombre}")
    return estrategia
