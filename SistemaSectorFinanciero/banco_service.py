"""
=================================================================
 SERVICIO CENTRAL DEL BANCO
=================================================================
 Orquesta las operaciones del core bancario. En este modulo se
 conectan los patrones trabajados por semana:

  - SEMANA 1 (Singleton) : ConfigManager, Database, LoggerService,
                           FraudDetector (instancias unicas).
  - SEMANA 2 (Factory Method): creacion de cuentas.
  - SEMANA 3 (Abstract Factory): familia de objetos por CANAL
                           (operacion, notificacion, auditoria).
  - SEMANA 4 (Builder)   : prestamos e inversiones (en app.py).
  - SEMANA 7 (Bridge)    : reportes con formato independiente.
  - SEMANA 8 (Composite) : cartera financiera de un cliente.
  - SEMANA 8 (Decorator) : beneficios apilables a las cuentas.
  - SEMANA 10 (Flyweight): ficha comercial compartida por producto.
  - SEMANA 13 (Iterator) : recorrido del arbol de cartera.
  - SEMANA 13 (Mediator) : coordinacion central de transacciones.
  - SEMANA 13 (Memento)  : deshacer operaciones (via mediador).
  - SEMANA 14 (Observer) : el mediador publica eventos en el bus.
  - SEMANA 14 (State)    : ciclo de vida de la cuenta (bloqueos).
  - SEMANA 14 (Visitor)  : analisis de la cartera (impuestos/riesgo).
  - SEMANA 15 (Command)  : cola de operaciones con undo (en app.py).
  - SEMANA 15 (Strategy) : tasa personalizada (en facade.py).
  - SEMANA 15 (Template Method): cierre diario (en app.py).
=================================================================
"""

from datetime import datetime

from config_manager import config
from database import Database
from logger import logger
from factory_method import obtener_fabrica
from abstract_factory import obtener_fabrica_canal

# ---- SEMANA 8 (Decorator) / SEMANA 10 (Flyweight) / SEMANA 8 (Composite) ----
from decorator import armar_cuenta, CATALOGO_BENEFICIOS
from flyweight import fabrica_flyweights
from composite import construir_cartera

# ---- SEMANA 13 (Iterator / Mediator / Memento) ----
from iterator import IteradorCartera
from mediator import mediador
from memento import gestor_mementos

# ---- SEMANA 14 (State / Visitor) ----
from state import obtener_estado
from visitor import VisitanteImpuestos, VisitanteRiesgo, VisitanteInforme


class BancoService:
    """Capa de aplicacion que usa los patrones de cada semana."""

    # ------------------------------------------------------------------
    # SEMANA 2 - Factory Method  (crear cuenta)
    # SEMANA 8 - Decorator       (beneficios opcionales de la cuenta)
    # SEMANA 10 - Flyweight      (ficha comercial compartida del tipo)
    # ------------------------------------------------------------------
    def crear_cuenta(self, cliente_id, tipo, saldo_inicial, canal, beneficios=None):
        """
        Usa el FACTORY METHOD (semana 2): obtiene la fabrica concreta
        según el tipo y deja que el método plantilla registre la cuenta.
        Los DECORATOR (semana 8) se guardan como codigos y la ficha
        comercial se toma del FLYWEIGHT (semana 10) compartido.
        """
        fabrica = obtener_fabrica(tipo)          # elige la fabrica concreta
        numero, cuenta = fabrica.registrar_cuenta(cliente_id, None, saldo_inicial, canal)

        if beneficios:
            # La fila ya existe: persistimos la cadena de beneficios.
            Database().ejecutar(
                "UPDATE cuentas SET beneficios = ? WHERE numero = ?",
                (",".join(beneficios), numero),
            )
        decorada = armar_cuenta(tipo, saldo_inicial, beneficios)
        fabrica_flyweights.obtener("CUENTA", tipo).mostrar(contexto=numero)
        logger.evento("CREAR_CUENTA", f"tipo={tipo} numero={numero} canal={canal} beneficios={beneficios}")
        return numero, cuenta, decorada.descripcion()

    # ------------------------------------------------------------------
    # SEMANA 1 + SEMANA 3 - procesar una operacion (transaccion)
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # SEMANA 14 - STATE: la cuenta debe estar en un estado que
    # permita la operacion (ACTIVA / EN_REVISION / BLOQUEADA / CERRADA).
    # ------------------------------------------------------------------
    def validar_estado_cuenta(self, fila_cuenta, tipo):
        """Consulta al ESTADO de la cuenta (semana 14) si la operacion
        procede. Devuelve (permitido, motivo)."""
        estado = obtener_estado(fila_cuenta["estado_cuenta"])
        return estado.permitir_transaccion(tipo)

    # ------------------------------------------------------------------
    # SEMANA 13 - MEDIATOR: coordinacion central de la operacion.
    # SEMANA 1  + SEMANA 3: el mediador usa fraude y canales internamente.
    # ------------------------------------------------------------------
    def procesar_transaccion(self, cuenta, tipo, monto, cuenta_destino, canal, cliente):
        """Proceso completo de una operacion multicanal en tiempo real.

        1) ABSTRACT FACTORY (semana 3): arma la familia de artefactos
           del canal elegido (operacion + notificacion + auditoria).
        2) MEDIATOR (semana 13): coordina MEMENTO (deshacer), FRAUDE
           (semana 1), saldos, registro y el evento OBSERVER (semana 14).
        """
        # ---- SEMANA 3: familia de artefactos del canal elegido ----
        fabrica_canal = obtener_fabrica_canal(canal)
        operacion = fabrica_canal.crear_operacion(tipo, monto)
        notificacion = fabrica_canal.crear_notificacion()
        auditoria = fabrica_canal.crear_auditoria()

        auditoria.registrar(operacion.describir())

        # ---- SEMANA 13: el MEDIATOR coordina todo el flujo ----
        resultado = mediador.coordinar_transaccion(
            cuenta, tipo, monto, cuenta_destino, canal, cliente
        )
        # La notificacion del canal cierra el ciclo (semana 3).
        resultado["mensaje"] = notificacion.enviar(resultado["mensaje"])
        return resultado

    # ------------------------------------------------------------------
    # SEMANA 13 - MEMENTO: deshacer la ultima operacion de una cuenta
    # (la ruta /transacciones lo invoca via accion=deshacer).
    # ------------------------------------------------------------------
    def deshacer_transaccion(self, numero_cuenta):
        return mediador.deshacer_ultima(numero_cuenta)

    def mementos_pendientes(self):
        """Mementos disponibles por cuenta (informacion para la vista)."""
        return gestor_mementos.pendientes()

    # ------------------------------------------------------------------
    # Consultas para la interfaz grafica
    # ------------------------------------------------------------------
    # `cliente_id` = None significa ADMIN (ve todo). Con un valor,
    # el usuario CLIENTE solo ve su propia informacion (aislamiento).
    # ------------------------------------------------------------------
    def resumen_dashboard(self, cliente_id=None):
        db = Database()
        params = [cliente_id] if cliente_id else []
        cond_cliente = " WHERE c.cliente_id = ?" if cliente_id else ""

        total_clientes = (1 if cliente_id else
                          db.consulta_una("SELECT COUNT(*) n FROM clientes")["n"])
        total_cuentas = db.consulta_una(
            "SELECT COUNT(*) n FROM cuentas c" + cond_cliente, params
        )["n"]
        saldo_total = db.consulta_una(
            "SELECT COALESCE(SUM(c.saldo),0) s FROM cuentas c" + cond_cliente, params
        )["s"]
        transacciones = db.consulta_una(
            "SELECT COUNT(*) n FROM transacciones t "
            "LEFT JOIN cuentas c ON c.id = t.cuenta_id" + cond_cliente, params
        )["n"]
        alertas = db.consultar(
            "SELECT a.* FROM alertas_fraude a "
            "LEFT JOIN cuentas c ON c.id = a.cuenta_id" + cond_cliente +
            " ORDER BY a.fecha DESC",
            params,
        )
        alertas_pendientes = sum(1 for a in alertas if a["estado"] == "NO_REVISADA")
        prestamos = db.consultar(
            "SELECT * FROM prestamos p" + cond_cliente.replace("c.", "p.") +
            " ORDER BY p.fecha DESC",
            params,
        )
        inversiones = db.consultar(
            "SELECT * FROM inversiones i" + cond_cliente.replace("c.", "i.") +
            " ORDER BY i.fecha DESC",
            params,
        )
        return {
            "total_clientes": total_clientes,
            "total_cuentas": total_cuentas,
            "saldo_total": saldo_total,
            "transacciones": transacciones,
            "alertas": alertas[:5],
            "alertas_pendientes": alertas_pendientes,
            "prestamos": prestamos,
            "inversiones": inversiones,
        }

    def listar_clientes(self, cliente_id=None):
        if cliente_id:
            return Database().consultar(
                "SELECT * FROM clientes WHERE id = ? ORDER BY id", (cliente_id,)
            )
        return Database().consultar("SELECT * FROM clientes ORDER BY id")

    def listar_cuentas(self, cliente_id=None):
        sql = ("SELECT c.*, cl.nombre AS nombre_cliente FROM cuentas c "
               "LEFT JOIN clientes cl ON cl.id = c.cliente_id")
        parametros = []
        if cliente_id:
            sql += " WHERE c.cliente_id = ?"
            parametros.append(cliente_id)
        sql += " ORDER BY c.id"
        return Database().consultar(sql, parametros)

    def listar_transacciones(self, cliente_id=None):
        sql = ("SELECT t.*, cl.nombre AS nombre_cliente FROM transacciones t "
               "LEFT JOIN cuentas c ON c.id = t.cuenta_id "
               "LEFT JOIN clientes cl ON cl.id = c.cliente_id")
        parametros = []
        if cliente_id:
            sql += " WHERE c.cliente_id = ?"
            parametros.append(cliente_id)
        sql += " ORDER BY t.id DESC"
        return Database().consultar(sql, parametros)

    def listar_prestamos(self, cliente_id=None):
        sql = ("SELECT p.*, cl.nombre AS nombre_cliente FROM prestamos p "
               "LEFT JOIN clientes cl ON cl.id = p.cliente_id")
        parametros = []
        if cliente_id:
            sql += " WHERE p.cliente_id = ?"
            parametros.append(cliente_id)
        sql += " ORDER BY p.id DESC"
        return Database().consultar(sql, parametros)

    def listar_inversiones(self, cliente_id=None):
        sql = ("SELECT i.*, cl.nombre AS nombre_cliente FROM inversiones i "
               "LEFT JOIN clientes cl ON cl.id = i.cliente_id")
        parametros = []
        if cliente_id:
            sql += " WHERE i.cliente_id = ?"
            parametros.append(cliente_id)
        sql += " ORDER BY i.id DESC"
        return Database().consultar(sql, parametros)


    # ------------------------------------------------------------------
    # SEMANA 8 (Decorator) + SEMANA 10 (Flyweight): vista de cuentas
    # con beneficios reconstruidos y ficha comercial compartida.
    # SEMANA 14 (State): estado de ciclo de vida y transiciones validas.
    # ------------------------------------------------------------------
    def cuentas_con_detalles(self, cliente_id=None):
        cuentas = self.listar_cuentas(cliente_id=cliente_id)
        detalle = []
        for cta in cuentas:
            codigos = (cta["beneficios"] or "").split(",") if cta["beneficios"] else []
            cuenta_decorada = armar_cuenta(cta["tipo"], cta["saldo"], codigos)
            flyweight = fabrica_flyweights.obtener("CUENTA", cta["tipo"])
            estado = obtener_estado(cta["estado_cuenta"])
            detalle.append({
                "fila": cta,
                "codigos": codigos,
                "descripcion": cuenta_decorada.descripcion(),
                "cuota_mensual": cuenta_decorada.costo_mensual(),
                "ficha_comercial": flyweight.mostrar(),
                "estado": estado.nombre,                      # SEMANA 14 - STATE
                "transiciones": estado.transiciones(),        # transiciones validas
            })
        return detalle

    # ------------------------------------------------------------------
    # SEMANA 13 - Iterator: recorrido del arbol de cartera (Composite
    # de la semana 8) SIN recursion: la vista solo avanza el iterador.
    # ------------------------------------------------------------------
    def cartera(self, cliente_id=None):
        """Devuelve (raiz, filas_resumen) usando el ITERATOR.

        cliente_id None (ADMIN) -> CarteraGlobal con una cartera por cliente.
        """
        raiz = construir_cartera(cliente_id)
        filas = IteradorCartera(raiz).recorrer()
        return raiz, filas

    # ------------------------------------------------------------------
    # SEMANA 14 - Visitor: analisis de la cartera sin tocar las clases
    # del Composite (impuestos, riesgo, informe consolidado).
    # ------------------------------------------------------------------
    def analisis_cartera(self, cliente_id=None):
        """Corre los tres visitantes sobre el arbol de la cartera."""
        raiz = construir_cartera(cliente_id)
        resultados = []
        for visitante in (VisitanteImpuestos(), VisitanteRiesgo(), VisitanteInforme()):
            raiz.aceptar(visitante)
            resultados.append(visitante.resultado())
        return resultados

    # ------------------------------------------------------------------
    # SEMANA 10 - Flyweight: estadisticas de reuso de fichas.
    # ------------------------------------------------------------------
    def estadisticas_flyweight(self):
        return fabrica_flyweights.estadisticas()

    # ------------------------------------------------------------------
    # SEMANA 8 - DECORATOR: catalogo visible en el formulario de cuenta.
    # ------------------------------------------------------------------
    def catalogo_beneficios(self):
        return [
            {"codigo": codigo, **datos}
            for codigo, datos in CATALOGO_BENEFICIOS.items()
        ]


banco_service = BancoService()