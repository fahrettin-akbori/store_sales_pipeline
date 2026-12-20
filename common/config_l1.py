"""L1 settings: raw table -> table with surrogate and hash keys."""
from common import config_l0

SOURCE_TABLE = config_l0.TARGET_TABLE
TARGET_TABLE = "STORES_DW.SALES_L1.SALES_BY_REGION_HASHED"

HASH_SEPARATOR = "&#"
SURROGATE_KEY_SEPARATOR = "&&"
SURROGATE_KEY_COLUMNS = ["REGION_ID", "STORE_ID"]
HASH_COLUMNS = ["REGION_ID", "STORE_ID", "BUSINESS_DATE", "AMOUNT"]
