from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, jsonify
from MySQLdb.cursors import DictCursor
from uuid import uuid4
from datetime import datetime

pedidos_bp = Blueprint("pedidos", __name__)

# =========================================================
# 📋 LISTADO DE PEDIDOS (admin)
# =========================================================
@pedidos_bp.route("/")
def listado_pedidos():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("""
        SELECT pe.PE_id, pe.PE_fecha_hora, pe.PE_estado, pe.PE_total, pe.PE_mesa,
               u.U_nombre AS usuario
        FROM t_pedidos pe
        LEFT JOIN t_usuarios u ON u.U_id = pe.U_id
        ORDER BY pe.PE_fecha_hora DESC
    """)
    pedidos = cur.fetchall()
    cur.close()
    return render_template("admin/pedidos/listado.html", pedidos=pedidos)


# =========================================================
# ➕ AGREGAR PEDIDO (admin)
# =========================================================
@pedidos_bp.route("/agregar")
def agregar_pedido():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT PL_id, PL_nombre, PL_precio FROM t_platos")
    platos = cur.fetchall()
    cur.close()
    return render_template("admin/pedidos/agregar.html", platos=platos)


# =========================================================
# 💾 GUARDAR PEDIDO (admin)
# =========================================================
@pedidos_bp.route("/guardar", methods=["POST"])
def guardar_pedido():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    plato_id = request.form.get("plato_id")
    usuario_id = session["U_id"]

    if not plato_id:
        flash("Debe seleccionar un plato", "warning")
        return redirect(url_for("pedidos.agregar_pedido"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT PL_precio FROM t_platos WHERE PL_id = %s", [plato_id])
    precio_row = cur.fetchone()
    if not precio_row:
        flash("Plato no encontrado", "danger")
        cur.close()
        return redirect(url_for("pedidos.agregar_pedido"))

    precio = precio_row["PL_precio"]

    cur.execute("""
        INSERT INTO t_pedidos (PE_fecha_hora, PE_estado, PE_total, U_id, PE_uuid)
        VALUES (%s, %s, %s, %s, %s)
    """, (datetime.now(), 'pendiente', precio, usuario_id, str(uuid4())))
    current_app.mysql.connection.commit()
    cur.close()

    flash("Pedido registrado correctamente", "success")
    return redirect(url_for("pedidos.listado_pedidos"))


# =========================================================
# ✏️ EDITAR PEDIDO
# =========================================================
@pedidos_bp.route("/editar/<int:id>")
def editar_pedido(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT PE_id, PE_estado, PE_total FROM t_pedidos WHERE PE_id = %s", [id])
    pedido = cur.fetchone()
    cur.close()

    if not pedido:
        flash("Pedido no encontrado", "danger")
        return redirect(url_for("pedidos.listado_pedidos"))

    return render_template("admin/pedidos/editar.html", pedido=pedido)


# =========================================================
# 🔄 ACTUALIZAR PEDIDO
# =========================================================
@pedidos_bp.route("/actualizar/<int:id>", methods=["POST"])
def actualizar_pedido(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    estado = request.form.get("estado")
    total = request.form.get("total")

    cur = current_app.mysql.connection.cursor()
    cur.execute("""
        UPDATE t_pedidos
        SET PE_estado = %s, PE_total = %s
        WHERE PE_id = %s
    """, (estado, total, id))
    current_app.mysql.connection.commit()
    cur.close()

    flash("Pedido actualizado correctamente", "success")
    return redirect(url_for("pedidos.listado_pedidos"))


# =========================================================
# ❌ ELIMINAR PEDIDO
# =========================================================
@pedidos_bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar_pedido(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor()
    cur.execute("DELETE FROM t_pedidos WHERE PE_id = %s", [id])
    current_app.mysql.connection.commit()
    cur.close()

    flash("Pedido eliminado correctamente", "success")
    return redirect(url_for("pedidos.listado_pedidos"))


# =========================================================
# 🧾 FINALIZAR PEDIDO (desde el frontend JS)
# =========================================================
@pedidos_bp.route("/finalizar_pedido", methods=["POST"])
def finalizar_pedido():
    data = request.get_json()
    items = data.get("items", [])
    mesa = data.get("mesa", "").strip() or "Sin mesa"

    if not items:
        return jsonify({"success": False, "error": "El carrito está vacío"})

    cur = current_app.mysql.connection.cursor(DictCursor)

    try:
        # Calcular total
        total = sum(item["precio"] * item["cantidad"] for item in items)
        estado = "activo"

        # Insertar pedido
        cur.execute("""
            INSERT INTO t_pedidos (PE_fecha_hora, PE_total, PE_estado, PE_mesa)
            VALUES (NOW(), %s, %s, %s)
        """, (total, estado, mesa))
        pedido_id = cur.lastrowid

        # Insertar detalles
        for item in items:
            cur.execute("""
                INSERT INTO t_detalle_pedido (PE_id, PL_id, DP_cantidad, DP_precio_unitario)
                VALUES (%s, %s, %s, %s)
            """, (pedido_id, item["id"], item["cantidad"], item["precio"]))

        current_app.mysql.connection.commit()
        cur.close()

        return jsonify({"success": True, "pedido_id": pedido_id})

    except Exception as e:
        current_app.mysql.connection.rollback()
        print("❌ Error al finalizar pedido:", e)
        return jsonify({"success": False, "error": str(e)})


# =========================================================
# 📦 OBTENER PEDIDOS ACTIVOS (para frontend)
# =========================================================
@pedidos_bp.route("/obtener_activos", methods=["GET"])
def obtener_activos():
    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("""
        SELECT p.PE_id, p.PE_mesa, p.PE_estado, p.PE_total, 
               d.DP_cantidad, d.DP_precio_unitario, pl.PL_nombre
        FROM t_pedidos p
        LEFT JOIN t_detalle_pedido d ON p.PE_id = d.PE_id
        LEFT JOIN t_platos pl ON d.PL_id = pl.PL_id
        WHERE p.PE_estado = 'activo'
        ORDER BY p.PE_id DESC
    """)
    pedidos = cur.fetchall()
    cur.close()
    return jsonify({"success": True, "pedidos": pedidos})


# =========================================================
# 💰 MARCAR PEDIDO COMO PAGADO
# =========================================================
@pedidos_bp.route("/marcar_pagado/<int:id>", methods=["POST"])
def marcar_pagado(id):
    if "U_id" not in session:
        return jsonify({"success": False, "error": "No autorizado"})

    cur = current_app.mysql.connection.cursor(DictCursor)
    try:
        # Cambiar estado a 'pagado'
        cur.execute("""
            UPDATE t_pedidos
            SET PE_estado = 'pagado'
            WHERE PE_id = %s
        """, [id])
        current_app.mysql.connection.commit()

        # Obtener datos del pedido
        cur.execute("SELECT PE_total, PE_mesa FROM t_pedidos WHERE PE_id = %s", [id])
        pedido = cur.fetchone()

        if not pedido:
            return jsonify({"success": False, "error": "Pedido no encontrado"})

        # 🔹 Obtener los detalles del pedido (platos y cantidades)
        cur.execute("""
            SELECT pl.PL_nombre, d.DP_cantidad
            FROM t_detalle_pedido d
            INNER JOIN t_platos pl ON pl.PL_id = d.PL_id
            WHERE d.PE_id = %s
        """, [id])
        detalles = cur.fetchall()

        # Crear descripción más detallada
        if detalles:
            descripcion_items = ", ".join(
                [f"{d['PL_nombre']} x{d['DP_cantidad']}" for d in detalles]
            )
        else:
            descripcion_items = "Sin detalles registrados"

        usuario_id = session["U_id"]
        usuario_nombre = session.get("U_nombres", "Desconocido")

        # 🔹 Descripción más completa
        descripcion = f"Pedido mesa {pedido['PE_mesa']}: {descripcion_items} "
        monto = pedido["PE_total"]

        # Registrar ingreso
        cur.execute("""
            INSERT INTO t_ingresos (I_fecha, I_descripcion, I_monto, U_id, I_usuario_nombre)
            VALUES (NOW(), %s, %s, %s, %s)
        """, (descripcion, monto, usuario_id, usuario_nombre))
        current_app.mysql.connection.commit()

        cur.close()
        return jsonify({"success": True, "redirect_url": url_for("ingresos.listado_ingresos")})

    except Exception as e:
        current_app.mysql.connection.rollback()
        print("❌ Error al marcar pagado:", e)
        return jsonify({"success": False, "error": str(e)})
