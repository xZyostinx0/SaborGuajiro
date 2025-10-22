from .login import login_bp
from .admin import admin_bp
from .index import index_bp
from .ingresos import ingresos_bp
from .egresos import egresos_bp
from .GE import GE_bp
from .menu import menu_bp
from .pedidos import pedidos_bp
from .registrar import registrar_bp
from .platos import platos_bp

def cargar_rutas(app):
    app.register_blueprint(login_bp, url_prefix= "/login")
    app.register_blueprint(admin_bp, url_prefix= "/admin")
    app.register_blueprint(index_bp, url_prefix= "/index")
    app.register_blueprint(menu_bp, url_prefix = "/menu")
    app.register_blueprint(pedidos_bp, url_prefix="/pedidos")
    app.register_blueprint(platos_bp, url_prefix = "/platos")
    app.register_blueprint(registrar_bp, url_prefix = "/usuarios")
    app.register_blueprint(ingresos_bp, url_prefix= "/ingresos")
    app.register_blueprint(egresos_bp, url_prefix= "/egresos")
    app.register_blueprint(GE_bp, url_prefix ="/admin")