from flask import Blueprint, jsonify, request, current_app
from MySQLdb.cursors import DictCursor
import calendar

GE_bp = Blueprint("GE", __name__)

@GE_bp.route("/api/ventas")
def api_ventas():
    periodo = request.args.get("periodo", "semanal")
    cur = current_app.mysql.connection.cursor(DictCursor)

    # ==============================
    # 📊 CONSULTAS SEGÚN PERÍODO
    # ==============================
    if periodo == "semanal":
        query = """
            SELECT WEEK(I_fecha) AS semana, SUM(I_monto) AS total
            FROM t_ingresos
            GROUP BY WEEK(I_fecha)
            ORDER BY WEEK(I_fecha) DESC
            LIMIT 4
        """
        cur.execute(query)
        resultados = cur.fetchall()

        # Ej: Semana 41, Semana 42...
        labels = [f"Semana {r['semana']}" for r in resultados]
        data = [float(r["total"]) for r in resultados]

    else:  # 🗓️ Mensual
        query = """
            SELECT MONTH(I_fecha) AS mes, SUM(I_monto) AS total
            FROM t_ingresos
            GROUP BY MONTH(I_fecha)
            ORDER BY MONTH(I_fecha) DESC
            LIMIT 6
        """
        cur.execute(query)
        resultados = cur.fetchall()

        # Ej: Enero, Febrero, Marzo...
        labels = [calendar.month_name[int(r["mes"])][:3] for r in resultados]  # Abreviado
        data = [float(r["total"]) for r in resultados]

    # ==============================
    # 🧾 ÚLTIMAS VENTAS (para la lista lateral)
    # ==============================
    cur.execute("SELECT I_fecha, I_monto FROM t_ingresos ORDER BY I_fecha DESC LIMIT 5")
    ventas_recientes = cur.fetchall()

    cur.close()

    return jsonify({
        "labels": labels[::-1],  # invertimos para mostrar de antiguo → reciente
        "data": data[::-1],
        "ventasRecientes": [
            {"fecha": v["I_fecha"].strftime("%Y-%m-%d"), "monto": float(v["I_monto"])}
            for v in ventas_recientes
        ]
    })
