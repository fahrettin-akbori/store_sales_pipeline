-- Creates the L0 (raw) source table, empty: one row per store per business date.
-- WARNING: DROP TABLE deletes the existing SALES_BY_REGION table and all its data.
-- Run after CREATE_DATABASE.sql.

USE WAREHOUSE COMPUTE_WH;
USE SCHEMA STORES_DW.SALES_RAW;

-- 1. Drop the old table, if there is one
DROP TABLE IF EXISTS SALES_BY_REGION;

-- 2. Create the table
CREATE TABLE SALES_BY_REGION (
    REGION_ID      VARCHAR(50)    NOT NULL,  -- Region, e.g. MARMARA
    STORE_ID       VARCHAR(50)    NOT NULL,  -- Store, e.g. BURSA
    BUSINESS_DATE  DATE           NOT NULL,  -- Processing day: the pipeline runs that morning
    AMOUNT         NUMBER(12, 2),            -- Total sales, generated the evening before; can be NULL
    CREATED_AT     TIMESTAMP_NTZ,            -- When the row was first created
    UPDATED_AT     TIMESTAMP_NTZ             -- When the row was last updated
);

-- 3. Check the result
DESCRIBE TABLE SALES_BY_REGION;
