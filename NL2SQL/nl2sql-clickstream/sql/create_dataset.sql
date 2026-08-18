-- Run via: bq query --use_legacy_sql=false < sql/create_dataset.sql
-- (dataset creation itself is done in setup/02_create_resources.sh via `bq mk`)

CREATE TABLE IF NOT EXISTS `clickstream_analytics.events`
(
  event_id        STRING      NOT NULL,
  event_time      TIMESTAMP   NOT NULL,
  user_id         STRING,
  session_id      STRING,
  event_type      STRING,      -- page_view, click, add_to_cart, purchase, search
  page_url        STRING,
  product_id      STRING,
  product_category STRING,
  price           FLOAT64,
  quantity        INT64,
  device_type     STRING,      -- mobile, desktop, tablet
  country         STRING,
  referrer        STRING
)
PARTITION BY DATE(event_time)
CLUSTER BY event_type, country;
