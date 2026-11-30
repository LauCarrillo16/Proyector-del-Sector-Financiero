"""
=================================================================
 SEMANA 9 - PATRON FACADE (aplicacion: PROCESO DE CREDITO)
=================================================================
 Aprobar un prestamo involucra VARIOS subsistemas a la vez: el
 servicio KYC/AML (semana 1), el buro de credito externo via
 ADAPTER (semana 7), el detector de fraude (semana 1) y el Builder
 de prestamos (semana 4). Sin una fachada, cada pantalla tendria
 que conocer y coordinar todos esos pasos.

 La FACADE expone UNA SOLA llamada de alto nivel:
      FachadaCredito().evaluar_solicitud(cliente_id, tipo, monto, plazo)
 y coordina internamente la secuencia completa, devolviendo una
 decision trazada paso a paso para la vista.

 Estructura clasica del patron:
   - Fachada : 'FachadaCredito'.
   - Subsistemas: ServicioCumplimiento, adapter (ProveedorScoring),
                  FraudDetector, PrestamoBuilder/Director.

  ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 9) ====
  - Ruta /prestamos (app.py): la solicitud entra por la fachada y
    la vista muestra cada paso de la evaluacion.

  SEMANA 15 - STRATEGY: en el paso 4 la tasa prefabricada del
  Builder (semana 4) se personaliza con la estrategia de tasa
  elegida segun el score y el riesgo del cliente.
=================================================================
"""

from database import Database
from logger import logger
from builders import PrestamoBuilder, PrestamoDirector
from kyc_aml_service import servicio_cumplimiento
from fraud_detector import detector_fraude
from adapter import obtener_proveedor
from strategy import obtener_estrategia_tasa   # SEMANA 15 - STRATEGY


class FachadaCredito:
    """Ventanilla unica del proceso de credito.

    Coordina 4 subsistemas y expone una interfaz simple y auditable
    del proceso completo.
    """

    def evaluar_solicitud(self, cliente_id, tipo, monto, plazo):
        pasos = []  # [(paso, resultado, detalle)]

        # ---------- Subsistema 1: ficha del cliente + KYC ----------
        cliente = Database().consulta_una(
            "SELECT * FROM clientes WHERE id = ?", (cliente_id,)
        )
        if cliente is None:
            return self._rechazo(pasos, "Cliente inexistente")
        nivel_kyc = servicio_cumplimiento.evaluar_kyc(cliente)
        if nivel_kyc == "NIVEL_1":
            return self._rechazo(
                pasos, f"KYC insuficiente ({nivel_kyc}): actualice su ficha para creditos"
            )
        pasos.append((
            "1. KYC/AML", "OK",
            f"Cliente {cliente['nombre']} con verificacion {nivel_kyc}",
        ))

        # ---------- Subsistema 2: buro de credito (SEMANA 7 ADAPTER) ----------
        scoring = obtener_proveedor().consultar(cliente)
        if scoring["nivel"] == "MALO":
            return self._rechazo(
                pasos,
                f"Score crediticio bajo ({scoring['score']}) segun {scoring['fuente']}",
            )
        pasos.append((
            "2. Buro de credito", "OK",
            f"Score {scoring['score']} ({scoring['nivel']}) via {scoring['fuente']}",
        ))

        # ---------- Subsistema 3: riesgo AML / fraude ----------
        if cliente["aml_riesgo"] == "ALTO":
            detector_fraude.analizar(None, f"PRESTAMO_{tipo}", monto, None, cliente)
            return self._rechazo(
                pasos,
                "Cliente con riesgo AML ALTO: solicitud derivada a revision manual",
            )
        pasos.append((
            "3. Antifraude / AML", "OK",
            f"Riesgo AML del cliente: {cliente['aml_riesgo']}",
        ))

        # ---------- Subsistema 4: tasa con STRATEGY (SEMANA 15) ----------
        builder = PrestamoBuilder()
        director = PrestamoDirector()
        if tipo == "PERSONAL":
            director.prestamo_personal(builder, cliente_id, monto, plazo)
        elif tipo == "HIPOTECARIO":
            director.prestamo_hipotecario(builder, cliente_id, monto, plazo)
        else:
            director.prestamo_vehicular(builder, cliente_id, monto, plazo)

        # [SEMANA 15 - STRATEGY] La tasa prefabricada del Director se
        # personaliza con la estrategia elegida por score / riesgo.
        prestamo = builder.construir()
        estrategia = obtener_estrategia_tasa(cliente, scoring)
        prestamo.tasa = estrategia.ajustar(prestamo.tasa)
        pasos.append((
            "4. Tasa (STRATEGY)", "OK",
            f"Politica {estrategia.nombre} -> tasa {prestamo.tasa:.2%}",
        ))

        # ---------- Subsistema 5: capacidad de pago ----------
        saldo_total = Database().consulta_una(
            "SELECT COALESCE(SUM(saldo),0) AS t FROM cuentas WHERE cliente_id = ?",
            (cliente_id,),
        )["t"]
        cuota = prestamo.calcular_cuota()
        # Regla simple de banco: la cuota no debe superar el 50% de los
        # saldos propios del cliente.
        if cuota > saldo_total * 0.5:
            return self._rechazo(
                pasos,
                f"Cuota {cuota:.2f} excede el 50% de sus saldos ({saldo_total:.2f})",
            )
        pasos.append((
            "5. Capacidad de pago", "OK",
            f"Cuota {cuota:.2f} frente a saldos {saldo_total:.2f}",
        ))

        # ---------- Todo OK: se registra el prestamo (SEMANA 4 BUILDER) ----------
        cuota_registrada = prestamo.registrar()
        pasos.append((
            "6. Formalizacion", "OK",
            f"Prestamo {tipo} registrado; cuota mensual {cuota_registrada:.2f}",
        ))
        logger.evento("FACADE-CREDITO", f"APROBADO {tipo} monto={monto:.2f} cliente={cliente_id}")
        return {"aprobado": True, "motivo": None, "pasos": pasos, "cuota": cuota_registrada}

    # ------------------------------------------------------------------
    def _rechazo(self, pasos, motivo):
        pasos.append(("DECISION", "RECHAZADA", motivo))
        logger.advertir(f"[FACADE-CREDITO] RECHAZADA: {motivo}")
        return {"aprobado": False, "motivo": motivo, "pasos": pasos, "cuota": None}
