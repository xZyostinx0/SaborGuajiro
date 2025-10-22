from flask import render_template, Blueprint, current_app, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash   
login_bp = Blueprint("login", __name__)

@login_bp.route("/")
def index():
    return render_template("log/login.html")

@login_bp.route("/login", methods=["POST"])
def login():
    usuario  = request.form["usuario"]
    password = request.form["password"]

    cur = current_app.mysql.connection.cursor()
    
    cur.execute("SELECT U_id, U_nombre, U_correo, U_contrasena, U_rol FROM t_usuarios WHERE U_correo = %s", [usuario])
    datos = cur.fetchone()

    if datos:
        hash_db = datos[3]
        if check_password_hash(hash_db, password): 
            session["U_id"]      = datos[0]
            session["U_nombres"] = datos[1]
            session["U_correo"]  = datos[2]
            session["U_rol"]     = datos[4]
            return redirect(url_for("admin.dashboard"))
    
    flash("Usuario o contraseña incorrectos")
    return redirect(url_for("login.index"))

@login_bp.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente")
    return redirect(url_for("login.index"))
