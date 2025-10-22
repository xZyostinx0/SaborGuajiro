from flask import Flask
from flask_mysqldb import MySQL
from flask_session import Session
from config import Config
from routes import cargar_rutas

app = Flask(__name__)

# Configuración base
app.config.from_object(Config)

# Clave secreta (para seguridad de sesión y cookies)
app.secret_key = "768767ghjnvgdfañlklkñkpoi"

# --------------------------
# 🔹 CONFIGURACIÓN DE SESIONES
# --------------------------
# Usar almacenamiento de sesiones en el servidor (no en la cookie del cliente)
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_FILE_DIR"] = "./flask_session_data"  # Carpeta donde se guardan las sesiones
app.config["SESSION_USE_SIGNER"] = True  # Firma las cookies de sesión

# Inicializar Flask-Session
Session(app)

# --------------------------
# 🔹 CONEXIÓN MYSQL
# --------------------------
mysql = MySQL(app)
app.mysql = mysql

# --------------------------
# 🔹 CARGAR RUTAS
# --------------------------
cargar_rutas(app)

# --------------------------
# 🔹 EJECUCIÓN
# --------------------------
if __name__ == "__main__":
    app.run(debug=True)
