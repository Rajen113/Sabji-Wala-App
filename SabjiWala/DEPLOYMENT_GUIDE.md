# Sabji Wala Deployment Guide

Comprehensive guide for deploying the Sabji Wala Django application to production environments.

## 📋 Table of Contents

- [Pre-deployment Checklist](#pre-deployment-checklist)
- [Environment Setup](#environment-setup)
- [Database Configuration](#database-configuration)
- [Server Deployment](#server-deployment)
- [Monitoring & Maintenance](#monitoring--maintenance)
- [Troubleshooting](#troubleshooting)

## ✅ Pre-deployment Checklist

### Security Requirements
- [ ] Set `DEBUG = False` in settings.py
- [ ] Configure strong `SECRET_KEY`
- [ ] Set up environment variables for sensitive data
- [ ] Configure HTTPS/SSL
- [ ] Set up firewall rules
- [ ] Configure static files serving

### Dependencies
- [ ] PostgreSQL database
- [ ] Redis server (for real-time features)
- [ ] SMTP server (for email notifications)
- [ ] Stripe account (for payments)

### Environment Variables
- [ ] Database credentials
- [ ] Email server configuration
- [ ] Stripe API keys
- [ ] Django secret key
- [ ] Allowed hosts configuration

## 🛠️ Environment Setup

### 1. Server Requirements

**Minimum Specifications:**
- **OS**: Ubuntu 20.04 LTS or CentOS 8+
- **RAM**: 2GB (4GB recommended)
- **CPU**: 2 cores
- **Storage**: 20GB SSD
- **Network**: Stable internet connection

**Recommended Specifications:**
- **OS**: Ubuntu 22.04 LTS
- **RAM**: 4GB+
- **CPU**: 4 cores
- **Storage**: 50GB SSD
- **Network**: High-speed internet

### 2. Software Installation

#### Ubuntu/Debian
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Install Redis
sudo apt install redis-server -y

# Install Nginx
sudo apt install nginx -y

# Install Git
sudo apt install git -y

# Install Node.js (for static files processing)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

#### CentOS/RHEL
```bash
# Update system
sudo yum update -y

# Install Python and pip
sudo yum install python3 python3-pip -y

# Install PostgreSQL
sudo yum install postgresql postgresql-server -y
sudo postgresql-setup initdb

# Install Redis
sudo yum install redis -y

# Install Nginx
sudo yum install nginx -y

# Install Git
sudo yum install git -y
```

### 3. Database Setup

#### Create Database and User
```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE sabjiwala;
CREATE USER sabjiwala_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE sabjiwala TO sabjiwala_user;
ALTER USER sabjiwala_user CREATEDB;
\q
```

#### Configure PostgreSQL for Production
```bash
# Edit postgresql.conf
sudo nano /etc/postgresql/12/main/postgresql.conf

# Edit pg_hba.conf for remote access
sudo nano /etc/postgresql/12/main/pg_hba.conf
```

### 4. Redis Configuration

#### Configure Redis for Production
```bash
# Edit redis.conf
sudo nano /etc/redis/redis.conf

# Key settings to change:
# bind 127.0.0.1 ::1  # Comment out for local only
# protected-mode yes  # Set to no for remote access
# requirepass your_secure_redis_password
# maxmemory 256mb
# maxmemory-policy allkeys-lru

# Restart Redis
sudo systemctl restart redis
sudo systemctl enable redis
```

## 🚀 Server Deployment

### 1. Application Setup

#### Clone Repository
```bash
cd /var/www
sudo mkdir sabjiwala
sudo chown $USER:$USER sabjiwala
cd sabjiwala
git clone <your-repository-url> .
```

#### Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

#### Environment Configuration
```bash
# Create .env file
nano .env

# Add production environment variables
SECRET_KEY=your-production-secret-key
DEBUG=False
DB_ENGINE=django.db.backends.postgresql
DB_NAME=sabjiwala
DB_USER=sabjiwala_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=your-smtp-host
EMAIL_USE_TLS=True
EMAIL_PORT=587
EMAIL_HOST_USER=your-email
EMAIL_HOST_PASSWORD=your-email-password
STRIPE_PUBLISHABLE_KEY=pk_live_your_key
STRIPE_SECRET_KEY=sk_live_your_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

#### Database Migration
```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

#### Create Superuser
```bash
python manage.py createsuperuser
```

### 2. Web Server Configuration

#### Gunicorn Setup
```bash
# Install Gunicorn
pip install gunicorn

# Create systemd service file
sudo nano /etc/systemd/system/sabjiwala.service

# Add the following content:
[Unit]
Description=Sabji Wala Django Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/sabjiwala
Environment="PATH=/var/www/sabjiwala/venv/bin"
ExecStart=/var/www/sabjiwala/venv/bin/gunicorn --workers 3 --bind unix:/var/www/sabjiwala/sabjiwala.sock SabjiWala.wsgi:application

[Install]
WantedBy=multi-user.target

# Start and enable service
sudo systemctl start sabjiwala
sudo systemctl enable sabjiwala
```

#### Nginx Configuration
```bash
# Create Nginx configuration
sudo nano /etc/nginx/sites-available/sabjiwala

# Add the following content:
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location = /favicon.ico { access_log off; log_not_found off; }

    location /static/ {
        root /var/www/sabjiwala;
    }

    location /media/ {
        root /var/www/sabjiwala;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/sabjiwala/sabjiwala.sock;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/sabjiwala /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

### 3. SSL Configuration

#### Install Certbot
```bash
# Ubuntu/Debian
sudo apt install certbot python3-certbot-nginx -y

# CentOS/RHEL
sudo yum install certbot python3-certbot-nginx -y

# Obtain SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

### 4. Domain Configuration

#### DNS Settings
- **A Record**: Point your domain to server IP
- **CNAME Record**: www.yourdomain.com → yourdomain.com
- **MX Records**: For email functionality

#### Firewall Configuration
```bash
# Allow HTTP and HTTPS
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH

# Enable firewall
sudo ufw enable
```

## 📊 Monitoring & Maintenance

### 1. Application Monitoring

#### System Monitoring
```bash
# Install monitoring tools
sudo apt install htop iotop -y

# Check application status
sudo systemctl status sabjiwala
sudo systemctl status nginx
sudo systemctl status postgresql
sudo systemctl status redis

# View logs
sudo journalctl -u sabjiwala -f
sudo tail -f /var/log/nginx/error.log
```

#### Database Monitoring
```bash
# Check database connections
sudo -u postgres psql -c "SELECT * FROM pg_stat_activity;"

# Database size
sudo -u postgres psql -c "SELECT pg_size_pretty(pg_database_size('sabjiwala'));"

# Backup database
sudo -u postgres pg_dump sabjiwala > backup_$(date +%Y%m%d_%H%M%S).sql
```

### 2. Performance Optimization

#### Gunicorn Configuration
```bash
# Optimal worker configuration
# workers = (2 * CPU cores) + 1
# threads = 2 * workers (if using gthread)

# Example for 4-core server
gunicorn --workers 9 --threads 18 --bind unix:/var/www/sabjiwala/sabjiwala.sock SabjiWala.wsgi:application
```

#### Database Optimization
```bash
# Create indexes for better performance
python manage.py sqlmigrate account 0001
python manage.py sqlmigrate product 0001

# Vacuum and analyze database
sudo -u postgres vacuumdb -f -z sabjiwala
```

#### Redis Optimization
```bash
# Configure Redis memory
# maxmemory 512mb
# maxmemory-policy allkeys-lru

# Monitor Redis performance
redis-cli info memory
redis-cli info stats
```

### 3. Backup Strategy

#### Automated Backups
```bash
# Create backup script
sudo nano /usr/local/bin/backup_sabjiwala.sh

# Add content:
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/var/backups/sabjiwala"

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
sudo -u postgres pg_dump sabjiwala > $BACKUP_DIR/db_backup_$DATE.sql

# Media files backup
tar -czf $BACKUP_DIR/media_backup_$DATE.tar.gz /var/www/sabjiwala/media/

# Keep only last 7 days of backups
find $BACKUP_DIR -type f -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -type f -name "*.tar.gz" -mtime +7 -delete

# Make executable and add to cron
sudo chmod +x /usr/local/bin/backup_sabjiwala.sh
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/backup_sabjiwala.sh
```

### 4. Security Hardening

#### Fail2Ban Configuration
```bash
# Install Fail2Ban
sudo apt install fail2ban -y

# Create jail configuration
sudo nano /etc/fail2ban/jail.local

# Add Django-specific jail
[sabjiwala]
enabled = true
port = http,https
filter = sabjiwala
logpath = /var/log/nginx/error.log
maxretry = 5
bantime = 3600

# Create filter
sudo nano /etc/fail2ban/filter.d/sabjiwala.conf
[Definition]
failregex = ^<HOST> -.*"(GET|POST).*" (404|403|500) .*$
ignoreregex =
```

#### Security Updates
```bash
# Automated security updates
sudo apt install unattended-upgrades -y
sudo dpkg-reconfigure unattended-upgrades

# Manual security updates
sudo apt update && sudo apt upgrade -y
sudo apt autoremove -y
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Application Won't Start
```bash
# Check Gunicorn status
sudo systemctl status sabjiwala

# Check logs
sudo journalctl -u sabjiwala -n 50

# Test Gunicorn manually
cd /var/www/sabjiwala
source venv/bin/activate
gunicorn --bind 127.0.0.1:8000 SabjiWala.wsgi:application
```

#### 2. Database Connection Issues
```bash
# Test database connection
python manage.py dbshell

# Check PostgreSQL status
sudo systemctl status postgresql

# Check database logs
sudo tail -f /var/log/postgresql/postgresql-12-main.log
```

#### 3. Static Files Not Loading
```bash
# Check static files
python manage.py collectstatic --noinput

# Verify Nginx configuration
sudo nginx -t

# Check file permissions
sudo chown -R www-data:www-data /var/www/sabjiwala/static/
sudo chown -R www-data:www-data /var/www/sabjiwala/media/
```

#### 4. Redis Connection Issues
```bash
# Test Redis connection
redis-cli ping

# Check Redis status
sudo systemctl status redis

# Check Redis logs
sudo tail -f /var/log/redis/redis-server.log
```

#### 5. Email Not Sending
```bash
# Test email configuration
python manage.py shell
from django.core.mail import send_mail
send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])

# Check SMTP settings in .env file
```

### Performance Issues

#### High Memory Usage
```bash
# Monitor memory usage
htop
free -h

# Check for memory leaks
pip install memory-profiler
python -m memory_profiler manage.py shell
```

#### Slow Database Queries
```bash
# Enable query logging
python manage.py shell
from django.db import connection
from django.conf import settings
settings.DEBUG = True

# Use pg_stat_statements for query analysis
sudo -u postgres psql -c "CREATE EXTENSION IF NOT EXISTS pg_stat_statements;"
```

#### High CPU Usage
```bash
# Monitor CPU usage
top
htop

# Check for inefficient queries
python manage.py shell
from django.db import connection
connection.queries  # View recent queries
```

### Recovery Procedures

#### Database Recovery
```bash
# Restore from backup
sudo -u postgres psql -d sabjiwala -f /var/backups/sabjiwala/db_backup_latest.sql

# Restore media files
cd /var/www/sabjiwala
sudo tar -xzf /var/backups/sabjiwala/media_backup_latest.tar.gz
```

#### Application Rollback
```bash
# Rollback to previous version
cd /var/www/sabjiwala
git log --oneline -10
git checkout <previous-commit-hash>

# Install requirements
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Restart application
sudo systemctl restart sabjiwala
```

## 📞 Support & Maintenance

### Regular Maintenance Tasks

#### Daily
- [ ] Check application logs
- [ ] Monitor disk space
- [ ] Check backup completion

#### Weekly
- [ ] Review security logs
- [ ] Check application performance
- [ ] Update security patches

#### Monthly
- [ ] Database optimization
- [ ] Full backup verification
- [ ] Security audit

### Emergency Contacts

**Development Team:**
- Email: development@sabjiwala.com
- Phone: +1-XXX-XXX-XXXX

**System Administrator:**
- Email: admin@sabjiwala.com
- Phone: +1-XXX-XXX-XXXX

**Hosting Provider:**
- Support: support@hostingprovider.com
- Phone: +1-XXX-XXX-XXXX

### Escalation Procedure

1. **Level 1**: Check logs and try basic troubleshooting
2. **Level 2**: Contact development team
3. **Level 3**: Contact system administrator
4. **Level 4**: Contact hosting provider

---

**Last Updated**: January 2024
**Version**: 1.0.0
**Environment**: Production
