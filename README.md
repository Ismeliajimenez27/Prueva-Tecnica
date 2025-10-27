## Manual de instalacion

### Prerequisitos

- **Docker** ≥ 24.x  
- **Docker Compose** ≥ 2.x  

### Ejecuta la aplicacion

```sh
docker compose down -v
docker compose up -d --build
```

Esto creara la base de datos y el api. Se puede encontrar una documentacion para probar el API en el endpoint: 

http://localhost:8080/docs


## Parte 1. Consultas

La consulta busca analizar la eficiencia de cada ejecutivo combinando los datos de visitas, ventas y montos facturados.

Se optó por usar CTEs (Common Table Expressions) para organizar mejor la lógica y agregar los datos antes de unir las tablas, evitando duplicaciones por clientes con múltiples visitas y ventas.

Este enfoque permite calcular fácilmente indicadores clave como total de ventas, total de visitas, ticket promedio y tasa de conversión, de forma precisa y legible.

## Parte 3. KPI

Para los KPI se opto por usar una consulta parametrica en oracle que puede ser reutilizada en cualquier momento para extraer los resultados de la productividad de los empleados. Se realizo una demostracion de su uso en una aplicacion en el endpoint `/productividad` del api.

## Parte 4. API

La API se desarrolló con FastAPI, un framework moderno, rápido y liviano, ideal para exponer los datos del CRM a otros sistemas.

Se usa el conector python-oracledb en modo thin, que no requiere instalación del cliente Oracle, haciendo la aplicación más portable.

La API permite consultar clientes, ejecutivos, visitas, ventas y KPIs a través de endpoints simples y bien estructurados.
