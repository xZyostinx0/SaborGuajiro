import os
from flask import Blueprint, render_template, current_app, request, redirect, url_for, flash, session
from MySQLdb.cursors import DictCursor
from werkzeug.utils import secure_filename
from uuid import uuid4
from utils import allowed_file

menu_bp = Blueprint("menu", __name__)

# -------------------- #
#      VISTA MENÚ      #
# -------------------- #
@menu_bp.route("/menu")
def menu():
    cur = current_app.mysql.connection.cursor(DictCursor)
    cur.execute("""
        SELECT p.PL_id, p.PL_nombre, p.PL_descripcion, p.PL_precio, 
                p.PL_imagen, p.PL_estado, c.CA_nombre
        FROM t_platos p
        INNER JOIN t_categorias c ON p.CA_id = c.CA_id
        WHERE p.PL_eliminado = FALSE
        ORDER BY c.CA_nombre, p.PL_nombre
    """)

    platos = cur.fetchall()

    categorias = {}
    for plato in platos:
        if plato["PL_imagen"]:
            plato["PL_imagen_url"] = plato["PL_imagen"]
        else:
            plato["PL_imagen_url"] = None

        categorias.setdefault(plato["CA_nombre"], []).append(plato)

    return render_template("menu/menu.html", categorias=categorias)


# ----------------------------- #
#      GUARDAR NUEVO PLATO
# ----------------------------- #
@menu_bp.route("/guardar", methods=["POST"])
def guardar_plato():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    nombre       = request.form.get("nombre")
    precio       = request.form.get("precio")
    descripcion  = request.form.get("descripcion")
    categoria_id = request.form.get("categoria_id")
    imagen       = request.files.get("imagen")

    if not nombre or not precio or not descripcion or not categoria_id:
        flash("Todos los campos son obligatorios", "warning")
        return redirect(url_for("menu.menu"))

    filename = None
    if imagen and allowed_file(imagen.filename):
        filename = secure_filename(f"{uuid4().hex}_{imagen.filename}")

        upload_folder = os.path.join(current_app.root_path, "static", "uploads", "platos")
        os.makedirs(upload_folder, exist_ok=True)

        upload_path = os.path.join(upload_folder, filename)
        imagen.save(upload_path)

    cur = current_app.mysql.connection.cursor()
    cur.execute("""
        INSERT INTO t_platos (PL_nombre, PL_precio, PL_descripcion, CA_id, PL_img)
        VALUES (%s, %s, %s, %s, %s)
    """, (nombre, precio, descripcion, categoria_id, f"uploads/platos/{filename}" if filename else None))
    current_app.mysql.connection.commit()

    flash("Plato agregado correctamente", "success")
    return redirect(url_for("menu.menu"))
