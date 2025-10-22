from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from MySQLdb.cursors import DictCursor
from uuid import uuid4
from datetime import datetime

productos_bp = Blueprint("productos", __name__)

@productos_bp.route("/listado")
def listado():
    if "U_id" not in session or session.get("U_rol") != 1:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("""SELECT p.PRO_id, p.PRO_nombre, p.PRO_precio, p.PRO_descripcion, p.PRO_cantidad, p.PRO_fecha_hora, u.U_nombre AS usuario FROM t_productos p INNER JOIN t_usuarios u ON u.U_id = p.U_id ORDER BY p.PRO_fecha_hora DESC""")
    productos = cur.fetchall()
    return render_template("productos/listado.html", productos=productos)


@productos_bp.route("/agregar")
def agregar():
    if "U_id" not in session or session.get("U_rol") != 1:
        return redirect(url_for("login.index"))
    return render_template("productos/frmRegistro.html")


@productos_bp.route("/guardar", methods=["POST"])
def guardar():
    if "U_id" not in session or session.get("U_rol") != 1:
        return redirect(url_for("login.index"))

    nombre      = request.form.get("nombre")
    descripcion = request.form.get("descripcion")
    precio      = request.form.get("precio")
    cantidad    = request.form.get("cantidad") or 0
    usuario_id  = session["U_id"]

    if not nombre or not precio:
        flash("Nombre y precio son obligatorios", "warning")
        return redirect(url_for("productos.agregar"))

    cur = current_app.mysql.connection.cursor()
    cur.execute("""INSERT INTO t_productos (PRO_nombre, PRO_precio, PRO_descripcion, PRO_cantidad, PRO_fecha_hora, U_id, PRO_uuid) VALUES (%s, %s, %s, %s, %s, %s, %s)""", (nombre, precio, descripcion, cantidad, datetime.now(), usuario_id, uuid4()))
    current_app.mysql.connection.commit()

    flash("Producto agregado correctamente", "success")
    return redirect(url_for("productos.listado"))


@productos_bp.route("/editar/<int:id>")
def editar(id):
    if "U_id" not in session or session.get("U_rol") != 1:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT * FROM t_productos WHERE PRO_id = %s", [id])
    producto = cur.fetchone()

    if not producto:
        flash("Producto no encontrado", "danger")
        return redirect(url_for("productos.listado"))

    return render_template("productos/frmEditar.html", producto=producto)

@productos_bp.route("/actualizar/<int:id>", methods=["POST"])
def actualizar(id):
    if "U_id" not in session or session.get("U_rol") != 1:
        return redirect(url_for("login.index"))

    nombre      = request.form.get("nombre")
    descripcion = request.form.get("descripcion")
    precio      = request.form.get("precio")
    cantidad    = request.form.get("cantidad") or 0

    cur = current_app.mysql.connection.cursor()
    cur.execute("""UPDATE t_productos SET PRO_nombre=%s, PRO_precio=%s, PRO_descripcion=%s, PRO_cantidad=%s WHERE PRO_id=%s""", (nombre, precio, descripcion, cantidad, id))
    current_app.mysql.connection.commit()

    flash("Producto actualizado correctamente", "success")
    return redirect(url_for("productos.listado"))


@productos_bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    if "U_id" not in session or session.get("U_rol") != 1:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor()
    cur.execute("DELETE FROM t_productos WHERE PRO_id = %s", [id])
    current_app.mysql.connection.commit()

    flash("Producto eliminado correctamente", "success")
    return redirect(url_for("productos.listado"))
