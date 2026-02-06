# 🚀 Deployment Guide - Agentic Honeypot AI

## 📋 Table of Contents
1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Deployment](#cloud-deployment)
4. [Production Checklist](#production-checklist)
5. [Monitoring & Maintenance](#monitoring--maintenance)

---

## 🏠 Local Development

### Prerequisites
- Python 3.9+
- pip
- Virtual environment (recommended)

### Quick Start
```bash
# 1. Clone repository
git clone <your-repo-url>
cd honeypot-ai

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
python app.py

# Server will start at http://localhost:8000
# API docs: http://localhost:8000/docs
```

### Running Tests
```bash
# Run demo
python demo.py

# Quick test
python quick_test.py

# Run with pytest (if you add tests)
pytest tests/ -v
```

---

## 🐳 Docker Deployment

### Option 1: Docker Compose (Recommended for Local)
```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Option 2: Docker CLI
```bash
# Build image
docker build -t honeypot-ai:latest .

# Run container
docker run -d \
  --name honeypot-ai \
  -p 8000:8000 \
  --restart unless-stopped \
  honeypot-ai:latest

# View logs
docker logs -f honeypot-ai

# Stop container
docker stop honeypot-ai
```

---

## ☁️ Cloud Deployment

### 🔵 1. Deploy to Render.com (FREE Tier Available)

**Step-by-step:**

1. **Create account** at [render.com](https://render.com)

2. **Connect GitHub repository**
   - Push your code to GitHub
   - Connect repository in Render dashboard

3. **Create Web Service**
   - Click "New +" → "Web Service"
   - Select your repository
   - Configure:
     - **Name**: honeypot-ai
     - **Environment**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
     - **Instance Type**: Free (or paid for better performance)

4. **Deploy**
   - Click "Create Web Service"
   - Render will automatically deploy
   - You'll get a URL like: `https://honeypot-ai.onrender.com`

**Render YAML config** (optional, create `render.yaml`):
```yaml
services:
  - type: web
    name: honeypot-ai
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app:app --host 0.0.0.0 --port $PORT
    healthCheckPath: /health
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
```

---

### 🟢 2. Deploy to Railway.app

1. **Create account** at [railway.app](https://railway.app)

2. **Create new project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. **Configure**
   - Railway auto-detects Python
   - Set start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`

4. **Deploy**
   - Automatic deployment on git push
   - Get URL from dashboard

**railway.json config**:
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "uvicorn app:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health",
    "restartPolicyType": "ON_FAILURE"
  }
}
```

---

### 🔴 3. Deploy to Heroku

```bash
# 1. Install Heroku CLI
# Visit: https://devcenter.heroku.com/articles/heroku-cli

# 2. Login
heroku login

# 3. Create app
heroku create honeypot-ai-unique-name

# 4. Create Procfile
echo "web: uvicorn app:app --host 0.0.0.0 --port \$PORT" > Procfile

# 5. Deploy
git add .
git commit -m "Deploy to Heroku"
git push heroku main

# 6. Open app
heroku open
```

**Procfile** (create this file):
```
web: uvicorn app:app --host 0.0.0.0 --port $PORT --workers 4
```

---

### 🟠 4. Deploy to Google Cloud Run

```bash
# 1. Install Google Cloud SDK
# Visit: https://cloud.google.com/sdk/docs/install

# 2. Initialize
gcloud init

# 3. Build and deploy
gcloud run deploy honeypot-ai \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8000

# 4. Get URL
gcloud run services describe honeypot-ai --region us-central1
```

---

### 🟡 5. Deploy to AWS EC2

```bash
# 1. Launch EC2 instance (Ubuntu 22.04)
# 2. SSH into instance
ssh -i your-key.pem ubuntu@ec2-xx-xx-xx-xx.compute.amazonaws.com

# 3. Install dependencies
sudo apt update
sudo apt install -y python3.11 python3-pip nginx

# 4. Clone repository
git clone <your-repo-url>
cd honeypot-ai

# 5. Install Python packages
pip3 install -r requirements.txt

# 6. Run with systemd
sudo nano /etc/systemd/system/honeypot.service
```

**systemd service file**:
```ini
[Unit]
Description=Honeypot AI Service
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/honeypot-ai
ExecStart=/usr/bin/python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable honeypot
sudo systemctl start honeypot

# Configure Nginx reverse proxy
sudo nano /etc/nginx/sites-available/honeypot
```

**Nginx config**:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/honeypot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

### 🟣 6. Deploy to Azure App Service

```bash
# 1. Install Azure CLI
# Visit: https://learn.microsoft.com/en-us/cli/azure/install-azure-cli

# 2. Login
az login

# 3. Create resource group
az group create --name honeypot-rg --location eastus

# 4. Create App Service plan
az appservice plan create \
  --name honeypot-plan \
  --resource-group honeypot-rg \
  --sku B1 \
  --is-linux

# 5. Create web app
az webapp create \
  --resource-group honeypot-rg \
  --plan honeypot-plan \
  --name honeypot-ai-unique \
  --runtime "PYTHON|3.11"

# 6. Deploy code
az webapp up \
  --resource-group honeypot-rg \
  --name honeypot-ai-unique \
  --runtime "PYTHON|3.11"
```

---

## ✅ Production Checklist

### Security
- [ ] Change default CORS settings (restrict origins)
- [ ] Add API authentication (API keys, JWT)
- [ ] Implement rate limiting
- [ ] Use HTTPS only (SSL/TLS)
- [ ] Set up firewall rules
- [ ] Enable logging and monitoring
- [ ] Regular security updates

### Performance
- [ ] Use production WSGI server (Gunicorn + Uvicorn)
- [ ] Configure worker processes based on CPU cores
- [ ] Add Redis/PostgreSQL for persistent storage
- [ ] Implement caching layer
- [ ] Set up CDN for static assets
- [ ] Enable gzip compression

### Reliability
- [ ] Set up health checks
- [ ] Configure auto-restart on failure
- [ ] Implement graceful shutdown
- [ ] Add request timeout limits
- [ ] Set up backup strategy
- [ ] Create disaster recovery plan

### Monitoring
- [ ] Set up application logging
- [ ] Configure error tracking (Sentry)
- [ ] Add performance monitoring (New Relic, DataDog)
- [ ] Create alerts for critical errors
- [ ] Monitor resource usage (CPU, memory)
- [ ] Track API metrics

---

## 📊 Monitoring & Maintenance

### Health Check
```bash
# Check if service is running
curl https://your-domain.com/health

# Expected response:
{
  "status": "healthy",
  "service": "Agentic Honeypot AI",
  "version": "1.0.0",
  "active_conversations": 5,
  "timestamp": "2026-02-06T10:30:00Z"
}
```

### View Statistics
```bash
curl https://your-domain.com/stats
```

### Logs
```bash
# Docker
docker logs -f honeypot-ai

# Render/Railway
# View in dashboard

# Heroku
heroku logs --tail

# Systemd
sudo journalctl -u honeypot -f
```

### Performance Tuning

**Production start command**:
```bash
gunicorn app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  --timeout 120 \
  --graceful-timeout 30
```

**Environment variables**:
```bash
export WORKERS=4  # CPU cores × 2 + 1
export WORKER_CLASS=uvicorn.workers.UvicornWorker
export TIMEOUT=120
export KEEPALIVE=5
```

---

## 🎯 Recommended Deployment for Hackathon

### Best Option: Render.com
**Why?**
- ✅ Free tier available
- ✅ Easy GitHub integration
- ✅ Auto-deployments on push
- ✅ HTTPS by default
- ✅ No credit card required
- ✅ Great for demos

### Quick Deploy Steps:
1. Push code to GitHub
2. Create Render account
3. Connect repository
4. Click "Deploy"
5. Get live URL in ~3 minutes
6. Share URL with judges

---

## 🔧 Troubleshooting

### Port already in use
```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

### Module not found
```bash
pip install -r requirements.txt --upgrade
```

### Docker issues
```bash
# Clean rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

---

## 📞 Support

- **Documentation**: See README.md
- **Issues**: Create GitHub issue
- **Demo**: Run `python demo.py`

---

## 🎉 Post-Deployment

After deployment:
1. Test all endpoints
2. Run demo script against live URL
3. Share URL + API docs link
4. Monitor initial traffic
5. Check logs for errors

**Live API Documentation**:
- Your URL + `/docs` → Interactive Swagger UI
- Example: `https://honeypot-ai.onrender.com/docs`

---

**Good luck with your hackathon! 🚀**
