from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from MySQLdb.cursors import DictCursor
from uuid import uuid4

ingresos_bp = Blueprint("ingresos", __name__)

# -------------------------
# LISTAR INGRESOS
# -------------------------
@ingresos_bp.route("/")
def listado_ingresos():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("""
        SELECT *
        FROM t_ingresos
        WHERE U_id = %s
        ORDER BY I_fecha DESC
    """, [session["U_id"]])
    ingresos = cur.fetchall()
    cur.close()

    return render_template("admin/ingresos.html", ingresos=ingresos)


# -------------------------
# AGREGAR NUEVO INGRESO
# -------------------------
@ingresos_bp.route("/agregar", methods=["POST"])
def agregar_ingreso():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    descripcion = request.form.get("descripcion")
    monto = request.form.get("monto")

    if not descripcion or not monto:
        flash("⚠️ Todos los campos son obligatorios", "warning")
        return redirect(url_for("ingresos.listado_ingresos"))

    ingreso_uuid = str(uuid4())

    cur = current_app.mysql.connection.cursor()
    cur.execute("""
        INSERT INTO t_ingresos (I_uuid, I_descripcion, I_monto, U_id)
        VALUES (%s, %s, %s, %s)
    """, [ingreso_uuid, descripcion, monto, session["U_id"]])
    current_app.mysql.connection.commit()
    cur.close()

    flash("✅ Ingreso agregado correctamente", "success")
    return redirect(url_for("ingresos.listado_ingresos"))


# -------------------------
# ELIMINAR INGRESO
# -------------------------
@ingresos_bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar_ingreso(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor()
    try:
        # 🔹 Verificar si el ingreso existe y pertenece al usuario actual
        cur.execute("SELECT * FROM t_ingresos WHERE I_id = %s AND U_id = %s", [id, session["U_id"]])
        ingreso = cur.fetchone()
        if not ingreso:
            flash("⚠️ Ingreso no encontrado o no puedes eliminarlo", "warning")
            return redirect(url_for("ingresos.listado_ingresos"))

        # 🔹 Eliminar solo ese ingreso
        cur.execute("DELETE FROM t_ingresos WHERE I_id = %s AND U_id = %s", [id, session["U_id"]])
        current_app.mysql.connection.commit()
        flash("🗑️ Ingreso eliminado correctamente", "success")

    except Exception as e:
        current_app.mysql.connection.rollback()
        flash(f"❌ Error al eliminar el ingreso: {e}", "danger")

    finally:
        cur.close()

    return redirect(url_for("ingresos.listado_ingresos"))
