# Deployment Guide

## Production Deployment Options

### Option 1: Docker (Recommended)

#### Build & Deploy
```bash
# Build image
docker-compose build

# Run in production mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

#### Environment Variables
Edit `docker-compose.yml`:
```yaml
environment:
  - DATABASE_URL=postgresql://user:pass@db:5432/aegis
  - SECRET_KEY=${SECRET_KEY}
  - MODEL_PATH=./models/Phi-3.5-mini-instruct-Q4_K_M.gguf
```

### Option 2: Railway

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway up
```

Add environment variables in Railway dashboard.

### Option 3: Render

1. Connect GitHub repository
2. Select "Web Service"
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables

### Option 4: DigitalOcean

```bash
# Create droplet (Ubuntu 22.04, 4GB RAM)
ssh root@your-droplet-ip

# Clone repository
git clone https://github.com/your-repo/aegis-firewall
cd aegis-firewall

# Run setup
./complete_setup.sh

# Install nginx
apt install nginx

# Configure nginx (see below)
```

## Production Configuration

### 1. Environment Variables

**Required:**
```bash
SECRET_KEY=<generate-with-openssl-rand-hex-32>
DATABASE_URL=postgresql://user:pass@host:5432/db
MODEL_PATH=/app/models/Phi-3.5-mini-instruct-Q4_K_M.gguf
```

**Optional:**
```bash
ALLOWED_ORIGINS=https://yourdomain.com
RATE_LIMIT_PER_MINUTE=100
LOG_LEVEL=INFO
```

### 2. HTTPS/SSL

#### Using Nginx
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### Get SSL Certificate
```bash
apt install certbot python3-certbot-nginx
certbot --nginx -d yourdomain.com
```

### 3. Database Migration

**Switch to PostgreSQL:**

```bash
# Install PostgreSQL
apt install postgresql postgresql-contrib

# Create database
sudo -u postgres psql
CREATE DATABASE aegis_firewall;
CREATE USER aegis WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE aegis_firewall TO aegis;
\q

# Update .env
DATABASE_URL=postgresql://aegis:your-password@localhost:5432/aegis_firewall
```

### 4. Process Management

#### Using systemd
Create `/etc/systemd/system/aegis.service`:
```ini
[Unit]
Description=AEGIS Firewall API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/aegis-firewall
Environment="PATH=/var/www/aegis-firewall/venv/bin"
ExecStart=/var/www/aegis-firewall/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
systemctl enable aegis
systemctl start aegis
systemctl status aegis
```

## Monitoring

### Health Check Endpoint
```bash
GET /
```

Returns:
```json
{
  "name": "AEGIS Agentic Firewall",
  "version": "2.0.0",
  "status": "operational"
}
```

### Logging

Logs are in `data/logs/app.log`

**View logs:**
```bash
tail -f data/logs/app.log
```

### Metrics (Optional)

Add Prometheus metrics:
```bash
pip install prometheus-fastapi-instrumentator
```

## Scaling

### Horizontal Scaling

Run multiple instances behind load balancer:

```nginx
upstream aegis_backend {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    location / {
        proxy_pass http://aegis_backend;
    }
}
```

### Vertical Scaling

**Recommended specs:**
- **Small** (1-100 req/sec): 2 CPU, 4GB RAM
- **Medium** (100-500 req/sec): 4 CPU, 8GB RAM
- **Large** (500+ req/sec): 8 CPU, 16GB RAM

## Security Checklist

- [ ] HTTPS enabled
- [ ] SECRET_KEY is random (32+ chars)
- [ ] Database credentials secured
- [ ] CORS origins whitelisted
- [ ] Rate limiting enabled
- [ ] Firewall rules configured
- [ ] Regular backups enabled
- [ ] Monitoring alerts set up

## Backup & Recovery

### Backup Database
```bash
pg_dump aegis_firewall > backup.sql
```

### Restore Database
```bash
psql aegis_firewall < backup.sql
```

### Backup Model
```bash
tar -czf models-backup.tar.gz models/
```

## Troubleshooting

### High Memory Usage
- Check model is Q4_K_M quantized (not F16)
- Limit concurrent requests
- Add swap space

### Slow Response
- Check model loaded successfully
- Verify CPU/RAM not maxed
- Check network latency

### Database Connection Errors
- Verify DATABASE_URL correct
- Check PostgreSQL running
- Test connection: `psql $DATABASE_URL`

## Cost Estimates

### Cloud Hosting (Monthly)
- **Railway**: $5-20 (hobby tier)
- **Render**: $7-25 (starter)
- **DigitalOcean**: $12-48 (droplet)
- **AWS**: $20-100 (t3.medium)

### Traffic Costs
- Most providers: Free up to 100GB/month
- Beyond: ~$0.10/GB

## Support

- Documentation: `/docs` folder
- Issues: GitHub Issues
- Email: support@aegis-firewall.com
