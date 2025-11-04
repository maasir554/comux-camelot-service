# Docker Deployment Guide

This guide provides comprehensive instructions for deploying the Comux Camelot Service using Docker.

## Prerequisites

- Docker 20.10 or higher
- Docker Compose 2.0 or higher (optional, for using docker-compose.yml)
- At least 1GB available RAM
- At least 2GB available disk space

## Deployment Methods

### Method 1: Using Docker Compose (Recommended)

Docker Compose provides the easiest way to deploy the service with proper configuration.

#### Step 1: Navigate to Project Directory

```bash
cd /path/to/comux-camelot-service
```

#### Step 2: Build and Start the Service

```bash
docker-compose up -d
```

This command will:
- Build the Docker image
- Create and start the container
- Expose the service on port 8000
- Run the service in detached mode

#### Step 3: Verify Deployment

Check if the container is running:

```bash
docker-compose ps
```

Expected output:
```
NAME                    STATUS              PORTS
comux-camelot-service   Up X minutes        0.0.0.0:8000->8000/tcp
```

Test the health endpoint:

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

#### Step 4: View Logs

```bash
docker-compose logs -f
```

Press `Ctrl+C` to exit log viewing.

#### Step 5: Stop the Service

```bash
docker-compose down
```

To stop and remove volumes:

```bash
docker-compose down -v
```

---

### Method 2: Using Docker CLI

If you prefer not to use Docker Compose, you can use Docker commands directly.

#### Step 1: Build the Image

```bash
docker build -t comux-camelot-service:latest .
```

#### Step 2: Run the Container

```bash
docker run -d \
  --name comux-camelot-service \
  -p 8000:8000 \
  -e ENV=production \
  -e LOG_LEVEL=info \
  --restart unless-stopped \
  comux-camelot-service:latest
```

#### Step 3: Verify Deployment

```bash
docker ps | grep comux-camelot-service
```

Test the health endpoint:

```bash
curl http://localhost:8000/health
```

#### Step 4: View Logs

```bash
docker logs -f comux-camelot-service
```

#### Step 5: Stop the Container

```bash
docker stop comux-camelot-service
docker rm comux-camelot-service
```

---

## Configuration

### Environment Variables

Configure the service by setting environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `ENV` | production | Environment name |
| `LOG_LEVEL` | info | Logging level (debug, info, warning, error) |

#### Using Docker Compose

Edit `docker-compose.yml`:

```yaml
environment:
  - ENV=production
  - LOG_LEVEL=debug
```

#### Using Docker CLI

```bash
docker run -d \
  --name comux-camelot-service \
  -p 8000:8000 \
  -e ENV=production \
  -e LOG_LEVEL=debug \
  comux-camelot-service:latest
```

### Port Mapping

By default, the service runs on port 8000. To use a different host port:

#### Docker Compose

Edit `docker-compose.yml`:

```yaml
ports:
  - "9000:8000"  # Maps host port 9000 to container port 8000
```

#### Docker CLI

```bash
docker run -d \
  --name comux-camelot-service \
  -p 9000:8000 \
  comux-camelot-service:latest
```

---

## Health Checks

The service includes built-in health checks to monitor container health.

### Docker Compose Health Check

The `docker-compose.yml` includes a health check configuration:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

Check container health status:

```bash
docker-compose ps
```

### Manual Health Check

```bash
docker exec comux-camelot-service curl -f http://localhost:8000/health
```

---

## Troubleshooting

### Container Won't Start

1. Check logs:
```bash
docker-compose logs
```

2. Verify port availability:
```bash
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows
```

3. Rebuild image:
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Service Returns Errors

1. Check application logs:
```bash
docker-compose logs -f
```

2. Verify environment variables:
```bash
docker exec comux-camelot-service env
```

3. Test inside container:
```bash
docker exec -it comux-camelot-service bash
curl http://localhost:8000/health
```

### High Memory Usage

1. Check container stats:
```bash
docker stats comux-camelot-service
```

2. Limit memory usage in `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      memory: 1G
```

### Permission Issues

If you encounter permission errors:

```bash
docker-compose down
sudo docker-compose up -d
```

Or adjust file permissions:

```bash
sudo chown -R $USER:$USER .
```

---

## Production Deployment

### Best Practices

1. **Use specific image tags:**
```yaml
image: comux-camelot-service:1.0.0
```

2. **Set resource limits:**
```yaml
deploy:
  resources:
    limits:
      cpus: '1.0'
      memory: 1G
    reservations:
      cpus: '0.5'
      memory: 512M
```

3. **Enable restart policy:**
```yaml
restart: unless-stopped
```

4. **Use production environment:**
```yaml
environment:
  - ENV=production
  - LOG_LEVEL=warning
```

5. **Enable health checks:**
Already configured in docker-compose.yml

### Reverse Proxy Setup (Nginx)

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Increase upload size for PDF files
        client_max_body_size 10M;
    }
}
```

### SSL/TLS Configuration

Use a reverse proxy (Nginx, Traefik, or Caddy) with Let's Encrypt for SSL:

```bash
# Using Certbot with Nginx
sudo certbot --nginx -d api.example.com
```

---

## Scaling

### Running Multiple Instances

```bash
docker-compose up -d --scale camelot-service=3
```

Note: You'll need a load balancer (nginx, HAProxy) to distribute traffic.

### Using Docker Swarm

1. Initialize swarm:
```bash
docker swarm init
```

2. Deploy stack:
```bash
docker stack deploy -c docker-compose.yml camelot-stack
```

3. Scale service:
```bash
docker service scale camelot-stack_camelot-service=3
```

---

## Monitoring

### Container Logs

```bash
# Follow logs
docker-compose logs -f

# Last 100 lines
docker-compose logs --tail=100

# Specific service logs
docker-compose logs camelot-service
```

### Resource Usage

```bash
# Real-time stats
docker stats comux-camelot-service

# Detailed inspection
docker inspect comux-camelot-service
```

### Health Monitoring

```bash
# Manual health check
curl http://localhost:8000/health

# Automated monitoring (add to cron)
*/5 * * * * curl -f http://localhost:8000/health || echo "Service down" | mail -s "Alert" admin@example.com
```

---

## Backup and Restore

### Backup Image

```bash
# Save image to tar file
docker save comux-camelot-service:latest > camelot-service-backup.tar

# Compress backup
gzip camelot-service-backup.tar
```

### Restore Image

```bash
# Decompress
gunzip camelot-service-backup.tar.gz

# Load image
docker load < camelot-service-backup.tar
```

---

## Updates and Maintenance

### Updating the Service

1. Pull latest code:
```bash
git pull origin main
```

2. Rebuild and restart:
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Cleaning Up

Remove unused images:
```bash
docker image prune -a
```

Remove unused containers:
```bash
docker container prune
```

Complete cleanup:
```bash
docker system prune -a --volumes
```

---

## Security Considerations

1. **Run as non-root user:** Consider adding a non-root user in the Dockerfile
2. **Limit network exposure:** Use firewall rules to restrict access
3. **Regular updates:** Keep base images and dependencies updated
4. **Scan for vulnerabilities:** Use `docker scan comux-camelot-service:latest`
5. **Use secrets:** Store sensitive data in Docker secrets or environment files
6. **Enable AppArmor/SELinux:** Use security modules in production

---

## Support

For deployment issues or questions, please contact the development team or consult the main [README.md](README.md) for additional information.
