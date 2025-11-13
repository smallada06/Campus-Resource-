# Deployment Guide

## Overview

This guide covers deploying the Campus Resource Hub application to various environments, from development to production. The application is designed to be flexible and can be deployed using traditional servers, containers, or cloud platforms.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Development Deployment](#development-deployment)
3. [Production Deployment](#production-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Database Setup](#database-setup)
7. [Environment Configuration](#environment-configuration)
8. [Monitoring and Maintenance](#monitoring-and-maintenance)
9. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

**Minimum Requirements:**
- Python 3.8+
- 2GB RAM
- 10GB disk space
- Linux/macOS/Windows

**Recommended for Production:**
- Python 3.11+
- 4GB+ RAM
- 50GB+ disk space
- Linux (Ubuntu 20.04+ or CentOS 8+)
- Reverse proxy (Nginx/Apache)
- Database server (PostgreSQL/MySQL)

### Dependencies

1. **Python Environment**
   ```bash
   python3 --version  # Should be 3.8+
   pip3 --version
   ```

2. **Database (Production)**
   ```bash
   # PostgreSQL
   sudo apt-get install postgresql postgresql-contrib
   
   # MySQL
   sudo apt-get install mysql-server
   ```

3. **Web Server (Production)**
   ```bash
   # Nginx
   sudo apt-get install nginx
   
   # Apache
   sudo apt-get install apache2
   ```

## Development Deployment

### Quick Start

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd "Final Project_AiDD"
   ```

2. **Create Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate  # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # For development
   ```

4. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Initialize Database**
   ```bash
   cd src
   python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
   ```

6. **Run Development Server**
   ```bash
   export FLASK_ENV=development
   export FLASK_DEBUG=True
   python app.py
   ```

### Development with Docker

1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY src/ .
   
   EXPOSE 5000
   
   CMD ["python", "app.py"]
   ```

2. **Build and Run**
   ```bash
   docker build -t campus-resource-hub .
   docker run -p 5000:5000 --env-file .env campus-resource-hub
   ```

## Production Deployment

### Option 1: Traditional Server Deployment

#### 1. Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install python3.11 python3.11-venv python3.11-dev

# Install system dependencies
sudo apt install build-essential libpq-dev nginx supervisor
```

#### 2. Application Setup

```bash
# Create application user
sudo useradd -m -s /bin/bash appuser
sudo su - appuser

# Clone and setup application
git clone <repository-url> /home/appuser/campus-resource-hub
cd /home/appuser/campus-resource-hub

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Setup environment
cp .env.example .env
# Edit .env for production
```

#### 3. Database Setup (PostgreSQL)

```bash
# Create database
sudo -u postgres psql
CREATE DATABASE campus_resource_hub;
CREATE USER app_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE campus_resource_hub TO app_user;
\q

# Update .env
DATABASE_URL=postgresql://app_user:secure_password@localhost/campus_resource_hub
```

#### 4. Initialize Application

```bash
cd /home/appuser/campus-resource-hub/src
source ../venv/bin/activate
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

#### 5. Gunicorn Configuration

Create `/home/appuser/campus-resource-hub/gunicorn.conf.py`:

```python
bind = "127.0.0.1:8000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 5
preload_app = True
user = "appuser"
group = "appuser"
tmp_upload_dir = None
errorlog = "/home/appuser/campus-resource-hub/logs/gunicorn_error.log"
accesslog = "/home/appuser/campus-resource-hub/logs/gunicorn_access.log"
loglevel = "info"
```

#### 6. Supervisor Configuration

Create `/etc/supervisor/conf.d/campus-resource-hub.conf`:

```ini
[program:campus-resource-hub]
command=/home/appuser/campus-resource-hub/venv/bin/gunicorn -c /home/appuser/campus-resource-hub/gunicorn.conf.py app:app
directory=/home/appuser/campus-resource-hub/src
user=appuser
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/appuser/campus-resource-hub/logs/supervisor.log
environment=FLASK_ENV=production
```

#### 7. Nginx Configuration

Create `/etc/nginx/sites-available/campus-resource-hub`:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    
    client_max_body_size 16M;
    
    location /static {
        alias /home/appuser/campus-resource-hub/src/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
}
```

#### 8. SSL Configuration with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

#### 9. Start Services

```bash
# Enable and start services
sudo ln -s /etc/nginx/sites-available/campus-resource-hub /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start campus-resource-hub
```

### Option 2: Docker Production Deployment

#### 1. Production Dockerfile

```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV FLASK_ENV=production

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN useradd --create-home --shell /bin/bash app

# Set work directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy project
COPY src/ .

# Change ownership
RUN chown -R app:app /app

# Switch to app user
USER app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "app:app"]
```

#### 2. Docker Compose for Production

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=postgresql://postgres:password@db:5432/campus_resource_hub
    depends_on:
      - db
      - redis
    volumes:
      - static_volume:/app/static
      - media_volume:/app/uploads
    restart: unless-stopped

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=campus_resource_hub
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - static_volume:/app/static
      - media_volume:/app/uploads
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - web
    restart: unless-stopped

volumes:
  postgres_data:
  static_volume:
  media_volume:
```

#### 3. Production Nginx Configuration

```nginx
events {
    worker_connections 1024;
}

http {
    upstream app {
        server web:8000;
    }

    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;

        client_max_body_size 16M;

        location /static/ {
            alias /app/static/;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        location /uploads/ {
            alias /app/uploads/;
            expires 30d;
        }

        location / {
            proxy_pass http://app;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

## Cloud Deployment

### AWS Deployment

#### 1. EC2 Instance Setup

```bash
# Launch EC2 instance (Ubuntu 20.04)
# Security Group: HTTP (80), HTTPS (443), SSH (22)

# Connect and update
ssh -i your-key.pem ubuntu@your-ec2-ip
sudo apt update && sudo apt upgrade -y

# Follow traditional server deployment steps
```

#### 2. RDS Database Setup

```bash
# Create RDS PostgreSQL instance
# Note the endpoint and credentials
# Update .env with RDS connection string
DATABASE_URL=postgresql://username:password@your-rds-endpoint:5432/campus_resource_hub
```

#### 3. Elastic Beanstalk Deployment

Create `application.py`:
```python
from src.app import create_app

application = create_app()

if __name__ == "__main__":
    application.run()
```

Create `.ebextensions/python.config`:
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: application.py
  aws:elasticbeanstalk:environment:proxy:staticfiles:
    /static: src/static
```

Deploy:
```bash
eb init
eb create production-env
eb deploy
```

### Heroku Deployment

#### 1. Prepare for Heroku

Create `Procfile`:
```
web: cd src && gunicorn app:app
release: cd src && python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

Create `runtime.txt`:
```
python-3.11.6
```

#### 2. Deploy to Heroku

```bash
# Install Heroku CLI
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key

# Deploy
git push heroku main
```

### Digital Ocean App Platform

Create `.do/app.yaml`:
```yaml
name: campus-resource-hub
services:
- name: web
  source_dir: /
  github:
    repo: your-username/your-repo
    branch: main
  run_command: cd src && gunicorn --worker-tmp-dir /dev/shm app:app
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  routes:
  - path: /
  envs:
  - key: FLASK_ENV
    value: production
databases:
- engine: PG
  name: main-db
  version: "13"
```

Deploy:
```bash
doctl apps create .do/app.yaml
```

## Database Setup

### PostgreSQL Production Setup

#### 1. Installation and Configuration

```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Configure PostgreSQL
sudo -u postgres psql
ALTER USER postgres PASSWORD 'secure_password';
CREATE DATABASE campus_resource_hub;
CREATE USER app_user WITH PASSWORD 'app_password';
GRANT ALL PRIVILEGES ON DATABASE campus_resource_hub TO app_user;
\q

# Configure PostgreSQL settings
sudo nano /etc/postgresql/13/main/postgresql.conf
# Adjust memory and connection settings

sudo nano /etc/postgresql/13/main/pg_hba.conf
# Configure authentication
```

#### 2. Performance Tuning

```sql
-- postgresql.conf optimizations
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200
```

#### 3. Backup Strategy

```bash
# Create backup script
cat > /home/appuser/backup.sh << EOF
#!/bin/bash
BACKUP_DIR="/home/appuser/backups"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -h localhost -U app_user campus_resource_hub > $BACKUP_DIR/backup_$DATE.sql
find $BACKUP_DIR -name "backup_*.sql" -mtime +7 -delete
EOF

chmod +x /home/appuser/backup.sh

# Add to crontab
crontab -e
# Add: 0 2 * * * /home/appuser/backup.sh
```

### MySQL Alternative

```bash
# Install MySQL
sudo apt install mysql-server

# Secure installation
sudo mysql_secure_installation

# Create database
sudo mysql
CREATE DATABASE campus_resource_hub;
CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'app_password';
GRANT ALL PRIVILEGES ON campus_resource_hub.* TO 'app_user'@'localhost';
FLUSH PRIVILEGES;

# Update .env
DATABASE_URL=mysql://app_user:app_password@localhost/campus_resource_hub
```

## Environment Configuration

### Production Environment Variables

```bash
# Application
FLASK_ENV=production
SECRET_KEY=your-very-secure-secret-key
DATABASE_URL=postgresql://user:pass@localhost/dbname

# Security
BCRYPT_LOG_ROUNDS=12
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True

# AI Services
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key

# Email
MAIL_SERVER=smtp.your-provider.com
MAIL_USERNAME=your-email@domain.com
MAIL_PASSWORD=your-email-password

# Performance
CACHE_TYPE=redis
REDIS_URL=redis://localhost:6379/0

# Monitoring
SENTRY_DSN=your-sentry-dsn
```

### Security Configuration

```bash
# Firewall setup
sudo ufw enable
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443

# Fail2ban for SSH protection
sudo apt install fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

# Automatic security updates
sudo apt install unattended-upgrades
sudo dpkg-reconfigure unattended-upgrades
```

## Monitoring and Maintenance

### 1. Application Monitoring

#### Health Check Endpoint

```python
# Add to app.py
@app.route('/health')
def health_check():
    try:
        # Check database connection
        db.session.execute(text('SELECT 1'))
        
        # Check AI services
        ai_status = check_ai_services()
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'ai_services': ai_status,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500
```

#### Monitoring Script

```bash
#!/bin/bash
# monitoring.sh

# Check application health
curl -f http://localhost/health || echo "App health check failed"

# Check disk space
df -h | awk '$5 > "80%" {print "Warning: " $5 " disk usage on " $1}'

# Check memory usage
free -m | awk 'NR==2{printf "Memory Usage: %s/%sMB (%.2f%%)\n", $3,$2,$3*100/$2}'

# Check logs for errors
tail -n 100 /home/appuser/campus-resource-hub/logs/gunicorn_error.log | grep -i error
```

### 2. Log Management

```bash
# Logrotate configuration
sudo nano /etc/logrotate.d/campus-resource-hub

/home/appuser/campus-resource-hub/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 appuser appuser
    postrotate
        supervisorctl restart campus-resource-hub
    endscript
}
```

### 3. Performance Monitoring

```python
# Add to app.py
import time
from flask import g

@app.before_request
def before_request():
    g.start_time = time.time()

@app.after_request
def after_request(response):
    duration = time.time() - g.start_time
    if duration > 1.0:  # Log slow requests
        app.logger.warning(f'Slow request: {request.endpoint} took {duration:.2f}s')
    return response
```

### 4. Database Maintenance

```bash
# PostgreSQL maintenance script
#!/bin/bash

# Vacuum and analyze
sudo -u postgres psql -d campus_resource_hub -c "VACUUM ANALYZE;"

# Check database size
sudo -u postgres psql -d campus_resource_hub -c "SELECT pg_size_pretty(pg_database_size('campus_resource_hub'));"

# Check table sizes
sudo -u postgres psql -d campus_resource_hub -c "
SELECT relname as 'Table',
  pg_size_pretty(pg_relation_size(relid)) As 'Size'
FROM pg_catalog.pg_statio_user_tables
ORDER BY pg_relation_size(relid) DESC;"
```

## Troubleshooting

### Common Issues

#### 1. Application Won't Start

```bash
# Check logs
sudo supervisorctl tail campus-resource-hub stderr

# Check configuration
cd /home/appuser/campus-resource-hub/src
source ../venv/bin/activate
python -c "from app import create_app; app = create_app()"

# Check dependencies
pip list
pip check
```

#### 2. Database Connection Issues

```bash
# Test database connection
psql -h localhost -U app_user -d campus_resource_hub

# Check PostgreSQL status
sudo systemctl status postgresql

# Check logs
sudo tail -f /var/log/postgresql/postgresql-13-main.log
```

#### 3. High Memory Usage

```bash
# Check processes
ps aux --sort=-%mem | head

# Optimize Gunicorn workers
# Edit gunicorn.conf.py: reduce workers or use gevent

# Monitor memory
watch -n 1 'free -m'
```

#### 4. Slow Performance

```bash
# Check database performance
sudo -u postgres psql -d campus_resource_hub -c "
SELECT query, mean_time, calls
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;"

# Check application logs for slow requests
grep "Slow request" /home/appuser/campus-resource-hub/logs/gunicorn_access.log

# Monitor system resources
htop
iotop
```

### Recovery Procedures

#### 1. Application Recovery

```bash
# Restart application
sudo supervisorctl restart campus-resource-hub

# Restart all services
sudo systemctl restart nginx
sudo systemctl restart postgresql
sudo supervisorctl restart all
```

#### 2. Database Recovery

```bash
# Restore from backup
sudo -u postgres psql -d postgres -c "DROP DATABASE IF EXISTS campus_resource_hub;"
sudo -u postgres psql -d postgres -c "CREATE DATABASE campus_resource_hub;"
sudo -u postgres psql -d campus_resource_hub < /home/appuser/backups/backup_latest.sql
```

#### 3. Complete System Recovery

```bash
# Full system restore script
#!/bin/bash

echo "Starting system recovery..."

# Stop services
sudo supervisorctl stop all
sudo systemctl stop nginx

# Restore database
echo "Restoring database..."
# [database restore commands]

# Update application
echo "Updating application..."
cd /home/appuser/campus-resource-hub
git pull origin main
source venv/bin/activate
pip install -r requirements.txt

# Start services
sudo systemctl start nginx
sudo supervisorctl start all

echo "Recovery complete!"
```

### Maintenance Checklist

#### Daily
- [ ] Check application health endpoint
- [ ] Monitor error logs
- [ ] Verify backup completion
- [ ] Check disk space

#### Weekly
- [ ] Review performance metrics
- [ ] Update security patches
- [ ] Analyze usage patterns
- [ ] Test backup restoration

#### Monthly
- [ ] Review and rotate logs
- [ ] Update dependencies
- [ ] Performance optimization review
- [ ] Security audit
- [ ] Database maintenance

---

For additional support, refer to the [main documentation](../README.md) or contact the development team.
