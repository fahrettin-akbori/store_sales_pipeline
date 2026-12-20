-- Creates the L1 hashed table (empty). pipelines/load_l1_hashed.py fills it from SALES_RAW.SALES_BY_REGION.
-- WARNING: DROP TABLE deletes the existing SALES_BY_REGION_HASHED table and all its data.
-- Run after CREATE_DATABASE.sql and before pipelines/load_l1_hashed.py.

USE WAREHOUSE COMPUTE_WH;
USE SCHEMA STORES_DW.SALES_L1;


-- Drop table if exists
DROP TABLE IF EXISTS SALES_BY_REGION_HASHED ;

-- Same column order as L0_SALES_BY_REGION.sql, plus the two key columns that
-- add_keys() in common/hashing.py appends at the end
CREATE TABLE IF NOT EXISTS SALES_BY_REGION_HASHED (
    REGION_ID      VARCHAR(50)    NOT NULL,
    STORE_ID       VARCHAR(50)    NOT NULL,
    BUSINESS_DATE  DATE           NOT NULL,
    AMOUNT         NUMBER(12, 2),
    CREATED_AT     TIMESTAMP_NTZ,
    UPDATED_AT     TIMESTAMP_NTZ,
    SURROGATE_KEY  VARCHAR(102)   NOT NULL,  -- REGION_ID && STORE_ID (50 + 2 + 50)
    HASH_KEY       VARCHAR(64)    NOT NULL   -- SHA-256 as hex
);

-- Check the result
DESCRIBE TABLE SALES_BY_REGION_HASHED;
