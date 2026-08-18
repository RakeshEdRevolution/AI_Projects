import os

PROJECT_ID = os.environ["PROJECT_ID"]
REGION = os.environ.get("REGION", "us-central1")
DATASET = os.environ.get("BQ_DATASET", "clickstream_analytics")
TABLE = os.environ.get("BQ_TABLE", "events")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash-001")

FULL_TABLE_ID = f"{PROJECT_ID}.{DATASET}.{TABLE}"

TABLE_SCHEMA_DESCRIPTION = f"""
Table: `{FULL_TABLE_ID}`
Columns:
  event_id          STRING    unique id for the event
  event_time        TIMESTAMP when the event occurred (UTC)
  user_id           STRING
  session_id        STRING
  event_type        STRING    one of: page_view, click, add_to_cart, purchase, search
  page_url          STRING    e.g. /home, /product, /cart, /checkout
  product_id        STRING    populated only for add_to_cart / purchase events
  product_category  STRING    e.g. electronics, apparel, home, beauty, sports, books
  price             FLOAT64   unit price, populated only for add_to_cart / purchase
  quantity          INT64     populated only for add_to_cart / purchase
  device_type       STRING    mobile, desktop, tablet
  country           STRING    ISO-ish country code, e.g. US, IN, GB
  referrer          STRING    google, direct, instagram, email, facebook, bing

Table is partitioned by DATE(event_time) and clustered by (event_type, country).
"""
