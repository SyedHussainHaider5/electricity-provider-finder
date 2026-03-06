## US Electricity Provider Finder API

FastAPI-based API for fetching US electricity providers and their plans based on a ZIP code, backed by PostgreSQL and SQLAlchemy.

---

### First-time run (API locally, step-by-step)

Follow these steps in order if you have never run the project before and want to run the API on your machine with your own CSV data.

#### 1. Install Python and (optionally) Docker

- **Python 3.11+** (3.12 recommended): [python.org](https://www.python.org/downloads/).
- For the database you can either:
  - **Use Docker** (easiest): install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and use it only for PostgreSQL, or
  - **Install PostgreSQL** on your machine from [postgresql.org](https://www.postgresql.org/download/).

#### 2. Start PostgreSQL

**Option A – Local PostgreSQL (e.g. PostgreSQL 17 installed on your machine)**

1. Start the PostgreSQL service (Windows: Services → start "PostgreSQL 17", or it may start at boot).
2. Create the database and ensure the `postgres` user can connect with a known password. In **psql** (or pgAdmin → Query Tool), connect as a superuser and run:

```sql
CREATE DATABASE electricity_providers;
ALTER USER postgres PASSWORD 'postgres';
```

If you use a different Windows user for PostgreSQL (e.g. your OS user), create a DB user and grant access:

```sql
CREATE DATABASE electricity_providers;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE electricity_providers TO postgres;
-- If using PostgreSQL 15+, also grant schema usage:
\c electricity_providers
GRANT ALL ON SCHEMA public TO postgres;
```

3. In **Step 4** below, use `.env` with `EPF_DB_HOST=localhost` and the same user/password you set above.

**Option B – Docker**

From the project root:

```bash
docker compose up -d db
```

Wait until the database is ready. The `electricity_providers` database and user are created automatically.

#### 3. Create a virtual environment and install dependencies

From the project root:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux use: `source .venv/bin/activate` instead of `.venv\Scripts\activate`.

#### 4. Environment variables

Copy the example env file and edit if needed:

```bash
copy .env.example .env
```

- For **local PostgreSQL**: keep `EPF_DB_HOST=localhost` and set `EPF_DB_USER` / `EPF_DB_PASSWORD` to the user and password you use to connect (e.g. `postgres` / `postgres` if you ran the SQL above).
- If PostgreSQL is on another host or port, set `EPF_DB_HOST` and `EPF_DB_PORT` in `.env` accordingly.

Defaults in `.env.example` are: `EPF_DB_NAME=electricity_providers`, `EPF_DB_USER=postgres`, `EPF_DB_PASSWORD=postgres`.

#### 5. Create database tables

This creates all tables (zip_codes, providers, provider_plans, zip_code_providers). It also seeds a small set of sample data; your CSV load will add more rows without removing that sample.

```bash
python -m app.db.init_db
```

You should see no errors. If you get a connection error, check that PostgreSQL is running and that `EPF_DB_HOST` in `.env` is `localhost` when running the API on your machine.

#### 6. Load your CSV data

Put your CSV file in the project (e.g. `data\providers.csv`) and run:

```bash
python -m app.db.load_from_csv --path data\providers.csv
```

Use your actual path; for example on Windows: `data\your_file.csv`. The script expects headers: `zip`, `utility_name`, `state`, `service_type`, `ownership`, `res_rate`, etc.

You should see: `Imported N CSV rows.`

#### 7. Start the API

```bash
uvicorn app.main:app --reload
```

- API base: **http://127.0.0.1:8000**
- Interactive docs: **http://127.0.0.1:8000/docs**
- Try: **http://127.0.0.1:8000/providers/77001** (or any ZIP that exists in your CSV).

---

### Project Structure

- **app/main.py**: FastAPI application entrypoint.
- **app/core/config.py**: Settings and environment variable management.
- **app/db/session.py**: Async SQLAlchemy engine and session.
- **app/db/init_db.py**: Creates tables and seeds sample data.
- **app/models/**: SQLAlchemy ORM models (`Provider`, `ProviderPlan`, `ZipCode`, `ZipCodeProvider`).
- **app/schemas/**: Pydantic response models.
- **app/api/routes/providers.py**: `/providers/{zip_code}` endpoint.

### Requirements

- Python 3.11+ (3.12 recommended)
- PostgreSQL 14+ (local or via Docker)

Install Python dependencies:

```bash
pip install -r requirements.txt
```

### Running PostgreSQL Locally (without Docker)

1. **Install PostgreSQL** from your OS package manager or from `https://www.postgresql.org/download/`.
2. Create a database and user matching the defaults in `.env.example`:

```sql
CREATE DATABASE electricity_providers;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE electricity_providers TO postgres;
```

3. Create a `.env` file in the project root (you can copy from `.env.example` and adjust if needed):

```bash
cp .env.example .env
```

If you run Postgres on a different host/port or with different credentials, update the `EPF_DB_*` values accordingly.

### Initialize Database and Seed Data

After PostgreSQL is running and `.env` is configured, create tables and seed sample data:

```bash
python -m app.db.init_db
```

This will:

- Create all tables (`zip_codes`, `providers`, `provider_plans`, `zip_code_providers`).
- Insert a few sample ZIP codes and providers (Houston 77001, Dallas 75201, New York 10001, etc.).

### Importing Your Own CSV Data

If you have your own dataset in CSV format, you can load it into the same tables using the helper script `app/db/load_from_csv.py`.

1. Make sure your CSV has (at least) the following columns:

   - `zip_code`
   - `city`
   - `state`
   - `provider_name`
   - `website` (optional)
   - `customer_service_phone` (optional)
   - `plan_name` (optional)
   - `description` (optional)
   - `rate_cents_per_kwh` (optional)
   - `contract_length_months` (optional)
   - `renewable_percentage` (optional)

   You can omit plan-related fields if your data only covers providers per ZIP. The script will then just create ZIPs, providers, and their associations.

2. Place your CSV file somewhere in the project (for example, `data/providers.csv`).

3. Run the loader (from the project root):

```bash
python -m app.db.load_from_csv --path data/providers.csv
```

This will:

- Create or re-use `zip_codes` and `providers` based on names/ZIPs.
- Ensure a link exists in `zip_code_providers` for each `zip_code` + `provider_name`.
- Optionally create `provider_plans` rows when plan information is present.

### Run FastAPI Locally

Start the API server with Uvicorn:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

- **Interactive docs (Swagger UI)**: `http://127.0.0.1:8000/docs`
- **ReDoc docs**: `http://127.0.0.1:8000/redoc`

### Main Endpoint: `/providers/{zip_code}`

**HTTP method**: `GET`  
**Path**: `/providers/{zip_code}`  
**Description**: Returns all electricity providers and their plans serving the given ZIP code.

#### ZIP Code Validation

- Must be a **5-digit numeric string** (e.g., `77001`).
- If invalid, returns `422 Unprocessable Entity`.

#### Example Request

```bash
curl "http://127.0.0.1:8000/providers/77001"
```

#### Example Success Response

```json
{
  "zip_code": "77001",
  "city": "Houston",
  "state": "TX",
  "providers": [
    {
      "id": 1,
      "name": "Lone Star Electric",
      "website": "https://www.lonestarelectric.example.com",
      "customer_service_phone": "+1-800-000-0001",
      "plans": [
        {
          "id": 1,
          "name": "Fixed 12",
          "description": "12-month fixed rate plan.",
          "rate_cents_per_kwh": 11.5,
          "contract_length_months": 12,
          "renewable_percentage": 20.0
        }
      ]
    }
  ]
}
```

#### Example Not Found Response

```json
{
  "detail": "No providers found for ZIP code 99999."
}
```

### Health Check

- `GET /health` → `{"status": "ok"}`

### Running with Docker (API + PostgreSQL)

1. Build and start services:

```bash
docker-compose up --build
```

This will:

- Start a PostgreSQL container (`db`) with the `electricity_providers` database.
- Build and run the FastAPI container (`api`).
- Run the `app.db.init_db` module inside the API container before starting Uvicorn.

2. Once containers are running, access:

- API base: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`

3. Example request inside Docker setup:

```bash
curl "http://localhost:8000/providers/77001"
```

### Configuration via Environment Variables

The `Settings` class in `app/core/config.py` reads the following variables (with defaults shown):

- **EPF_ENVIRONMENT**: `development`
- **EPF_DB_HOST**: `db`
- **EPF_DB_PORT**: `5432`
- **EPF_DB_NAME**: `electricity_providers`
- **EPF_DB_USER**: `postgres`
- **EPF_DB_PASSWORD**: `postgres`

In Docker, these are set in `docker-compose.yml`. Locally, you can override them in `.env`.

### Extending the Project

The codebase is structured to be easy to extend:

- Add new SQLAlchemy models in `app/models/`.
- Add/extend Pydantic schemas in `app/schemas/`.
- Create additional routers in `app/api/routes/` and include them in `app/main.py`.
- Add more seeding logic in `app/db/init_db.py` as needed.

