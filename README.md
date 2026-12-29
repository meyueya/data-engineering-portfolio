# Portafolio de ingeniería de datos

Ejemplo local con datos ficticios. A partir de tres CSV (clientes, pedidos y
vacantes), construye modelos consultables en SQLite y comprueba su calidad.

**Qué hace cada herramienta:** SQLite guarda los datos. dbt ejecuta las
transformaciones SQL y los controles. Airflow puede programar el flujo; no
hace falta para probar los modelos localmente.

## Demo local

Con Python 3.11 o 3.12 y desde la raíz del repositorio:

```bash
bash scripts/setup_env.sh
bash scripts/run_dbt.sh
.venv/bin/python -m unittest discover -s tests -v
```

El primer comando prepara el entorno de dbt y carga las vacantes de ejemplo.
El segundo carga los CSV, ejecuta los modelos y sus controles, y genera el
catálogo de dbt. La base queda en `data/db.sqlite`. Por ejemplo, para consultar
los cuatro pedidos de muestra:

```bash
python3 - <<'PY'
import sqlite3

with sqlite3.connect("file:data/db.sqlite?mode=ro", uri=True) as db:
    for row in db.execute(
        "SELECT order_id, customer_id, amount, status FROM fct_orders ORDER BY order_id"
    ):
        print(row)
PY
```

## De CSV a modelos

| Etapa | Ejemplo |
| --- | --- |
| Carga | `customers.csv`, `orders.csv` y `jobs.csv` se cargan como tablas de partida. |
| Limpieza | Los modelos `stg_*` ajustan tipos, fechas y textos. Por ejemplo, `COMPLETED` se convierte en `completed`. |
| Salida | `dim_customers` describe a los clientes, `fct_orders` conserva una fila por pedido y `jobs_summary` agrupa vacantes y salarios de muestra por empresa. |
| Calidad | dbt comprueba identificadores únicos, valores obligatorios y que el cliente de cada pedido exista. |

### Qué pasa cuando un pedido viene mal

Si un CSV incluye un pedido para el cliente 999 y ese cliente no existe,
el pedido sigue visible para poder investigarlo, pero dbt falla con el
control de relación pedido-cliente. Antes, una unión interna descartaba ese
pedido y el control no llegaba a verlo. Las pruebas reproducen ambos casos
(datos válidos y cliente inexistente) en bases temporales, sin cambiar los CSV
del repositorio.

[Configuración de Airflow](airflow/README.md) · [Proyecto dbt](dbt_project/README.md) ·
[Ejemplos SQL](sql_optimization/README.md)
