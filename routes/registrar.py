from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from uuid import uuid4
from werkzeug.security import generate_password_hash
from MySQLdb.cursors import DictCursor

registrar_bp = Blueprint("usuarios", __name__)

# === Listar usuarios ===
@registrar_bp.route("/listado")
def listado_usuarios():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT U_id, U_nombre, U_correo, U_rol, U_uuid FROM t_usuarios")
    usuarios = cur.fetchall()
    return render_template("usuarios/agregar.html", usuarios=usuarios)


# === Formulario para agregar usuario ===
@registrar_bp.route("/agregar")
def agregar_usuario():
    if "U_id" not in session:
        return redirect(url_for("login.index"))
    return render_template("usuarios/agregar.html")


# === Guardar nuevo usuario ===
@registrar_bp.route("/guardar", methods=["POST"])
def guardar_usuario():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    nombre     = request.form.get("U_nombre")
    correo     = request.form.get("U_correo")
    rol        = request.form.get("U_rol")
    contrasena = request.form.get("U_contrasena")

    if not nombre or not correo or not rol or not contrasena:
        flash("Todos los campos son obligatorios", "warning")
        return redirect(url_for("usuarios.agregar_usuario"))

    cur = current_app.mysql.connection.cursor()
    cur.execute("""INSERT INTO t_usuarios (U_nombre, U_contrasena, U_correo, U_rol, U_uuid) VALUES (%s, %s, %s, %s, %s)""", (nombre, generate_password_hash(contrasena), correo, rol, str(uuid4())))
    current_app.mysql.connection.commit()

    flash("Usuario registrado correctamente", "success")
    return redirect(url_for("usuarios.listado_usuarios"))


@registrar_bp.route("/editar/<int:id>")
def editar_usuario(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT * FROM t_usuarios WHERE U_id = %s", [id])
    usuario = cur.fetchone()

    if not usuario:
        flash("Usuario no encontrado", "danger")
        return redirect(url_for("usuarios.listado_usuarios"))

    return render_template("usuarios/usuarios_edit.html", usuario=usuario)


@registrar_bp.route("/actualizar/<int:id>", methods=["POST"])
def actualizar_usuario(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    nombre = request.form.get("U_nombre")
    correo = request.form.get("U_correo")
    rol    = request.form.get("U_rol")
    contrasena = request.form.get("U_contrasena")  # opcional

    if contrasena:
        sql = """UPDATE t_usuarios SET U_nombre=%s, U_contrasena=%s, U_correo=%s, U_rol=%s WHERE U_id=%s """
        params = (nombre,
                  generate_password_hash(contrasena),
                  correo,
                  rol,
                  id)
    else:
        sql = """
            UPDATE t_usuarios
            SET U_nombre=%s, U_correo=%s, U_rol=%s
            WHERE U_id=%s
        """
        params = (nombre, correo, rol, id)

    cur = current_app.mysql.connection.cursor()
    cur.execute(sql, params)
    current_app.mysql.connection.commit()

    flash("Usuario actualizado correctamente", "success")
    return redirect(url_for("usuarios.listado_usuarios"))

@registrar_bp.route("/eliminar/<int:id>", methods=["GET","POST"])
def eliminar_usuario(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor()
    cur.execute("DELETE FROM t_usuarios WHERE U_id = %s", [id])
    current_app.mysql.connection.commit()

    flash("Usuario eliminado correctamente", "success")
    return redirect(url_for("usuarios.listado_usuarios"))
