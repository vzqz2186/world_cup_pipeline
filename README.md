# FIFA World Cup Data Engineering Pipeline

**Author:** Daniel Vazquez\
**Status:** Active development\
**Language:** Python\
**Libraries:** Pandas, BeautifulSoup, Requests, SQLAlchemy, Unidecode\
**Database:** Microsoft SQL Server

Hosted here is a modular Python-based data pipeline designed to extract historical FIFA World Cup data (1930–2026) from the web, structure and normalize the data into pandas DataFrames, export clean datasets, and ingest them into a relational SQL Server database.

## Pipeline Architecture

The pipeline is decoupled into two distinct stages to support both local execution and serverless cloud deployment:

1. **Extraction & Transformation (`fifa_wc_scraper.py`):** Scrapes historical tournament, team, player roster, and match data (1930–2026), including multi-page group stages (1998–2026) and the expanded 48-team format—normalizes schemas, and outputs clean CSV datasets.
2. **Database Ingestion (`fifa_wc_db_loader.py`):** Reads the staged CSV exports, provisions missing relational tables via SQLAlchemy, and bulk-loads the data into Microsoft SQL Server in strict foreign-key dependency order.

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
# Clone the repository
git clone https://github.com/vzqz2186/world-cup-pipeline.git

# install dependencies
pip install beautifulsoup4 requests pandas sqlalchemy pyodbc

# 1. Run the scraper to extract and export clean CSVs
python scraper.py

# 2. Load the staged CSVs into SQL Server
python db_loader.py
```

## Roadmap
- **Cloud Migration:** Upload cleaned CSV outputs to **AWS S3** with versioning and lifecycle policies.
- **Serverless Automation & Cloud DB:** Deploy both stages as AWS Lambda functions orchestrated by Amazon EventBridge and S3 event triggers to automate ingestion into an **AWS RDS SQL Server** instance.