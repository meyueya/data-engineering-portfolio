-- Keep one row per order. The dbt relationship test reports missing customers.
select
  order_id,
  customer_id,
  order_date,
  amount,
  status
from {{ ref('stg_orders') }}
