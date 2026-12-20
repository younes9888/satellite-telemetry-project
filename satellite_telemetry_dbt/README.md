# Satellite Telemetry Data Engineering Pipeline

An end-to-end data engineering project demonstrating automated satellite telemetry ingestion, cloud data warehousing, incremental processing, CDC, and analytics engineering.

## Architecture

```text
Python Data Generator
        |
        v
      AWS S3
  (Initial / Incremental CSV)
        |
        v
     Snowpipe
  (Auto-ingestion)
        |
        v
 Snowflake RAW Layer
        |
        v
   dbt Bronze Layer
        |
        v
   dbt Silver Layer
 (Cleaning / Transformation)
        |
        v
    dbt Gold Layer
 (Dimensions / Fact Table)
        |
        v
 Analytics & Reporting
```

## Technology Stack

- **Python:** Synthetic satellite telemetry data generation.
- **AWS S3:** Cloud object storage.
- **Snowflake:** Cloud data warehouse, Snowpipe, Streams and Tasks.
- **dbt Core:** Data transformation, testing, snapshots and documentation.
- **SQL:** Data modeling and transformation.
- **Git / GitHub:** Version control and project collaboration.

## Data Pipeline

### 1. Data Generation
A Python script generates synthetic satellite telemetry records, including satellite identifiers, timestamps, operational status, battery levels, temperature and other telemetry measurements.

### 2. Cloud Ingestion
CSV files are uploaded to AWS S3. Snowpipe automatically ingests new files into the Snowflake RAW layer.

### 3. Medallion Architecture

- **Bronze:** Raw telemetry data preparation.
- **Silver:** Data cleaning, standardization and incremental processing.
- **Gold:** Analytical dimensions and fact table.

### 4. Change Data Capture (CDC)
Snowflake Streams and Tasks are used to capture and process data changes.

### 5. Analytics Modeling
The Gold layer contains:
- `DIM_SATELLITE`
- `DIM_DATE`
- `FCT_SATELLITE_TELEMETRY`

### 6. Data Quality and Documentation
The project includes dbt data tests, snapshots for historical tracking (SCD Type 2), source freshness monitoring, exposures and generated dbt documentation.

## Project Structure

```text
satellite-telemetry-project/
├── data-generator.py
├── satellite_telemetry_dbt/
│   ├── models/
│   │   ├── 01_bronze/
│   │   ├── 02_silver/
│   │   └── 03_gold/
│   ├── macros/
│   ├── snapshots/
│   ├── tests/
│   ├── analyses/
│   ├── dbt_project.yml
│   └── packages.yml
├── quarantine/
└── .gitignore
```

## Getting Started

### Prerequisites

- Python
- dbt Core with the Snowflake adapter
- Snowflake account
- AWS account and S3 bucket

### Install dependencies

```bash
pip install dbt-core dbt-snowflake
```

Install dbt packages:

```bash
cd satellite_telemetry_dbt
dbt deps
```

Configure your Snowflake connection in your local dbt profile (`~/.dbt/profiles.yml`).

### Run the pipeline

```bash
dbt debug
dbt parse
dbt run
dbt test
dbt snapshot
dbt docs generate
```

## Security

Credentials and sensitive configuration files are excluded from version control. Never commit AWS access keys, Snowflake passwords, private keys or local environment files.

## Project Goals

This project demonstrates practical skills in:

- Cloud-based data ingestion
- AWS and Snowflake integration
- Incremental ETL/ELT pipelines
- Change Data Capture
- Medallion architecture
- Dimensional data modeling
- Data quality and historical tracking
- Analytics engineering with dbt

---

**Author:** Younes Ziat
**Project:** Satellite Telemetry Data Engineering Pipeline
