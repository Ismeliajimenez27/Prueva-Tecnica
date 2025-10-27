import os
import oracledb
from fastapi import FastAPI, Query
from datetime import date
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="CRM API", version="1.0")

def get_conn():
    host = os.getenv("ORACLE_HOST", "oracle-xe")  # nombre del contenedor Oracle
    port = int(os.getenv("ORACLE_PORT", "1521"))
    service = os.getenv("ORACLE_SERVICE", "XEPDB1")
    user = os.getenv("ORACLE_USER", "CRM")
    password = os.getenv("ORACLE_PASSWORD", "crm123")

    # Conexión THIN (sin Instant Client)
    return oracledb.connect(
        user=user,
        password=password,
        host=host,
        port=port,
        service_name=service
    )

# Utility: run a SQL and return list of dicts
def run_query(sql: str, params: Optional[dict] = None):
    with get_conn() as con:
        cur = con.cursor()
        cur.execute(sql, params or {})
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]

@app.get("/clientes")
def get_clientes():
    sql = """
        SELECT IdCliente, Nombre, Apellido, Direccion, Telefono
        FROM Clientes
        ORDER BY IdCliente
    """
    return run_query(sql)

@app.get("/ejecutivos")
def get_ejecutivos():
    sql = """
        SELECT IdEjecutivo, Nombre, Apellido
        FROM Ejecutivos
        ORDER BY IdEjecutivo
    """
    return run_query(sql)

@app.get("/visitas")
def get_visitas(limit: int = Query(50)):
    sql = f"""
        SELECT v.IdVisita, v.FechaVisita, v.Resultado,
               c.Nombre || ' ' || c.Apellido AS Cliente,
               e.Nombre || ' ' || e.Apellido AS Ejecutivo
        FROM Visitas v
        JOIN Clientes c ON c.IdCliente = v.IdCliente
        JOIN Ejecutivos e ON e.IdEjecutivo = v.IdEjecutivo
        ORDER BY v.FechaVisita DESC
        FETCH FIRST {limit} ROWS ONLY
    """
    return run_query(sql)

@app.get("/ventas")
def get_ventas(limit: int = Query(50)):
    sql = f"""
        SELECT s.IdVenta, s.FechaVenta, s.Monto, s.Producto,
               c.Nombre || ' ' || c.Apellido AS Cliente
        FROM Ventas s
        JOIN Clientes c ON c.IdCliente = s.IdCliente
        ORDER BY s.FechaVenta DESC
        FETCH FIRST {limit} ROWS ONLY
    """
    return run_query(sql)

@app.get("/productividad")
def productividad(
    desde: Optional[date] = Query(None),
    hasta: Optional[date] = Query(None),
    id_ejecutivo: Optional[int] = Query(None)
):
    import datetime as dt
    today = dt.date.today()
    if desde is None:
        desde = today.replace(day=1)
    if hasta is None:
        next_month = (desde.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
        hasta = next_month - dt.timedelta(days=1)

    sql = """
    WITH
    VisitasFiltradas AS (
      SELECT v.IdEjecutivo, v.IdCliente, v.FechaVisita
      FROM Visitas v
      WHERE v.FechaVisita >= :desde AND v.FechaVisita < :hasta + 1
        AND (:id_ej IS NULL OR v.IdEjecutivo = :id_ej)
    ),
    VentasFiltradas AS (
      SELECT s.IdCliente, s.FechaVenta, s.Monto
      FROM Ventas s
      WHERE s.FechaVenta >= :desde AND s.FechaVenta < :hasta + 1
    ),
    Base AS (
      SELECT e.IdEjecutivo,
             e.Nombre || ' ' || e.Apellido AS Ejecutivo,
             COUNT(DISTINCT v.FechaVisita) AS TotalVisitas,
             COUNT(s.FechaVenta) AS TotalVentas,
             SUM(s.Monto) AS MontoTotal
      FROM Ejecutivos e
      LEFT JOIN VisitasFiltradas v ON v.IdEjecutivo = e.IdEjecutivo
      LEFT JOIN VentasFiltradas s ON s.IdCliente = v.IdCliente
      WHERE (:id_ej IS NULL OR e.IdEjecutivo = :id_ej)
      GROUP BY e.IdEjecutivo, e.Nombre, e.Apellido
    )
    SELECT IdEjecutivo, Ejecutivo, TotalVisitas, TotalVentas,
           NVL(MontoTotal, 0) AS MontoTotal,
           CASE WHEN TotalVentas > 0 THEN MontoTotal/TotalVentas END AS PromedioPorVenta,
           CASE WHEN TotalVisitas > 0 THEN TotalVentas/TotalVisitas END AS TasaConversion
    FROM Base
    ORDER BY MontoTotal DESC NULLS LAST, TotalVentas DESC
    """
    with get_conn() as con:
        cur = con.cursor()
        cur.execute(sql, dict(desde=desde, hasta=hasta, id_ej=id_ejecutivo))
        cols = [d[0] for d in cur.description]
        data = [dict(zip(cols, row)) for row in cur.fetchall()]
    return {"params": {"desde": str(desde), "hasta": str(hasta), "id_ejecutivo": id_ejecutivo}, "data": data}

@app.get("/")
def root():
    return {
        "message": "CRM Oracle API is running 🚀",
        "endpoints": [
            "/clientes",
            "/ejecutivos",
            "/visitas",
            "/ventas",
            "/kpis",
            "/productividad"
        ]
    }