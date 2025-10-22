from flask import Blueprint, render_template, jsonify, session, redirect, url_for, current_app
from MySQLdb.cursors import DictCursor

admin_bp = Blueprint("admin", __name__)

# -----------------------------
# Dashboard (renderizado HTML)
# -----------------------------
@admin_bp.route("/dashboard")
def dashboard():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)

    # Total de pedidos completados (opcional)
    cur.execute("SELECT COUNT(*) AS pedidos_completados FROM t_pedidos WHERE PE_estado = 'terminado'")
    pedidos_completados = cur.fetchone()["pedidos_completados"]

    # Total ingresos
    cur.execute("SELECT IFNULL(SUM(I_monto), 0) AS total_ingresos FROM t_ingresos")
    total_ingresos = cur.fetchone()["total_ingresos"]

    # Total egresos
    cur.execute("SELECT IFNULL(SUM(M_monto), 0) AS total_egresos FROM t_movimientos WHERE M_tipo='egreso'")
    total_egresos = cur.fetchone()["total_egresos"]

    # Balance
    balance = total_ingresos - total_egresos

    cur.close()

    return render_template(
        "admin/admin.html",
        pedidos_completados=pedidos_completados,
        total_ingresos=total_ingresos,
        total_egresos=total_egresos,
        balance=balance
    )

# -----------------------------
# API para actualizar dashboard dinámicamente
# -----------------------------
@admin_bp.route("/api/dashboard_data")
def dashboard_data():
    if "U_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    cur = current_app.mysql.connection.cursor(DictCursor)

    # Total de pedidos completados
    cur.execute("SELECT COUNT(*) AS pedidos_completados FROM t_pedidos WHERE PE_estado='terminado'")
    pedidos_completados = cur.fetchone()["pedidos_completados"]

    # Total ingresos
    cur.execute("SELECT IFNULL(SUM(I_monto), 0) AS total_ingresos FROM t_ingresos")
    total_ingresos = cur.fetchone()["total_ingresos"]

    # Total egresos (desde t_movimientos)
    cur.execute("SELECT IFNULL(SUM(M_monto), 0) AS total_egresos FROM t_movimientos WHERE M_tipo='egreso'")
    total_egresos = cur.fetchone()["total_egresos"]

    cur.close()

    balance = total_ingresos - total_egresos

    return jsonify({
        "pedidos_completados": pedidos_completados,
        "total_ingresos": total_ingresos,
        "total_egresos": total_egresos,
        "balance": balance
    })
