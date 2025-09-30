# Docker Production Deployment
## Quick Start

### Option 1: Deployment Script
```bash
./deploy-frontend.sh
```

### Option 2: Docker Compose
```bash
cp production.env.template .env.production
docker-compose -f docker-compose.prod.yml up -d frontend
```

### Option 3: Manual Commands
```bash
cd frontend-react
docker build -t study-notes-ai-frontend .
docker run -d --name study-notes-frontend -p 80:80 study-notes-ai-frontend
```

## Required Files

| File | Purpose |
|------|---------|
| `frontend-react/Dockerfile` | Multi-stage build configuration |
| `frontend-react/nginx.conf` | Web server configuration |
| `docker-compose.prod.yml` | Container orchestration |
| `deploy-frontend.sh` | Automated deployment |

## Architecture

Two-stage Docker build:
1. Build Stage: Node.js 20 Alpine builds React app
2. Production Stage: Nginx Alpine serves static files

## Configuration

### Environment Variables
Configure in `.env.production`:
- `REACT_APP_API_URL`: Backend API endpoint

### Nginx Features
- Gzip compression
- Security headers
- Asset caching
- SPA routing support
- Health check endpoint

## Monitoring

### Health Check
```bash
curl http://localhost/health
```

### Container Status
```bash
docker ps -f name=study-notes-frontend
```

### View Logs
```bash
docker logs study-notes-frontend
```

## Common Operations

### Update Deployment
```bash
docker stop study-notes-frontend
docker rm study-notes-frontend
./deploy-frontend.sh
```

### Scale Application
```bash
docker-compose -f docker-compose.prod.yml up -d --scale frontend=3
```

### Backup Image
```bash
docker save study-notes-ai-frontend:latest | gzip > frontend-backup.tar.gz
```

## Production Setup

### Reverse Proxy Example
```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Performance Optimization
- Use CDN for static assets
- Nginx caching enabled
- Gzip compression active
- Optimize images before build

### Security Features
- X-Frame-Options header
- X-Content-Type-Options header
- X-XSS-Protection header
- Referrer-Policy header

Additional recommendations:
- SSL/TLS termination
- Content Security Policy
- Rate limiting
- DDoS protection

## Troubleshooting

### Container Issues
```bash
docker logs study-notes-frontend
docker images | grep study-notes-ai-frontend
```

### Build Problems
```bash
docker system prune -a
docker build --no-cache -t study-notes-ai-frontend .
```

### Port Conflicts
```bash
docker run -d --name study-notes-frontend -p 8080:80 study-notes-ai-frontend
lsof -i :80
```

### Performance Monitoring
```bash
docker stats study-notes-frontend
docker exec study-notes-frontend tail -f /var/log/nginx/access.log
```
