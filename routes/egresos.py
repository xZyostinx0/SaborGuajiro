# from flask import Blueprint, render_template, session, redirect, url_for, current_app, flash, request
# from MySQLdb.cursors import DictCursor
# from uuid import uuid4

# egresos_bp = Blueprint("egresos", __name__)

# # 📋 Listado de egresos
# @egresos_bp.route("/")
# def listado_egresos():
#     if "U_id" not in session:
#         return redirect(url_for("login.index"))

#     cur = current_app.mysql.connection.cursor(DictCursor)
#     cur.execute("""
#         SELECT 
#             M_id AS EG_id,
#             M_fecha AS fecha,
#             M_descripcion AS descripcion,
#             M_monto AS cantidad,
#             M_uuid
#         FROM t_movimientos
#         WHERE M_tipo = 'egreso'
#         ORDER BY M_fecha DESC
#     """)
#     egresos = cur.fetchall()
#     cur.close()

#     return render_template("admin/egresos.html", egresos=egresos)


# # ➕ Guardar egreso nuevo
# @egresos_bp.route("/guardar", methods=["POST"])
# def guardar_egreso():
#     if "U_id" not in session:
#         return redirect(url_for("login.index"))

#     descripcion = request.form.get("descripcion")
#     monto = request.form.get("monto")
#     user_id = session.get("U_id")

#     if not descripcion or not monto or float(monto) <= 0:
#         flash("⚠️ Todos los campos son obligatorios y el monto debe ser mayor a 0", "warning")
#         return redirect(url_for("egresos.listado_egresos"))

#     egreso_uuid = str(uuid4())

#     cur = current_app.mysql.connection.cursor()
#     cur.execute("""
#         INSERT INTO t_movimientos (M_fecha, M_descripcion, M_monto, M_tipo, U_id, M_uuid)
#         VALUES (NOW(), %s, %s, 'egreso', %s, %s)
#     """, [descripcion, monto, user_id, egreso_uuid])
#     current_app.mysql.connection.commit()
#     cur.close()

#     flash("✅ Egreso registrado correctamente", "success")
#     return redirect(url_for("egresos.listado_egresos"))


# # ❌ Eliminar egreso
# @egresos_bp.route("/eliminar/<int:id>", methods=["POST"])
# def eliminar_egreso(id):
#     if "U_id" not in session:
#         return redirect(url_for("login.index"))

#     cur = current_app.mysql.connection.cursor()
#     cur.execute("DELETE FROM t_movimientos WHERE M_id = %s AND M_tipo = 'egreso'", [id])
#     current_app.mysql.connection.commit()
#     cur.close()

#     flash("🗑️ Egreso eliminado correctamente", "success")
#     return redirect(url_for("egresos.listado_egresos"))
from flask import Blueprint, render_template, session, redirect, url_for, current_app, flash, request
from MySQLdb.cursors import DictCursor
from uuid import uuid4

egresos_bp = Blueprint("egresos", __name__)

# 📋 Listado de egresos (Accesible para todos logueados)
@egresos_bp.route("/")
def listado_egresos():
    if "U_id" not in session:
        return redirect(url_for("login.index"))
    
    # ✅ Sin check de admin: Cualquier usuario logueado puede ver
    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("""
        SELECT 
            M_id AS EG_id,
            M_fecha AS fecha,
            M_descripcion AS descripcion,
            M_monto AS cantidad,
            M_uuid
        FROM t_movimientos
        WHERE M_tipo = 'egreso'
        ORDER BY M_fecha DESC
    """)
    egresos = cur.fetchall()
    cur.close()

    return render_template("admin/egresos.html", egresos=egresos)

# ➕ Guardar egreso nuevo (Sin cambios)
@egresos_bp.route("/guardar", methods=["POST"])
def guardar_egreso():
    if "U_id" not in session:
        return redirect(url_for("login.index"))
    
    descripcion = request.form.get("descripcion")
    monto = request.form.get("monto")
    user_id = session.get("U_id")
    
    if not descripcion or not monto or float(monto) <= 0:
        flash("⚠️ Todos los campos son obligatorios y el monto debe ser mayor a 0", "warning")
        return redirect(url_for("egresos.listado_egresos"))
    
    egreso_uuid = str(uuid4())
    
    cur = current_app.mysql.connection.cursor()
    cur.execute("""
        INSERT INTO t_movimientos (M_fecha, M_descripcion, M_monto, M_tipo, U_id, M_uuid)
        VALUES (NOW(), %s, %s, 'egreso', %s, %s)
    """, [descripcion, monto, user_id, egreso_uuid])
    current_app.mysql.connection.commit()
    cur.close()
    
    flash("✅ Egreso registrado correctamente", "success")
    return redirect(url_for("egresos.listado_egresos"))

# ❌ Eliminar egreso (Solo admins)
@egresos_bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar_egreso(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))
    
    # ✅ Check de admin: Solo admins pueden eliminar
    if session.get("U_rol") != "admin":
        flash("⚠️ No tienes permisos para eliminar egresos", "warning")
        # ✅ Agrega parámetro para SweetAlert
        return redirect(url_for("egresos.listado_egresos") + "?error=permisos")
    
    cur = current_app.mysql.connection.cursor()
    cur.execute("DELETE FROM t_movimientos WHERE M_id = %s AND M_tipo = 'egreso'", [id])
    current_app.mysql.connection.commit()
    cur.close()
    
    flash("🗑️ Egreso eliminado correctamente", "success")
    return redirect(url_for("egresos.listado_egresos"))