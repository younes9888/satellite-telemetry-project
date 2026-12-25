# Satellite Telemetry Data Engineering Pipeline

**End-to-end cloud data engineering project built with Python, AWS S3, Snowflake, dbt and GitHub Actions.**

This project simulates a satellite telemetry data platform, covering the complete data engineering lifecycle: synthetic data generation, automated cloud ingestion, incremental data processing, historical tracking, dimensional modeling, data quality validation and CI/CD deployment.

## Architecture

The project follows a **Medallion Architecture**, transforming raw satellite telemetry data into analytics-ready datasets.

```mermaid
flowchart TD
    A["Python Data Generator"] --> B["AWS S3<br/>Landing Zone"]
    B --> C["Snowpipe<br/>Automated Ingestion"]
    C --> D["Snowflake RAW<br/>Raw Telemetry Data"]
    D --> E["dbt BRONZE<br/>Standardization"]
    E --> F["dbt SILVER<br/>Cleaning & Data Quality"]
    F --> G["dbt GOLD<br/>Dimensional Modeling"]
    G --> H["Analytics & Reporting"]

    style A fill:#3776AB,color:#fff
    style B fill:#FF9900,color:#fff
    style C fill:#29B5E8,color:#fff
    style D fill:#29B5E8,color:#fff
    style E fill:#CD7F32,color:#fff
    style F fill:#A0A0A0,color:#fff
    style G fill:#D4AF37,color:#000
    style H fill:#2E8B57,color:#fff
```

### Data Processing Layers

| Layer | Description |
|---|---|
| **RAW** | Stores the original telemetry records ingested from AWS S3. |
| **BRONZE** | Standardizes column names, data types and raw status values. |
| **SILVER** | Cleans and deduplicates telemetry records, applies business rules and validates measurements. |
| **GOLD** | Provides dimensional models and analytics-ready fact and dimension tables. |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Synthetic satellite telemetry data generation |
| AWS S3 | Cloud storage and landing zone for CSV files |
| Snowflake | Cloud data warehouse |
| Snowpipe | Automated ingestion from AWS S3 |
| Snowflake Streams | Change Data Capture (CDC) |
| Snowflake Tasks | Automated processing of captured changes |
| dbt Core | SQL-based data transformation and modeling |
| SQL | Data transformations and quality validation |
| Jinja | Reusable dbt macros and dynamic SQL |
| Git / GitHub | Version control and collaboration |
| GitHub Actions | Continuous Integration and Continuous Deployment |

## Key Features

### Data Generation and Ingestion

- Synthetic satellite telemetry data generation using Python.
- Initial and incremental CSV file generation.
- AWS S3 landing zone for incoming telemetry files.
- Automated file ingestion into Snowflake using Snowpipe.

### Data Transformation

- Medallion architecture: Bronze, Silver and Gold.
- SQL-based transformations using dbt.
- Incremental models using the MERGE strategy.
- Deduplication and telemetry data standardization.
- Data quality checks and validation rules.
- Reusable Jinja macros.

### Change Data Capture and Historical Tracking

- Snowflake Streams to capture changes in source data.
- Snowflake Tasks to automate CDC processing.
- dbt snapshots to track historical changes using SCD Type 2.

### Data Modeling and Analytics

- Dimensional modeling with fact and dimension tables.
- Separation of transformation logic into reusable dbt models.
- Analytics-ready datasets for reporting and downstream consumption.

### Testing and Documentation

- Python unit tests using pytest.
- dbt schema and data tests.
- Custom data quality tests.
- Source freshness monitoring.
- dbt documentation and model lineage.

## Gold Data Models

The Gold layer contains the following analytical models:

| Model | Description |
|---|---|
| `DIM_SATELLITE` | Satellite dimension containing satellite attributes. |
| `DIM_DATE` | Date dimension supporting time-based analysis. |
| `FCT_SATELLITE_TELEMETRY` | Telemetry fact table containing satellite measurements and dimension references. |

## CI/CD Pipeline

The project uses **GitHub Actions** to automate code validation and dbt deployments to Snowflake.

```mermaid
flowchart TD
    A["Developer pushes code to GitHub"] --> B["Validate"]
    B --> C["Deploy to DEV"]
    C --> D{"Manual PROD Approval"}
    D -->|Approved| E["Deploy to PROD"]
    D -->|Rejected| F["Production deployment cancelled"]

    style B fill:#3776AB,color:#fff
    style C fill:#29B5E8,color:#fff
    style D fill:#FF9900,color:#fff
    style E fill:#2E8B57,color:#fff
    style F fill:#A0A0A0,color:#fff
```

### Pipeline Stages

1. **Validate**
   - Install Python and dbt dependencies.
   - Compile and parse the dbt project.
   - Run Python unit tests.
   - Validate the project configuration.

2. **Deploy to DEV**
   - Automatically execute `dbt build --target dev`.
   - Build and test dbt models in isolated development schemas.

3. **Deploy to PROD**
   - Requires manual approval through a protected GitHub Environment.
   - Verify the Snowflake PROD connection.
   - Execute `dbt build --target prod`.
   - Deploy models and run tests in production schemas.

### Environment Separation

| Environment | Snowflake Schemas | Deployment |
|---|---|---|
| DEV | `DEV_01_BRONZE`, `DEV_02_SILVER`, `DEV_03_GOLD` | Automatic after validation |
| PROD | `01_BRONZE`, `02_SILVER`, `03_GOLD` | Manual approval required |

Separate Snowflake roles are used for development and production deployments to enforce access control.

GitHub Secrets and Environment Secrets are used to securely manage Snowflake credentials.

## Repository Structure

```text
satellite-telemetry-project/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── data-generator.py
├── requirements.txt
├── tests/
│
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
│
├── quarantine/
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.13
- A Snowflake account
- An AWS account with an S3 bucket
- Git

### Local Setup

**1. Clone the repository**

```bash
git clone https://github.com/younes9888/satellite-telemetry-project.git
cd satellite-telemetry-project
```

**2. Create and activate a virtual environment**

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**3. Install Python dependencies**

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**4. Install dbt**

```bash
pip install "dbt==2.0.20"
```

**5. Configure credentials**

Configure your AWS credentials and Snowflake connection locally.

Create your dbt profile at:

```text
~/.dbt/profiles.yml
```

Use environment variables for sensitive credentials. Never hardcode passwords or commit credentials to GitHub.

**6. Install dbt packages**

```powershell
cd satellite_telemetry_dbt
dbt deps
```

**7. Validate the dbt connection**

```powershell
dbt debug --target dev
```

**8. Run dbt models and tests**

```powershell
dbt build --target dev
```

**9. Run Python unit tests**

From the repository root:

```powershell
python -m pytest tests/ -v
```

For additional configuration details, see [`satellite_telemetry_dbt/README.md`](satellite_telemetry_dbt/README.md).

## Security

- Never commit credentials, passwords, private keys or local environment files.
- Use environment variables and GitHub Secrets to manage sensitive information.
- Use separate Snowflake roles for DEV and PROD.
- Protect production deployments with manual approval.
- All telemetry data generated by this project is synthetic and does not represent real satellite operational data.

## Author

**Younes Ziat**

Data Engineering | Python | SQL | dbt | Snowflake | AWS

Ottawa, Ontario, Canada

[GitHub](https://github.com/younes9888)
