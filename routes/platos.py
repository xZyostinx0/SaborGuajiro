from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from MySQLdb.cursors import DictCursor
from werkzeug.utils import secure_filename
from uuid import uuid4
from datetime import datetime
import os
from utils import allowed_file

platos_bp = Blueprint("platos", __name__)

UPLOAD_FOLDER = "static/uploads"

# -------------------------
# LISTADO DE PLATOS
# -------------------------
@platos_bp.route("/listado")
def listado_platos():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    
    # Obtener categorías
    cur.execute("SELECT CA_id, CA_nombre FROM t_categorias")
    categorias = cur.fetchall()
    
    # Obtener platos con categoría (solo activos)
    cur.execute("""
        SELECT p.PL_id, p.PL_nombre, p.PL_descripcion, p.PL_precio, c.CA_nombre, p.PL_imagen
        FROM t_platos p
        INNER JOIN t_categorias c ON p.CA_id = c.CA_id
        WHERE p.PL_eliminado = FALSE
        ORDER BY p.PL_id DESC
    """)
    platos = cur.fetchall()
    cur.close()

    return render_template("platos/create.html", platos=platos, categorias=categorias)

# -------------------------
# FORMULARIO PARA AGREGAR
# -------------------------
@platos_bp.route("/agregar")
def agregar_plato():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    
    # Obtener categorías
    cur.execute("SELECT CA_id, CA_nombre FROM t_categorias")
    categorias = cur.fetchall()

    # Obtener los platos existentes (solo los no eliminados)
    cur.execute("""
        SELECT p.PL_id, p.PL_nombre, p.PL_descripcion, p.PL_precio, c.CA_nombre, p.PL_imagen
        FROM t_platos p
        INNER JOIN t_categorias c ON p.CA_id = c.CA_id
        WHERE p.PL_eliminado = FALSE
        ORDER BY p.PL_id DESC
    """)
    platos = cur.fetchall()
    
    cur.close()

    # Ahora envías tanto las categorías como los platos
    return render_template("platos/create.html", categorias=categorias, platos=platos)

# -------------------------
# GUARDAR PLATO NUEVO
# -------------------------
@platos_bp.route("/crear", methods=["GET", "POST"])
def crear():
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    nombre      = request.form.get("PL_nombre")
    descripcion = request.form.get("PL_descripcion")
    precio      = request.form.get("PL_precio")
    categoria   = request.form.get("CA_id")  
    estado      = request.form.get("PL_estado", "disponible")
    imagen      = request.files.get("PL_imagen")

    if not nombre or not descripcion or not precio or not categoria or not imagen:
        flash("Todos los campos son obligatorios", "warning")
        return redirect(url_for("platos.agregar_plato"))

    now = datetime.now().strftime("%Y%m%d%H%M%S")
    NuevoNombre = f"{now}_{secure_filename(imagen.filename)}"
    upload_folder = os.path.join(current_app.root_path, "static", "uploads")
    imagen.save(os.path.join(upload_folder, NuevoNombre))

    uuid = str(uuid4())

    cur = current_app.mysql.connection.cursor()
    cur.execute("""
        INSERT INTO t_platos (PL_nombre, PL_descripcion, PL_imagen, PL_precio, CA_id, PL_estado, PL_uuid, PL_eliminado)
        VALUES (%s, %s, %s, %s, %s, %s, %s, FALSE)
    """, (nombre, descripcion, NuevoNombre, precio, categoria, estado, uuid))
    current_app.mysql.connection.commit()
    cur.close()

    flash("Plato agregado correctamente", "success")
    return redirect(url_for("platos.listado_platos"))

# -------------------------
# EDITAR PLATO (FORMULARIO)
# -------------------------
@platos_bp.route("/editar/<int:PL_id>")
def editar(PL_id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    cur = current_app.mysql.connection.cursor(DictCursor)
    # Obtener el plato
    cur.execute("SELECT * FROM t_platos WHERE PL_id = %s", (PL_id,))
    plato = cur.fetchone()
    # Obtener categorías para el select
    cur.execute("SELECT CA_id, CA_nombre FROM t_categorias ORDER BY CA_nombre ASC")
    categorias = cur.fetchall()
    cur.close()

    return render_template("platos/edit.html", plato=plato, categorias=categorias)

# -------------------------
# ACTUALIZAR PLATO
# -------------------------
@platos_bp.route("/actualizar/<int:PL_id>", methods=["POST"])
def actualizar(PL_id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    nombre = request.form.get("PL_nombre")
    descripcion = request.form.get("PL_descripcion")
    precio = request.form.get("PL_precio")
    categoria = request.form.get("CA_id")
    estado = request.form.get("PL_estado")
    imagen = request.files.get("PL_img")

    cur = current_app.mysql.connection.cursor(DictCursor)

    if imagen and imagen.filename != "":
        now = datetime.now().strftime("%Y%m%d%H%M%S")
        nuevo_nombre = f"{now}_{secure_filename(imagen.filename)}"
        upload_folder = os.path.join(current_app.root_path, "static", "uploads")
        imagen.save(os.path.join(upload_folder, nuevo_nombre))

        cur.execute("""
            UPDATE t_platos 
            SET PL_nombre=%s, PL_descripcion=%s, PL_precio=%s, CA_id=%s, PL_estado=%s, PL_imagen=%s
            WHERE PL_id=%s
        """, (nombre, descripcion, precio, categoria, estado, nuevo_nombre, PL_id))
    else:
        cur.execute("""
            UPDATE t_platos 
            SET PL_nombre=%s, PL_descripcion=%s, PL_precio=%s, CA_id=%s, PL_estado=%s
            WHERE PL_id=%s
        """, (nombre, descripcion, precio, categoria, estado, PL_id))

    current_app.mysql.connection.commit()
    cur.close()
    flash("Plato actualizado correctamente", "success")
    return redirect(url_for("platos.listado_platos"))

# -------------------------
# ELIMINAR PLATO (ELIMINADO LÓGICO)
# -------------------------
@platos_bp.route("/eliminar/<int:PL_id>", methods=["POST", "GET"])
def eliminar(PL_id):
    if "U_id" not in session:
        return redirect(url_for("login.index"))

    try:
        cur = current_app.mysql.connection.cursor()
        # Eliminado lógico
        cur.execute("UPDATE t_platos SET PL_eliminado = TRUE WHERE PL_id = %s", [PL_id])
        current_app.mysql.connection.commit()
        cur.close()

        flash("✅ Plato eliminado correctamente (registro conservado).", "success")

    except Exception as e:
        current_app.mysql.connection.rollback()
        flash(f"❌ Error al eliminar el plato: {e}", "danger")

    return redirect(url_for("platos.listado_platos"))
