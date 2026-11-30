"""
==================================================================
 APP PRINCIPAL - Sistema Bancario Core (Flask)
==================================================================
 Interfaz grafica web del proyecto progresivo de patrones de diseño.

  - Semana 1 (Singleton)  : config_manager, database, logger,
                            fraud_detector, auth_service  (instancias unicas).
  - Semana 2 (Factory Method): creacion de cuentas (ruta /cuentas).
  - Semana 3 (Abstract Factory): familia multicanal por canal
                            (ruta /transacciones -> servicio central).
  - Semana 4 (Builder)    : prestamos (ruta /prestamos) e
                            inversiones (ruta /inversiones).
  - Semana 7 (Bridge)     : reportes multiformato (ruta /reportes).
  - Semana 8 (Composite)  : cartera financiera (ruta /cartera).
  - Semana 8 (Decorator)  : beneficios de cuenta (ruta /cuentas).
  - Semana 9 (Facade)     : proceso de credito (ruta /prestamos).
  - Semana 10 (Flyweight) : ficha comercial compartida por producto.
  - Semana 10 (Proxy)     : reporte crediticio protegido (ruta
                            /clientes/reporte/<id>).

  PATRONES DE COMPORTAMIENTO:
  - Semana 13 (Iterator)  : recorrido de la cartera (ruta /cartera).
  - Semana 13 (Mediator)  : coordinacion de transacciones (via
                            banco_service -> MediadorBancario).
  - Semana 13 (Memento)   : deshacer transaccion (ruta /transacciones).
  - Semana 14 (Observer)  : bus de eventos (ruta /observador).
  - Semana 14 (State)     : ciclo de vida de la cuenta (ruta /cuentas).
  - Semana 14 (Visitor)   : analisis de cartera (ruta /cartera).
  - Semana 15 (Command)   : cola de operaciones (ruta /operaciones).
  - Semana 15 (Strategy)  : tasa de credito (en facade.py -> /prestamos).
  - Semana 15 (Template Method): cierre diario (ruta /cumplimiento).

 ROLES:
  - ADMIN  : administra el sistema y los usuarios / ve todo.
  - CLIENTE: entra con su usuario y solo ve y opera SU cartera.

 Rutas publicas: /login y /registro.
 Ejecutar:  python app.py   (abre http://127.0.0.1:5000)
==================================================================
"""

from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for, flash, session,
)

from config_manager import config
from database import Database
from logger import logger
from fraud_detector import detector_fraude
from banco_service import banco_service
from kyc_aml_service import servicio_cumplimiento
from auth_service import auth_service
from builders import (
    InversionBuilder,
    InversionDirector,
)

# ---- SEMANA 7 (Bridge) / SEMANA 9 (Facade) / SEMANA 10 (Proxy) ----
from bridge import obtener_reporte, TIPOS_REPORTE, FORMATOS
from facade import FachadaCredito
from proxy import proxy_reportes

# ---- SEMANA 13 (Iterator / Mediator / Memento) ----
from iterator import IteradorTransacciones
from observer import bus, OBSERVADORES_DISPONIBLES
from state import transicionar
from command import cola_comandos, armar_comando
from template_method import CierreDiarioEstandar, CierreDiarioRegulatorio

# La fachada es unica para todo el proceso de credito.
fachada_credito = FachadaCredito()

app = Flask(__name__)
app.secret_key = "banco-patrones-seguridad"
app.config["TEMPLATES_AUTO_RELOAD"] = True


# =================================================================
# CONTROLES DE ACCESO (decoradores)
# =================================================================
def login_requerido(rol=None):
    """Decorador: exige sesión iniciada y, si se indica, un rol concreto."""
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            if "usuario_id" not in session:
                flash("Inicia sesión para entrar al sistema financiero.", "error")
                return redirect(url_for("login", siguiente=request.path))
            if rol and session.get("rol") != rol:
                flash("No tienes permisos para acceder a esta seccion.", "error")
                return redirect(url_for("inicio"))
            return funcion(*args, **kwargs)
        return envoltura
    return decorador


def ambito_cliente():
    """Devuelve el cliente_id del usuario CLIENTE o None si es ADMIN."""
    return session.get("cliente_id")


@app.context_processor
def inyectar_configuracion():
    """ConfigManager (Singleton, semana 1) disponible en todos los templates."""
    return {"config": config}


# =================================================================
# AUTENTICACION (rutas publicas)
# =================================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        usuario, codigo = auth_service.autenticar(username, password)
        if codigo == "OK":
            session.clear()
            session.update(auth_service.inicializar_session(usuario))
            logger.evento("LOGIN", f"{username} rol={session['rol']}")
            flash(f"Bienvenido, {session['nombre']}.", "ok")
            siguiente = request.form.get("siguiente") or url_for("inicio")
            return redirect(siguiente if siguiente.startswith("/") else url_for("inicio"))
        mensajes = {
            "USUARIO_NO_EXISTE": "Usuario no registrado.",
            "INACTIVO": "Cuenta desactivada. Contacta al administrador.",
            "CLAVE_INCORRECTA": "Contraseña incorrecta.",
        }
        flash(mensajes.get(codigo, "No se pudo iniciar sesión."), "error")
        return redirect(url_for("login"))
    return render_template("login.html", siguiente=request.args.get("siguiente", ""))


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        datos = {
            "nombre": request.form.get("nombre", "").strip(),
            "identificacion": request.form.get("identificacion", "").strip(),
            "email": request.form.get("email", "").strip(),
            "telefono": request.form.get("telefono", "").strip(),
            "ocupacion": request.form.get("ocupacion", "").strip(),
        }
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            auth_service.registrar_cliente_nuevo(datos, username, password)
            flash(
                "Ficha registrada con KYC/AML y usuario creado. Ya puedes iniciar sesión.",
                "ok",
            )
            return redirect(url_for("login"))
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("registro"))
    return render_template("registro.html")


@app.route("/logout")
def logout():
    logger.evento("LOGOUT", session.get("username", "anónimo"))
    session.clear()
    flash("Sesion cerrada.", "ok")
    return redirect(url_for("login"))


# =================================================================
# DASHBOARD
# =================================================================
@app.route("/")
@login_requerido()
def inicio():
    return render_template(
        "index.html",
        datos=banco_service.resumen_dashboard(cliente_id=ambito_cliente()),
    )


# =================================================================
# CLIENTES (ficha financiera; el CLIENTE solo ve la suya)
# =================================================================
@app.route("/clientes")
@login_requerido()
def clientes():
    return render_template(
        "clientes.html",
        clientes=banco_service.listar_clientes(cliente_id=ambito_cliente()),
    )


# -----------------------------------------------------------------
# SEMANA 10 - PROXY: reporte crediticio con control de acceso,
# cache y auditoria. La vista NUNCA toca el sujeto real.
# -----------------------------------------------------------------
@app.route("/clientes/reporte/<int:cliente_id>")
@login_requerido()
def reporte_crediticio(cliente_id):
    try:
        reporte = proxy_reportes.obtener_reporte(
            session.get("cliente_id"), session.get("rol"), cliente_id
        )
    except PermissionError as exc:
        flash(str(exc), "error")
        return redirect(url_for("clientes"))
    flash(
        f"Reporte {'servido desde cache' if reporte['desde_cache'] else 'generado ahora'} "
        f"(score {reporte['score']} via {reporte['fuente_score']}).",
        "ok",
    )
    return render_template("reporte_crediticio.html", reporte=reporte)


# =================================================================
# SEMANA 8  - CARTERA -> COMPOSITE (arbol de productos por cliente)
# SEMANA 13 - ITERATOR  -> recorrido del arbol sin recursion
# SEMANA 14 - VISITOR   -> impuestos, riesgo e informe consolidado
# =================================================================
@app.route("/cartera")
@login_requerido()
def cartera():
    raiz, filas = banco_service.cartera(cliente_id=ambito_cliente())
    analisis = banco_service.analisis_cartera(cliente_id=ambito_cliente())
    return render_template(
        "cartera.html",
        raiz=raiz,
        filas=filas,          # [(nivel, nombre, valor), ...] via ITERATOR
        analisis=analisis,    # resultados de los tres VISITOR
        neto=raiz.valor(),
    )


# =================================================================
# SEMANA 7 - REPORTES -> BRIDGE (reporte x formato, combinables)
# =================================================================
@app.route("/reportes", methods=["GET"])
@login_requerido()
def reportes():
    tipo = request.args.get("tipo", "CUENTAS")
    formato = request.args.get("formato", "HTML")
    reporte = obtener_reporte(tipo, formato)
    respuesta = reporte.generar()       # el BRIDGE une ambas dimensiones
    es_html = respuesta.lstrip().startswith("<h3>")
    return render_template(
        "reportes.html",
        salida=respuesta,
        es_html=es_html,
        tipo_elegido=tipo,
        formato_elegido=formato,
        tipos=list(TIPOS_REPORTE.keys()),
        formatos=list(FORMATOS.keys()),
    )


# =================================================================
# CUMPLIMIENTO (panel regulatorio KYC/AML, solo administradores)
# SEMANA 15 - TEMPLATE METHOD: el cierre diario fija la secuencia
# de pasos; cada variante (estandar/regulatoria) personaliza pasos.
# =================================================================
@app.route("/cumplimiento", methods=["GET", "POST"])
@login_requerido(rol="ADMIN")
def cumplimiento():
    """Panel de cumplimiento regulatorio (KYC / AML + cierre diario)."""
    if request.method == "POST":
        if request.form.get("accion") == "cierre":
            variante = request.form.get("variante", "ESTANDAR")
            proceso = CierreDiarioRegulatorio() if variante == "REGULATORIO" else CierreDiarioEstandar()
            # [SEMANA 15 - TEMPLATE METHOD] `ejecutar()` fija el esqueleto:
            # prerequisitos -> riesgo -> conciliacion -> reporte (hook) -> notificar.
            pasos = proceso.ejecutar()
            for paso, estado, detalle in pasos:
                flash(f"{proceso.nombre} | {paso} - {estado}: {detalle}", "ok")
        else:
            servicio_cumplimiento.recalcular_clientes()
            flash("Riesgo AML recalculado para todos los clientes", "ok")
        return redirect(url_for("cumplimiento"))
    return render_template(
        "cumplimiento.html", clientes=banco_service.listar_clientes()
    )


# =================================================================
# PANEL ADMINISTRADOR (gestion de usuarios del sistema)
# =================================================================
@app.route("/admin", methods=["GET", "POST"])
@login_requerido(rol="ADMIN")
def panel_admin():
    """El admin crea usuarios y activa/desactiva o cambia roles."""
    if request.method == "POST":
        accion = request.form.get("accion")
        try:
            if accion == "crear":
                username = request.form.get("username", "").strip()
                password = request.form.get("password", "")
                rol = request.form.get("rol", "CLIENTE")
                cliente_id = request.form.get("cliente_id") or None
                auth_service.crear_usuario(username, password, rol, cliente_id)
                flash(f"Usuario {username} creado con rol {rol}.", "ok")
            elif accion == "estado":
                auth_service.cambiar_estado(
                    request.form.get("usuario_id"),
                    request.form.get("activo") == "1",
                )
                flash("Estado del usuario actualizado.", "ok")
            elif accion == "rol":
                auth_service.cambiar_rol(
                    request.form.get("usuario_id"),
                    request.form.get("rol"),
                )
                flash("Rol del usuario actualizado.", "ok")
        except ValueError as exc:
            flash(str(exc), "error")
        return redirect(url_for("panel_admin"))

    return render_template(
        "admin_usuarios.html",
        usuarios=auth_service.listar_usuarios(),
        clientes=banco_service.listar_clientes(),
    )


# =================================================================
# CUENTAS  ->  SEMANA 2: FACTORY METHOD
#             SEMANA 8: DECORATOR (beneficios opcionales)
#             SEMANA 10: FLYWEIGHT (ficha comercial compartida)
# =================================================================
@app.route("/cuentas", methods=["GET", "POST"])
@login_requerido()
def cuentas():
    if request.method == "POST":
        # El CLIENTE siempre opera sobre su ficha; el ADMIN elige el cliente.
        cliente_id = int(session.get("cliente_id") or request.form.get("cliente_id"))
        tipo = request.form.get("tipo")
        saldo = float(request.form.get("saldo") or 0)
        canal = request.form.get("canal", "WEB")
        # [SEMANA 8 - DECORATOR] checkboxes de beneficios opcionales.
        beneficios = request.form.getlist("beneficios")

        # [SEMANA 2 - FACTORY METHOD] La creacion concreta queda delegada
        # en banco_service.crear_cuenta() -> obtener_fabrica(tipo). El
        # DECORATOR envuelve la base con los beneficios elegidos.
        numero, cuenta, descripcion = banco_service.crear_cuenta(
            cliente_id, tipo, saldo, canal, beneficios=beneficios
        )
        flash(
            f"Cuenta {numero} creada ({cuenta.tipo}) por el canal {canal}. "
            f"Paquete: {descripcion}",
            "ok",
        )
        return redirect(url_for("cuentas"))

    return render_template(
        "cuentas.html",
        cuentas=banco_service.cuentas_con_detalles(cliente_id=ambito_cliente()),
        clientes=banco_service.listar_clientes(),
        tipos=["AHORRO", "CORRIENTE", "INVERSION"],
        canales=config.canales(),
        beneficios=[
            {"codigo": b["codigo"], "etiqueta": b["etiqueta"], "cuota": b["cuota"]}
            for b in banco_service.catalogo_beneficios()
        ],
        estadisticas_flyweight=banco_service.estadisticas_flyweight(),
    )


# -----------------------------------------------------------------
# SEMANA 14 - STATE: transicion de estado de una cuenta. El objeto
# estado actual valida si el cambio es permitido; si no lo es, se
# rechaza sin tocar la base de datos.
# -----------------------------------------------------------------
@app.route("/cuentas/<int:cuenta_id>/estado", methods=["POST"])
@login_requerido()
def cambiar_estado_cuenta(cuenta_id):
    nuevo = request.form.get("estado")
    cuenta = Database().consulta_una("SELECT * FROM cuentas WHERE id = ?", (cuenta_id,))
    if cuenta is None:
        flash("Cuenta inexistente.", "error")
        return redirect(url_for("cuentas"))
    # Aislamiento: un CLIENTE solo gestiona sus propias cuentas.
    if ambito_cliente() and cuenta["cliente_id"] != ambito_cliente():
        flash("Solo puedes gestionar tus propias cuentas.", "error")
        return redirect(url_for("cuentas"))
    try:
        anterior = transicionar(cuenta_id, nuevo)
        flash(f"Cuenta {cuenta['numero']}: {anterior} -> {nuevo}.", "ok")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("cuentas"))


# =================================================================
# SEMANA 15 - COMMAND: cola de operaciones con ejecucion en lote
# y deshacer (los comandos usan el MEMENTO de la semana 13 y el
# MEDIATOR de la semana 13 como receptor).
# =================================================================
@app.route("/operaciones", methods=["GET", "POST"])
@login_requerido()
def operaciones():
    if request.method == "POST":
        accion = request.form.get("accion", "encolar")
        if accion == "encolar":
            numero = request.form.get("numero_cuenta")
            cuenta = Database().consulta_una(
                "SELECT * FROM cuentas WHERE numero = ?", (numero,)
            )
            if cuenta is None or (
                ambito_cliente() and cuenta["cliente_id"] != ambito_cliente()
            ):
                flash("Cuenta origen invalida.", "error")
                return redirect(url_for("operaciones"))
            tipo = request.form.get("tipo")
            monto = float(request.form.get("monto") or 0)
            destino = request.form.get("cuenta_destino", "").strip() or None
            comando = armar_comando(tipo, cuenta, monto, destino)
            cola_comandos.encolar(comando)
            flash(f"Comando encolado: {comando.descripcion()}", "ok")
        elif accion == "ejecutar":
            resultados = cola_comandos.ejecutar_cola()
            if not resultados:
                flash("La cola esta vacia: encola comandos primero.", "error")
            for comando, ok, mensaje in resultados:
                flash(
                    f"{'OK' if ok else 'FALLO'} -> {mensaje}",
                    "ok" if ok else "error",
                )
        elif accion == "deshacer":
            comando = cola_comandos.deshacer_ultimo()
            if comando:
                flash(f"Comando deshecho: {comando.descripcion()}", "ok")
            else:
                flash("No hay comandos aprobados para deshacer.", "error")
        return redirect(url_for("operaciones"))

    return render_template(
        "operaciones.html",
        cuentas=banco_service.listar_cuentas(cliente_id=ambito_cliente()),
        tipos=["DEPOSITO", "RETIRO", "TRANSFERENCIA"],
        pendientes=cola_comandos.pendientes(),
        ejecutados=cola_comandos.ejecutados(),
    )


# =================================================================
# SEMANA 14 - OBSERVER: panel del bus de eventos. Permite suscribir
# y quitar oyentes en caliente y revisa el historial de eventos.
# =================================================================
@app.route("/observador", methods=["GET", "POST"])
@login_requerido()
def observador():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        evento = request.form.get("evento", "TRANSACCION")
        observador_obj = OBSERVADORES_DISPONIBLES.get(nombre)
        if observador_obj is None:
            flash("Observador desconocido.", "error")
            return redirect(url_for("observador"))
        if request.form.get("accion") == "suscribir":
            bus.suscribir(evento, observador_obj)
            flash(f"{nombre} suscrito al evento {evento}.", "ok")
        else:
            if bus.quitar(evento, observador_obj):
                flash(f"{nombre} dejara de escuchar {evento}.", "ok")
            else:
                flash(f"{nombre} no estaba suscrito a {evento}.", "error")
        return redirect(url_for("observador"))

    # Suscripciones activas por observador, para la vista.
    detalle = {
        nombre: bus.suscriptores("TRANSACCION")
        for nombre in OBSERVADORES_DISPONIBLES
    }
    return render_template(
        "observador.html",
        nombres=list(OBSERVADORES_DISPONIBLES.keys()),
        detalle=detalle,
        eventos=bus.eventos(30),
    )


# =================================================================
# TRANSACCIONES -> SEMANA 1 (fraude) + SEMANA 3 (abstract factory)
#                  SEMANA 13 (mediator + memento: deshacer)
#                  SEMANA 14 (state: estados de la cuenta)
# =================================================================
@app.route("/transacciones", methods=["GET", "POST"])
@login_requerido()
def transacciones():
    if request.method == "POST":
        accion = request.form.get("accion", "operar")

        # ---- SEMANA 13 - MEMENTO: deshacer la ultima operacion ----
        if accion == "deshacer":
            numero = request.form.get("numero_cuenta")
            memento = banco_service.deshacer_transaccion(numero)
            if memento:
                flash(
                    f"Operacion revertida: {numero} vuelve a saldo "
                    f"{memento.saldo:.2f} {config.moneda()}.", "ok"
                )
            else:
                flash(f"No hay operaciones para deshacer en {numero}.", "error")
            return redirect(url_for("transacciones"))

        numero_cuenta = request.form.get("numero_cuenta")
        tipo = request.form.get("tipo")
        monto = float(request.form.get("monto") or 0)
        cuenta_destino = request.form.get("cuenta_destino", "").strip() or None
        canal = request.form.get("canal", "WEB")

        cuenta = Database().consulta_una(
            "SELECT * FROM cuentas WHERE numero = ?", (numero_cuenta,)
        )
        if cuenta is None:
            flash(f"Cuenta origen {numero_cuenta} no encontrada", "error")
            return redirect(url_for("transacciones"))

        # Aislamiento: un CLIENTE solo puede operar sus propias cuentas.
        if ambito_cliente() and cuenta["cliente_id"] != ambito_cliente():
            flash("Solo puedes operar con tus propias cuentas.", "error")
            return redirect(url_for("transacciones"))

        # ---- SEMANA 14 - STATE: el estado de la cuenta decide ----
        permitido, motivo_estado = banco_service.validar_estado_cuenta(cuenta, tipo)
        if not permitido:
            flash(f"Operacion rechazada: {motivo_estado}", "error")
            return redirect(url_for("transacciones"))

        cliente = Database().consulta_una(
            "SELECT * FROM clientes WHERE id = ?", (cuenta["cliente_id"],)
        )
        if tipo == "TRANSFERENCIA" and not cuenta_destino:
            flash("Las transferencias necesitan una cuenta destino", "error")
            return redirect(url_for("transacciones"))

        # [SEMANA 1 + SEMANA 3 + SEMANA 13] El servicio central delega
        # en el MEDIATOR, que coordina fraude (semana 1), memento y
        # publica el evento al bus OBSERVER (semana 14).
        resultado = banco_service.procesar_transaccion(
            cuenta, tipo, monto, cuenta_destino or "-", canal, cliente
        )
        flash(
            f"{'OK' if resultado['ok'] else 'BLOQUEADA'}: {resultado['mensaje']} ",
            "ok" if resultado["ok"] else "error",
        )
        return redirect(url_for("transacciones"))

    mementos = banco_service.mementos_pendientes()   # SEMANA 13 - MEMENTO
    if ambito_cliente():
        propias = {
            c["numero"] for c in banco_service.listar_cuentas(cliente_id=ambito_cliente())
        }
        mementos = {n: q for n, q in mementos.items() if n in propias}
    # SEMANA 13 - ITERATOR: la lista de transacciones se recorre con
    # un iterador que filtra por tipo y pagina los resultados.
    filas = banco_service.listar_transacciones(cliente_id=ambito_cliente())
    iterador = IteradorTransacciones(
        filas,
        pagina=int(request.args.get("pagina", 1) or 1),
        por_pagina=8,
        tipo=request.args.get("tipo") or None,
    )
    return render_template(
        "transacciones.html",
        transacciones=iterador.pagina(),
        pagina=iterador.pagina_actual,
        total_paginas=iterador.total_paginas(),
        filtro=iterador.filtro_actual,
        cuentas=banco_service.listar_cuentas(cliente_id=ambito_cliente()),
        tipos=["DEPOSITO", "RETIRO", "TRANSFERENCIA"],
        canales=config.canales(),
        mementos=mementos,
    )


# =================================================================
# PRESTAMOS  ->  SEMANA 4: BUILDER + DIRECTOR (subsistema interno)
#                SEMANA 9: FACADE (ventanilla unica del credito)
# =================================================================
@app.route("/prestamos", methods=["GET", "POST"])
@login_requerido()
def prestamos():
    if request.method == "POST":
        cliente_id = int(session.get("cliente_id") or request.form.get("cliente_id"))
        tipo = request.form.get("tipo")
        monto = float(request.form.get("monto") or 0)
        plazo = int(request.form.get("plazo") or 12)

        # [SEMANA 9 - FACADE] Una sola llamada coordina TODO el proceso:
        # KYC/AML (semana 1) -> buró de credito via ADAPTER (semana 7)
        # -> antifraude (semana 1) -> capacidad de pago -> registro del
        # prestamo con el BUILDER (semana 4).
        resultado = fachada_credito.evaluar_solicitud(cliente_id, tipo, monto, plazo)

        detalle = " | ".join(f"{p[0]}: {p[2]}" for p in resultado["pasos"])
        if resultado["aprobado"]:
            flash(f"Prestamo APROBADO. Cuota: {resultado['cuota']:.2f} {config.moneda()}. "
                  f"Evaluacion -> {detalle}", "ok")
        else:
            flash(f"Prestamo RECHAZADO: {resultado['motivo']}. Evaluacion -> {detalle}", "error")
        return redirect(url_for("prestamos"))

    return render_template(
        "prestamos.html",
        prestamos=banco_service.listar_prestamos(cliente_id=ambito_cliente()),
        clientes=banco_service.listar_clientes(),
        tipos=["PERSONAL", "HIPOTECARIO", "VEHICULAR"],
    )


# =================================================================
# INVERSIONES  ->  SEMANA 4: BUILDER + DIRECTOR
# =================================================================
@app.route("/inversiones", methods=["GET", "POST"])
@login_requerido()
def inversiones():
    if request.method == "POST":
        cliente_id = int(session.get("cliente_id") or request.form.get("cliente_id"))
        perfil = request.form.get("perfil", "MODERADO")
        monto = float(request.form.get("monto") or 0)
        meses = int(request.form.get("plazo") or 12)

        cliente = Database().consulta_una(
            "SELECT * FROM clientes WHERE id = ?", (cliente_id,)
        )
        director = InversionDirector()
        builder = InversionBuilder()
        # [SEMANA 4 - BUILDER] El director arma la inversion según el perfil.
        if perfil == "CONSERVADOR":
            director.conservador(builder, cliente_id, cliente["nombre"], monto, meses)
        elif perfil == "AGRESIVO":
            director.agresivo(builder, cliente_id, cliente["nombre"], monto, meses)
        else:
            director.moderado(builder, cliente_id, cliente["nombre"], monto, meses)

        inversion = builder.construir()
        flash(
            f"Inversion {inversion.tipo} creada. "
            f"Rentabilidad estimada: {inversion.rentabilidad():.2f} {config.moneda()}",
            "ok",
        )
        return redirect(url_for("inversiones"))

    return render_template(
        "inversiones.html",
        inversiones=banco_service.listar_inversiones(cliente_id=ambito_cliente()),
        clientes=banco_service.listar_clientes(),
        perfiles=["CONSERVADOR", "MODERADO", "AGRESIVO"],
    )


# =================================================================
# FRAUDE - panel de alertas en tiempo real (cada cliente ve las suyas)
# =================================================================
@app.route("/fraude", methods=["GET", "POST"])
@login_requerido()
def fraude():
    if request.method == "POST":
        alerta_id = request.form.get("alerta_id")
        Database().ejecutar(
            "UPDATE alertas_fraude SET estado = 'REVISADA' WHERE id = ?",
            (int(alerta_id),),
        )
        flash("Alerta de fraude marcada como revisada", "ok")
        return redirect(url_for("fraude"))
    return render_template(
        "fraude.html",
        alertas=detector_fraude.listar_alertas(cliente_id=ambito_cliente()),
    )


if __name__ == "__main__":
    print("=" * 60)
    print(" SISTEMA BANCARIO CORE - Proyecto de Patrones de Diseño")
    print(" Abre en tu navegador:  http://127.0.0.1:5000")
    print(" " * 2 + "admin/admin123  (administrador)")
    print(" " * 2 + "maria/1234  o  luis/1234  (clientes de ejemplo)")
    print("=" * 60)
    app.run(host="127.0.0.1", port=5000, debug=True)