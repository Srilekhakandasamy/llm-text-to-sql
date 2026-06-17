# TextToSQL Deployment Guide

## Prerequisites
- Docker installed
- Docker Hub account (for image hosting)
- Cloud provider account (AWS, GCP, Azure, or Heroku)
- Git repository (optional but recommended)

## Step 1: Push Images to Docker Hub

### 1.1 Login to Docker Hub
```bash
docker login
# Enter your Docker Hub username and password
```

### 1.2 Tag Images
```bash
# Tag backend
docker tag texttosql-backend:latest YOUR_DOCKERHUB_USERNAME/texttosql-backend:latest
docker tag texttosql-backend:latest YOUR_DOCKERHUB_USERNAME/texttosql-backend:v1.0

# Tag frontend
docker tag texttosql-frontend:latest YOUR_DOCKERHUB_USERNAME/texttosql-frontend:latest
docker tag texttosql-frontend:latest YOUR_DOCKERHUB_USERNAME/texttosql-frontend:v1.0
```

### 1.3 Push Images
```bash
# Push backend
docker push YOUR_DOCKERHUB_USERNAME/texttosql-backend:latest
docker push YOUR_DOCKERHUB_USERNAME/texttosql-backend:v1.0

# Push frontend
docker push YOUR_DOCKERHUB_USERNAME/texttosql-frontend:latest
docker push YOUR_DOCKERHUB_USERNAME/texttosql-frontend:v1.0
```

## Step 2: Deployment Options

### Option A: AWS EC2 (Recommended for Production)
1. Launch an EC2 instance (t3.medium or larger)
2. Install Docker and Docker Compose
3. Clone your repository
4. Update docker-compose.yml with your image names
5. Run: `docker-compose up -d`
6. Configure security groups to allow ports 3000, 8000

### Option B: AWS ECS (Container Orchestration)
1. Create ECS cluster
2. Create task definitions for backend and frontend
3. Create services for each task
4. Configure load balancer
5. Set environment variables

### Option C: Heroku (Quick Deployment)
1. Install Heroku CLI
2. Create Heroku app
3. Deploy using Docker containers
4. Configure PostgreSQL add-on

### Option D: Google Cloud Run (Serverless)
1. Enable Cloud Run API
2. Create services from container images
3. Deploy backend and frontend separately
4. Use Cloud SQL for PostgreSQL

### Option E: Digital Ocean App Platform
1. Create app on App Platform
2. Connect GitHub repository
3. Configure services (backend, frontend, database)
4. Deploy automatically on push

### Option F: Azure Container Instances
1. Push images to Azure Container Registry
2. Create container instances
3. Configure networking
4. Set up database

## Step 3: Environment Configuration

Create a `.env` file for production:

```env
# Database
POSTGRES_DB=texttosql_prod
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password
DATABASE_URL=postgresql://postgres:password@db-host:5432/texttosql_prod

# Backend
SECRET_KEY=your_secret_key
APP_ENV=production
BACKEND_URL=https://api.yourdomain.com

# Frontend
REACT_APP_API_URL=https://api.yourdomain.com/api
VITE_API_URL=https://api.yourdomain.com/api
```

## Step 4: Domain & SSL Setup

1. Register a domain name
2. Configure DNS to point to your deployment
3. Set up SSL certificate (Let's Encrypt - free)
4. Configure reverse proxy (Nginx)

## Step 5: Monitoring & Logging

1. Set up CloudWatch (AWS) / Stackdriver (GCP) / Application Insights (Azure)
2. Configure alerting
3. Set up centralized logging
4. Monitor application performance

## Quick Start Commands

### Deploy on EC2
```bash
# SSH into EC2 instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Install Docker
sudo yum install docker -y
sudo systemctl start docker

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone and run
git clone https://github.com/your-username/texttosql.git
cd texttosql
docker-compose up -d
```

### Deploy on Heroku
```bash
heroku login
heroku create your-app-name
heroku addons:create heroku-postgresql:standard-0
git push heroku main
```

### Deploy on Docker Hub
```bash
docker login
docker push your-username/texttosql-backend:latest
docker push your-username/texttosql-frontend:latest
```

## Post-Deployment Checks

- [ ] Frontend accessible at your domain
- [ ] Backend API responding at /health
- [ ] Database connected and accessible
- [ ] SSL certificate configured
- [ ] Monitoring and logging active
- [ ] Auto-scaling configured (if applicable)
- [ ] Backups scheduled
- [ ] CI/CD pipeline configured

## Scaling Recommendations

- Use load balancer for multiple backend instances
- Use managed database service (AWS RDS, GCP Cloud SQL)
- Configure auto-scaling based on CPU/memory
- Use CDN for frontend assets (CloudFront, Cloudflare)
- Cache frequently used queries
