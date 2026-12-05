import pandas as pd
from sqlalchemy import create_engine, text
import os
import logging
from dotenv import load_dotenv

load_dotenv()

# ---- setup logging ----
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("pipeline.log"),
        logging.StreamHandler()  # tetep tampil di terminal juga
    ]
)
logger = logging.getLogger(__name__)

engine = create_engine(
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

def transform_table(table_name, timestamp_cols=None, required_cols=None, dedup_subset=None):
    timestamp_cols = timestamp_cols or []
    required_cols = required_cols or []

    logger.info(f"Starting transform: raw.{table_name} -> staging.{table_name}")
    df = pd.read_sql(f"SELECT * FROM raw.{table_name}", engine)
    initial_count = len(df)

    for col in timestamp_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    if dedup_subset:
        before = len(df)
        df = df.drop_duplicates(subset=dedup_subset)
        if len(df) < before:
            logger.warning(f"Dropped {before - len(df)} duplicate rows in {table_name} (subset={dedup_subset})")

    if required_cols:
        valid_mask = df[required_cols].notna().all(axis=1)
    else:
        valid_mask = pd.Series(True, index=df.index)

    invalid_rows = df[~valid_mask]
    valid_rows = df[valid_mask]

    if len(invalid_rows) > 0:
        logger.warning(f"Rejected {len(invalid_rows)} invalid rows in {table_name}")
        invalid_rows.to_csv(f"rejected_{table_name}.csv", index=False)

    try:
        with engine.begin() as conn:
            conn.execute(text(f"TRUNCATE TABLE staging.{table_name}"))
        valid_rows.to_sql(table_name, engine, schema="staging", if_exists="append", index=False)
        logger.info(f"Loaded {len(valid_rows)} valid rows into staging.{table_name} (from {initial_count} raw rows)")
    except Exception as e:
        logger.error(f"Failed to load staging.{table_name}: {e}")
        raise

if __name__ == "__main__":
    transform_table("customers", required_cols=["customer_id", "customer_unique_id"])
    transform_table("products", required_cols=["product_id"])
    transform_table("sellers", required_cols=["seller_id"])
    transform_table("order_items",
        timestamp_cols=["shipping_limit_date"],
        required_cols=["order_id", "order_item_id", "product_id", "seller_id", "price"])
    transform_table("order_payments",
        required_cols=["order_id", "payment_sequential", "payment_type", "payment_value"])
    transform_table("order_reviews",
    timestamp_cols=["review_creation_date", "review_answer_timestamp"],
    required_cols=["review_id", "order_id", "review_score"],
    dedup_subset=["review_id", "order_id"])
    transform_table("product_category_name_translation",
        required_cols=["product_category_name", "product_category_name_english"])
    transform_table("geolocation")
    transform_table("orders",
        timestamp_cols=["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"],
        required_cols=["customer_id", "order_status", "order_purchase_timestamp"])