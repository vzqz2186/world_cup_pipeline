# FIFA World Cup Data Engineering Pipeline

**Author:** Daniel Vazquez\
**Status:** Active Cloud Migration\
**Language:** Python, HCL (Terraform)\
**Libraries:** Pandas, BeautifulSoup, Requests, Boto3, SQLAlchemy, Unidecode, Terraform\
**Database:** Microsoft SQL Server

Hosted here is a modular, hybrid local/cloud data pipeline designed to extract historical FIFA World Cup data (1930–2026) from the web, structure and normalize the data into pandas DataFrames, stage clean datasets either locally or directly in an **AWS S3** data lake (`s3://fifa-wc-etl-datalake/processed/`), and ingest them into a relational SQL Server database.

## Pipeline Architecture

The pipeline is decoupled into two distinct stages to support both local execution and serverless cloud deployment:

1. **Extraction & Transformation (`fifa_wc_scraper.py`):** Scrapes historical tournament, team, player roster, and match data (1930–2026), including multi-page group stages (1998–2026) and the expanded 48-team format—normalizes schemas, and outputs clean CSV datasets.
2. **Database Ingestion (`fifa_wc_db_loader.py`):** Reads the staged CSV exports, provisions missing relational tables via SQLAlchemy, and bulk-loads the data into Microsoft SQL Server in strict foreign-key dependency order.

1. **Extraction, Transformation & Staging (`scraper.py`):** Scrapes historical tournament, team, player roster, and match data (1930–2026), including multi-page group stages (1998–2026) and the expanded 48-team format, and normalizes schemas. Depending on the configured `RUN_MODE`:
   - **`local` (Default):** Exports the 6 cleaned CSV datasets to local disk.
   - **`cloud`:** Streams the DataFrames directly from memory via `io.StringIO()` into AWS S3 (`s3://fifa-wc-etl-datalake/processed/`) using `boto3`, writing a 0-byte `_SUCCESS` trigger marker upon completion.
2. **Infrastructure as Code (`terraform/`):** Provisions the versioned AWS S3 data lake (with public access blocked and a 3-version lifecycle retention rule) alongside least-privilege IAM roles.
3. **Database Ingestion (`db_loader.py`):** Reads the staged CSV exports, provisions missing relational tables via SQLAlchemy, and bulk-loads the data into Microsoft SQL Server in strict foreign-key dependency order.

## Execution Proof
Running the scraper with `RUN_MODE=cloud` streams all six normalized datasets alongside the `_SUCCESS` trigger object directly to S3:

![AWS S3 Processed Bucket Staging](images/S3_processed_bucket.png)

## Database Schema Architecture

The target database **(FIFAWCDB)** enforces strict relational integrity across core tables, utilizing composite keys to handle tournament-specific entities:

- **Tournaments_Master**: Historical tournament metadata.
- **Teams_Master**: Unified catalog of competing nations (including a generated relational anchor for Draw matches).
- **Players_Master**: Master registry tracking players uniquely by an engineered natural hash key combining Country, Name, and Date of Birth to prevent identity collisions.
- **Matches**: Match-by-match metrics using custom MS SQL dialect precision types (TIME(0)) for pristine storage.
- **Rosters / Groups**: Child bridge tables using Composite Primary Keys to track multi-tournament call-ups and tournament stages seamlessly.

## Data Quality and Engineering Highlights

* **Complex Date Normalization:** Implemented an aggressive RegEx and type-coercion cleaning pipeline in the scraping layer.
* **HTML Structural Adaptability:** Features a resilient scraping logic that navigates shifting Wikipedia templates.
* **Edge Case Management:** Automatically identifies and handles edge cases (such as the 1938 Walkover game) and structural anomalies in the data (such as footnotes, missing appereances, inconsistent data types), ensuring match statistics like attendance, referees, and winners are correctly nullified rather than filled with garbage data.
* **Unicode & Type Safety:** Standardizes specialized characters (En/Em dashes) and ensures numeric fields are cleaned of commas and strings to maintain strict integer/float types for SQL compatibility.
* **Text & Accent Normalization:** Integrated unicodedata NKFD normalization to strip accents globally and applied historical name translation mapping to enforce strict string alignment.

## Usage
```
# 1. Clone the repository
git clone https://github.com/vzqz2186/world_cup_pipeline.git

# 2. install dependencies
pip install beautifulsoup4 requests pandas boto3 sqlalchemy pyodbc unidecode

# 1. Provision AWS Infrastructure
cd terraform
terraform init
terraform apply
cd ..

# 3. Run the extraction and staging pipeline
(local mode exports CSVs to local disk. Default)
python fifa_wc_scraper.py

(cloud mode streams CSVs & _SUCCESS marker directly to S3)
# Linux / macOS
export RUN_MODE=cloud; python scraper.py

# Windows PowerShell
$env:RUN_MODE="cloud"; python scraper.py

# 4. Load the staged data into SQL Server
python fifa_wc_db_loader.py
```

## Roadmap
**Serverless Automation & Cloud DB:** Deploy both stages as AWS Lambda functions orchestrated by Amazon EventBridge and S3 event triggers to automate ingestion into an **AWS RDS SQL Server** instance.
