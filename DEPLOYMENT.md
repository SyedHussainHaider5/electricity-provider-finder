# Deploying the API on a Linux Server

This guide covers deploying the Electricity Provider Finder API on a Linux server so it is reachable from anywhere.

---

## Docker + static IP (no domain)

Use this if you only have a **static IP** and want to run everything with Docker. No domain or HTTPS in this path.

### 1. Prerequisites

- Docker and Docker Compose on the server (Ubuntu example):

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-plugin
```

- Your server’s **static IP** (e.g. `203.0.113.50`).

### 2. Clone the project

```bash
cd /opt
sudo git clone https://github.com/YOUR_USERNAME/ElectrictyProviderFinderUsingZipCode.git epf
cd epf
```

(Or upload the project with `scp` / `rsync` if you don’t use git.)

### 3. Configure environment and DB password

Create `.env` and set a **strong** database password:

```bash
sudo cp .env.example .env
sudo nano .env
```

Use something like (replace the password):

```env
EPF_ENVIRONMENT=production
EPF_DB_HOST=db
EPF_DB_PORT=5432
EPF_DB_NAME=electricity_providers
EPF_DB_USER=postgres
EPF_DB_PASSWORD=your_secure_password_here
```

Set the **same** password in `docker-compose.yml` for the database:

```bash
sudo nano docker-compose.yml
```

Under the `db` service, set:

```yaml
environment:
  POSTGRES_DB: electricity_providers
  POSTGRES_USER: postgres
  POSTGRES_PASSWORD: your_secure_password_here
```

### 4. Start the stack

```bash
sudo docker compose up -d --build
```

Check that both containers are up:

```bash
sudo docker compose ps
```

### 5. Open the firewall for the API

Allow traffic to the API port (8000 if you use it directly, or 80 if you use Nginx below):

**Option A – Use port 8000 (simplest, no Nginx):**

```bash
sudo ufw allow 8000/tcp
sudo ufw enable
sudo ufw status
```

Then from anywhere:

- Docs: `http://YOUR_STATIC_IP:8000/docs`
- Health: `http://YOUR_STATIC_IP:8000/health`
- Providers: `http://YOUR_STATIC_IP:8000/providers/93457`

**Option B – Use port 80 (no `:8000` in the URL):**

Install Nginx and use the static-IP config:

```bash
sudo apt install -y nginx
sudo cp deploy/nginx-static-ip.conf.example /etc/nginx/sites-available/epf-api
sudo ln -s /etc/nginx/sites-available/epf-api /etc/nginx/sites-enabled/
# Remove default site if it conflicts:
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
sudo ufw allow 80/tcp
sudo ufw enable
```

Then use:

- `http://YOUR_STATIC_IP/docs`
- `http://YOUR_STATIC_IP/health`
- `http://YOUR_STATIC_IP/providers/93457`

### 6. Load your data (if needed)

If you need to load or reload the CSV:

```bash
# Copy your CSV into the project (e.g. with scp from your PC)
# Then run the loader inside the API container:
sudo docker compose exec api python -m app.db.load_from_csv --path /app/iou_zipcodes_2023.csv
```

(If the file is not in the image, mount it with a volume or copy it in first.)

---

## Option 2: Docker with a domain (optional)

If you later add a domain pointing to the same server and want HTTPS, use `deploy/nginx.conf.example` (set `server_name` to your domain) and then:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## Option 3: Native Linux (systemd + Nginx)

PostgreSQL and Python run directly on the server. Good if you prefer no Docker.

### 1. Prerequisites

- Ubuntu/Debian (or similar). Install:

```bash
sudo apt update
sudo apt install -y python3.11-venv python3-pip nginx postgresql postgresql-contrib
```

### 2. PostgreSQL

```bash
sudo -u postgres psql -c "CREATE DATABASE electricity_providers;"
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'your_secure_password';"
# If you use a dedicated user:
# sudo -u postgres psql -c "CREATE USER epf WITH PASSWORD 'your_secure_password';"
# sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE electricity_providers TO epf;"
```

### 3. Application directory and venv

```bash
sudo mkdir -p /opt/epf
sudo git clone https://github.com/YOUR_USERNAME/ElectrictyProviderFinderUsingZipCode.git /opt/epf
cd /opt/epf
sudo python3.11 -m venv venv
sudo ./venv/bin/pip install -r requirements.txt
```

### 4. Environment and DB init

```bash
sudo cp .env.example .env
sudo nano .env
```

Set (for local PostgreSQL):

```env
EPF_ENVIRONMENT=production
EPF_DB_HOST=localhost
EPF_DB_PORT=5432
EPF_DB_NAME=electricity_providers
EPF_DB_USER=postgres
EPF_DB_PASSWORD=your_secure_password
```

Create tables and load data if needed:

```bash
sudo ./venv/bin/python -m app.db.init_db
# Optional: sudo ./venv/bin/python -m app.db.load_from_csv --path /path/to/your.csv
```

### 5. Systemd service

Edit `deploy/epf-api.service`: set `User`, `Group`, `WorkingDirectory`, and `EnvironmentFile` to match your paths (e.g. `/opt/epf` and `/opt/epf/.env`).

```bash
sudo cp deploy/epf-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable epf-api
sudo systemctl start epf-api
sudo systemctl status epf-api
```

### 6. Nginx and firewall

- Use `deploy/nginx.conf.example` as in Option 1: copy to `/etc/nginx/sites-available/epf-api`, replace `YOUR_DOMAIN_OR_IP`, enable, reload nginx.
- Allow 80/443, then restrict 8000 if desired:

```bash
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

Access the API at `http://YOUR_DOMAIN_OR_IP/providers/93457` (or `https://` after certbot).

---

## Summary

| Setup | DB | Access |
|-------|-----|--------|
| **Docker + static IP** | In container | `http://YOUR_IP:8000` or `http://YOUR_IP` (with Nginx on 80) |
| **Docker + domain** | In container | `https://your-domain.com` (after certbot) |
| **Native Linux** | System PostgreSQL | Nginx → app on 8000 |

With **Docker + static IP**, after deployment you can call from anywhere:

- `http://YOUR_STATIC_IP:8000/health` or `http://YOUR_STATIC_IP/health` (if using Nginx)
- `http://YOUR_STATIC_IP:8000/providers/93457`

Use a **strong `EPF_DB_PASSWORD`** and keep the server updated.
