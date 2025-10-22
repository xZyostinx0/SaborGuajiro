from flask import render_template, Blueprint, current_app, request, redirect, url_for, session, flash
from MySQLdb.cursors import DictCursor
from werkzeug.security import generate_password_hash

usuario_bp = Blueprint("usuario", __name__)

# ------------------------------
# LISTAR USUARIOS
# ------------------------------
@usuario_bp.route("/listado")
def listado_usuarios():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT U_id, U_nombre, U_correo, U_rol FROM t_usuarios ORDER BY U_id DESC")
    usuarios = cur.fetchall()
    cur.close()

    return render_template("usuarios/listado.html", usuarios=usuarios)


# ------------------------------
# EDITAR USUARIO
# ------------------------------
@usuario_bp.route("/editar/<int:id>")
def editar_usuario(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("SELECT * FROM t_usuarios WHERE U_id = %s", (id,))
    usuario = cur.fetchone()
    cur.close()

    if not usuario:
        flash("Usuario no encontrado", "warning")
        return redirect(url_for("usuario.listado_usuarios"))

    return render_template("usuarios/edit.html", usuario=usuario)


# ------------------------------
# ACTUALIZAR USUARIO
# ------------------------------
@usuario_bp.route("/actualizar/<int:id>", methods=["POST"])
def actualizar_usuario(id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    nombre = request.form.get("U_nombres")
    correo = request.form.get("U_correo")
    contrasena = request.form.get("U_contrasena")
    rol = request.form.get("U_rol")

    cur = current_app.mysql.connection.cursor()

    if contrasena:
        hashed = generate_password_hash(contrasena)
        cur.execute("""
            UPDATE t_usuarios 
            SET U_nombre=%s, U_correo=%s, U_contrasena=%s, U_rol=%s 
            WHERE U_id=%s
        """, (nombre, correo, hashed, rol, id))
    else:
        cur.execute("""
            UPDATE t_usuarios 
            SET U_nombre=%s, U_correo=%s, U_rol=%s 
            WHERE U_id=%s
        """, (nombre, correo, rol, id))

    current_app.mysql.connection.commit()
    cur.close()

    flash("Usuario actualizado correctamente ✅", "success")
    return redirect(url_for("usuario.listado_usuarios"))
