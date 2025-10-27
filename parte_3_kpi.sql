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