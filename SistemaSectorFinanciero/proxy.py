"""
=================================================================
 SEMANA 10 - PATRON PROXY (aplicacion: REPORTE CREDITICIO)
=================================================================
 El reporte crediticio de un cliente es un dato SENSIBLE y su
 generacion es COSTOSA (consulta cuentas, prestamos, historial y
 el buro de credito). El core no debe llamarlo directamente ni
 repetir el calculo en cada clic.

 El PROXY envuelve al sujeto real y ANTES de delegar:
   1. CONTROL DE ACCESO : ADMIN ve cualquier reporte; un CLIENTE
      solo puede ver el suyo (protection proxy).
   2. CACHE             : el reporte ya generado se reutiliza
      (caching proxy) y evita recalcular.
   3. AUDITORIA (logging): cada intento (permitido o denegado)
      queda registrado para cumplimiento.

 Estructura clasica del patron:
   - Sujeto          : 'SistemaReportesCrediticios' (el reporte real).
   - Sujeto Real     : la generacion costosa.
   - Proxy           : 'ProxyReportesCrediticios' (misma interfaz).

 ==== LUGAR DONDE SE TRABAJA EL PATRON (SEMANA 10) ====
 - Ruta /clientes/reporte/<id> (app.py): la vista nunca toca el
   sujeto real; pasa SIEMPRE por el proxy.
=================================================================
"""

from datetime import datetime

from database import Database
from logger import logger
from adapter import obtener_proveedor


# =================================================================
# SUJETO REAL: generacion costosa del reporte.
# =================================================================
class SistemaReportesCrediticios:
    """Reune toda la informacion crediticia del cliente."""

    def generar(self, cliente_id):
        db = Database()
        cliente = db.consulta_una("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        if cliente is None:
            raise ValueError(f"Cliente {cliente_id} no existe")

        cuentas = db.consultar("SELECT * FROM cuentas WHERE cliente_id = ?", (cliente_id,))
        saldo_total = sum(c["saldo"] for c in cuentas)
        prestamos = db.consultar("SELECT * FROM prestamos WHERE cliente_id = ?", (cliente_id,))
        invertido = db.consulta_una(
            "SELECT COALESCE(SUM(monto),0) AS t FROM inversiones WHERE cliente_id = ?",
            (cliente_id,),
        )["t"]
        movimientos = db.consulta_una(
            "SELECT COUNT(*) AS n FROM transacciones t "
            "JOIN cuentas c ON c.id = t.cuenta_id WHERE c.cliente_id = ?",
            (cliente_id,),
        )["n"]

        # Scoring crediticio (usa el ADAPTER de la semana 7).
        scoring = obtener_proveedor().consultar(dict(cliente))

        deudas = sum(p["monto"] for p in prestamos if p["estado"] == "ACTIVO")
        return {
            "cliente_nombre": cliente["nombre"],
            "identificacion": cliente["identificacion"],
            "kyc_nivel": cliente["kyc_nivel"],
            "aml_riesgo": cliente["aml_riesgo"],
            "score": scoring["score"],
            "nivel_score": scoring["nivel"],
            "fuente_score": scoring["fuente"],
            "deuda_total": deudas,
            "saldo_total": saldo_total,
            "n_cuentas": len(cuentas),
            "n_prestamos": len(prestamos),
            "invertido": invertido,
            "n_movimientos": movimientos,
            "generado": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }


# =================================================================
# PROXY: acceso controlado + cache + auditoria.
# =================================================================
class ProxyReportesCrediticios:
    """Misma interfaz que el sujeto real, pero con candados."""

    TTL_SEGUNDOS = 120  # validez de la cache (2 minutos)

    def __init__(self):
        self._real = SistemaReportesCrediticios()
        self._cache = {}  # cliente_id -> (reporte, hora)

    def obtener_reporte(self, solicitante_cliente_id, rol, cliente_objetivo):
        # ---------- 1. CONTROL DE ACCESO ----------
        autorizado = (
            rol == "ADMIN" or solicitante_cliente_id == cliente_objetivo
        )
        if not autorizado:
            logger.advertir(
                f"[PROXY] DENEGADO: cliente={solicitante_cliente_id} rol={rol} "
                f"pidio reporte de cliente={cliente_objetivo}"
            )
            raise PermissionError("No puede consultar el reporte de otro cliente")
        logger.evento(
            "PROXY-ACCESO",
            f"rol={rol} cliente={solicitante_cliente_id} reporte de={cliente_objetivo}",
        )

        # ---------- 2. CACHE ----------
        en_cache = self._cache.get(cliente_objetivo)
        if en_cache:
            reporte, hora = en_cache
            segundos = (datetime.now() - hora).total_seconds()
            if segundos < self.TTL_SEGUNDOS:
                logger.info(
                    f"[PROXY] Cache HIT (age {segundos:.0f}s) para cliente={cliente_objetivo}"
                )
                reporte = dict(reporte)
                reporte["desde_cache"] = True
                return reporte

        # ---------- 3. Delega al sujeto real y cachea ----------
        reporte = self._real.generar(cliente_objetivo)
        reporte["desde_cache"] = False
        self._cache[cliente_objetivo] = (reporte, datetime.now())
        logger.info(f"[PROXY] Cache MISS -> reporte generado para cliente={cliente_objetivo}")
        return reporte

    def limpiar_cache(self):
        self._cache.clear()


proxy_reportes = ProxyReportesCrediticios()
