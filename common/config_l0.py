"""L0 settings: source system -> raw table."""

SOURCE_TABLE = "STORES_SOURCE.PUBLIC.SALES"  # filled by store_sales_generator
TARGET_TABLE = "STORES_DW.SALES_RAW.SALES_BY_REGION"

COLUMNS = ["REGION_ID", "STORE_ID", "BUSINESS_DATE", "AMOUNT", "CREATED_AT", "UPDATED_AT"]
