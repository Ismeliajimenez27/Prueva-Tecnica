WITH
agg_ejecutivo AS (
    SELECT e.IdEjecutivo,
            e.Nombre || ' ' || e.Apellido AS Ejecutivo,
            COUNT(DISTINCT v.FechaVisita) AS TotalVisitas,
            COUNT(s.FechaVenta) AS TotalVentas,
            SUM(s.Monto) AS MontoTotal
    FROM Ejecutivos e
    LEFT JOIN Visitas v ON v.IdEjecutivo = e.IdEjecutivo
    LEFT JOIN Ventas s ON s.IdCliente = v.IdCliente
    GROUP BY e.IdEjecutivo, e.Nombre, e.Apellido
)
SELECT IdEjecutivo, Ejecutivo, TotalVisitas, TotalVentas,
        NVL(MontoTotal, 0) AS MontoTotal,
        CASE WHEN TotalVentas > 0 THEN ROUND(MontoTotal/TotalVentas, 2) END AS PromedioPorVenta,
        CASE WHEN TotalVisitas > 0 THEN ROUND(TotalVentas/TotalVisitas, 2) END AS TasaConversion
FROM agg_ejecutivo
ORDER BY MontoTotal DESC NULLS LAST, TotalVentas DESC