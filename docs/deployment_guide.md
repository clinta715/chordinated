# ChordMaster Deployment Guide

This comprehensive guide covers deployment strategies, production considerations, and operational best practices for ChordMaster.

## Deployment Overview

### Deployment Options

#### 1. Development Deployment
- **Target**: Local development and testing
- **Complexity**: Low
- **Scale**: Single user
- **Maintenance**: Manual updates

#### 2. Production Deployment
- **Target**: Production environment
- **Complexity**: Medium to High
- **Scale**: Multiple users
- **Maintenance**: Automated updates

#### 3. Enterprise Deployment
- **Target**: Large-scale enterprise environment
- **Complexity**: High
- **Scale**: Many users, high availability
- **Maintenance**: Automated, with monitoring

### Deployment Architecture

#### Single-Server Deployment
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Load Balancer │───▶│  Web Server      │───▶│  Application    │
│                 │    │  (Nginx/Apache)  │    │  Server         │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  Database        │
                       │  (ChromaDB)      │
                       └──────────────────┘
```

#### Multi-Server Deployment
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Load Balancer │───▶│  Web Server 1    │───▶│  App Server 1   │
│                 │    │  (Nginx)         │    │  (Gunicorn)     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
          │                     │                     │
          ▼                     ▼                     ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Web Server 2   │───▶│  App Server 2    │───▶│  App Server 3   │
│  (Nginx)        │    │  (Gunicorn)      │    │  (Gunicorn)     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  Database        │
                       │  Cluster         │
                       └──────────────────┘
```

## Pre-Deployment Checklist

### System Requirements
- [ ] Operating system compatibility verified
- [ ] Hardware requirements met
- [ ] Network connectivity confirmed
- [ ] Storage space allocated
- [ ] Backup systems in place

### Security Considerations
- [ ] Firewall rules configured
- [ ] SSL/TLS certificates obtained
- [ ] User authentication setup
- [ ] Access controls defined
- [ ] Security monitoring enabled

### Performance Baseline
- [ ] Load testing completed
- [ ] Performance benchmarks established
- [ ] Resource utilization monitored
- [ ] Scalability limits identified

### Backup and Recovery
- [ ] Backup procedures documented
- [ ] Recovery processes tested
- [ ] Data integrity verified
- [ ] Disaster recovery plan in place

## Deployment Strategies

### 1. Manual Deployment

#### Prerequisites
- Target server access (SSH)
- Python environment configured
- Dependencies installed
- Configuration files prepared

#### Steps
```bash
# 1. Connect to server
ssh user@your-server.com

# 2. Navigate to application directory
cd /opt/chordmaster

# 3. Backup existing installation
cp -r . ../backup_$(date +%Y%m%d_%H%M%S)

# 4. Pull latest changes
git pull origin main

# 5. Update dependencies
pip install -r requirements.txt

# 6. Run database migrations (if applicable)
chordmaster database --database-path ./vectors --operation rebuild

# 7. Restart services
sudo systemctl restart chordmaster

# 8. Verify deployment
curl http://localhost:8000/health
```

#### Rollback Procedure
```bash
# 1. Stop services
sudo systemctl stop chordmaster

# 2. Restore backup
cp -r ../backup_previous/* .

# 3. Restart services
sudo systemctl start chordmaster

# 4. Verify rollback
curl http://localhost:8000/health
```

### 2. Automated Deployment with Docker

#### Docker Setup
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN pip install -e .

EXPOSE 8000
CMD ["chordmaster", "serve", "--host", "0.0.0.0", "--port", "8000"]
```

#### Docker Compose Configuration
```yaml
# docker-compose.yml
version: '3.8'
services:
  chordmaster:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./config:/app/config
    environment:
      - CHORDMASTER_CONFIG_PATH=/app/config
      - CHORDMASTER_DATA_DIR=/app/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

#### Deployment Script
```bash
#!/bin/bash
# deploy.sh

# Pull latest images
docker-compose pull

# Stop existing containers
docker-compose down

# Start updated containers
docker-compose up -d

# Wait for health check
sleep 30

# Verify deployment
curl http://localhost:8000/health
```

### 3. Cloud Deployment

#### AWS Deployment
```bash
# Using AWS ECS Fargate

# 1. Build and push Docker image
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker build -t chordmaster .
docker tag chordmaster:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/chordmaster:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/chordmaster:latest

# 2. Update ECS service
aws ecs update-service --cluster chordmaster-cluster --service chordmaster-service --force-new-deployment

# 3. Verify deployment
aws ecs wait services-stable --cluster chordmaster-cluster --services chordmaster-service
```

#### Google Cloud Deployment
```bash
# Using Google Cloud Run

# 1. Build and push container
gcloud builds submit --tag gcr.io/<project-id>/chordmaster

# 2. Deploy to Cloud Run
gcloud run deploy chordmaster \
  --image gcr.io/<project-id>/chordmaster \
  --platform managed \
  --allow-unauthenticated \
  --port 8000 \
  --memory 2Gi \
  --cpu 2

# 3. Set environment variables
gcloud run services update chordmaster \
  --set-env-vars CHORDMASTER_CONFIG_PATH=/app/config,CHORDMASTER_LOG_LEVEL=INFO
```

#### Azure Deployment
```bash
# Using Azure Container Instances

# 1. Create resource group
az group create --name chordmaster-rg --location eastus

# 2. Create container instance
az container create \
  --resource-group chordmaster-rg \
  --name chordmaster \
  --image chordmaster:latest \
  --ports 8000 \
  --environment-variables CHORDMASTER_CONFIG_PATH=/app/config \
  --azure-file-volume-account-name chordmasterstorage \
  --azure-file-volume-account-key <key> \
  --azure-file-volume-share-name chordmaster-data \
  --azure-file-volume-mount-path /app/data
```

## Configuration Management

### Environment-Specific Configuration

#### Development Configuration
```json
{
  "environment": "development",
  "debug": true,
  "log_level": "DEBUG",
  "cors_origins": ["http://localhost:3000"],
  "database": {
    "persist_directory": "./dev_data/vectors"
  }
}
```

#### Production Configuration
```json
{
  "environment": "production",
  "debug": false,
  "log_level": "WARNING",
  "cors_origins": ["https://yourdomain.com"],
  "database": {
    "persist_directory": "/var/lib/chordmaster/vectors"
  },
  "security": {
    "rate_limiting": {
      "requests_per_minute": 100,
      "burst_limit": 20
    }
  }
}
```

### Configuration Deployment
```bash
# Secure configuration deployment

# 1. Encrypt sensitive configuration
ansible-vault encrypt config/production.json

# 2. Deploy to server
ansible-playbook deploy.yml --tags config

# 3. Decrypt on server
ansible-vault decrypt config/production.json --vault-password-file vault_pass.txt
```

## Monitoring and Logging

### Application Monitoring

#### Health Checks
```bash
# Health check endpoint
curl http://localhost:8000/health

# Expected response
{
  "status": "healthy",
  "version": "2.0.0",
  "database": "connected",
  "uptime": "1d 2h 30m"
}
```

#### Metrics Collection
```python
# Prometheus metrics (if integrated)
from prometheus_client import Counter, Histogram

generation_counter = Counter('chordmaster_generations_total', 'Total chord progressions generated')
generation_duration = Histogram('chordmaster_generation_duration_seconds', 'Generation duration')

@generation_duration.time()
def generate_progression():
    # Generation logic
    pass
```

### System Monitoring

#### Resource Monitoring
```bash
# CPU and memory usage
top -p $(pgrep -f chordmaster)

# Disk usage
df -h /var/lib/chordmaster

# Network connections
netstat -tlnp | grep :8000
```

#### Log Aggregation
```bash
# Centralized logging with ELK stack

# Filebeat configuration
filebeat.inputs:
- type: log
  paths:
    - /var/log/chordmaster/*.log
  fields:
    service: chordmaster
    environment: production

# Logstash processing
filter {
  if [service] == "chordmaster" {
    grok {
      match => { "message" => "%{TIMESTAMP_ISO8601:timestamp} - %{WORD:level} - %{GREEDYDATA:message}" }
    }
  }
}
```

## Security Hardening

### Network Security
```bash
# Firewall rules
sudo ufw allow from 10.0.0.0/8 to any port 8000
sudo ufw allow from 192.168.0.0/16 to any port 8000
sudo ufw deny from anywhere to any port 8000

# SSL/TLS configuration
sudo certbot --nginx -d yourdomain.com

# Rate limiting
sudo nginx -t
sudo nginx -s reload
```

### Access Control
```bash
# User authentication
sudo adduser chordmaster
sudo chown -R chordmaster:chordmaster /opt/chordmaster

# API authentication
export CHORDMASTER_API_KEY=your-secret-key
```

### Data Protection
```bash
# Database encryption at rest
# File system encryption
sudo apt install cryptsetup
sudo cryptsetup luksFormat /dev/sdb1

# Backup encryption
gpg --encrypt --recipient user@example.com backup.sql
```

## Performance Optimization

### Application Tuning

#### Database Optimization
```bash
# ChromaDB optimization
export CHROMADB_SERVER_HOST=0.0.0.0
export CHROMADB_SERVER_HTTP_PORT=8001
export CHROMADB_PERSIST_DIRECTORY=/var/lib/chordmaster/vectors

# Connection pooling
export CHORDMASTER_DB_POOL_SIZE=10
export CHORDMASTER_DB_MAX_OVERFLOW=20
```

#### Caching Configuration
```json
{
  "cache": {
    "type": "redis",
    "host": "localhost",
    "port": 6379,
    "ttl": 3600,
    "max_connections": 20
  }
}
```

### Infrastructure Optimization

#### Load Balancing
```nginx
# Nginx load balancer configuration
upstream chordmaster_backend {
    server app1:8000;
    server app2:8000;
    server app3:8000;
}

server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://chordmaster_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### CDN Configuration
```bash
# CloudFlare CDN setup
# 1. Add domain to CloudFlare
# 2. Update DNS records
# 3. Configure page rules for caching
# 4. Set up SSL/TLS encryption mode
```

## Backup and Recovery

### Backup Strategy

#### Automated Backups
```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/var/backups/chordmaster"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup application code
tar -czf $BACKUP_DIR/app_$TIMESTAMP.tar.gz /opt/chordmaster

# Backup database
tar -czf $BACKUP_DIR/db_$TIMESTAMP.tar.gz /var/lib/chordmaster/vectors

# Backup configuration
tar -czf $BACKUP_DIR/config_$TIMESTAMP.tar.gz /etc/chordmaster

# Cleanup old backups
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

# Upload to cloud storage
aws s3 sync $BACKUP_DIR s3://chordmaster-backups/
```

#### Database Backup
```bash
# ChromaDB backup
chordmaster database --database-path /var/lib/chordmaster/vectors --operation export --output-file /var/backups/db_backup.json

# Verify backup integrity
chordmaster database --operation validate --input-file /var/backups/db_backup.json
```

### Recovery Procedures

#### Application Recovery
```bash
# 1. Stop services
sudo systemctl stop chordmaster

# 2. Restore from backup
sudo cp /var/backups/app_latest.tar.gz /tmp/
sudo tar -xzf /tmp/app_latest.tar.gz -C /opt/chordmaster

# 3. Restore configuration
sudo cp /var/backups/config_latest.tar.gz /tmp/
sudo tar -xzf /tmp/config_latest.tar.gz -C /etc/chordmaster

# 4. Restart services
sudo systemctl start chordmaster
```

#### Database Recovery
```bash
# 1. Stop application
sudo systemctl stop chordmaster

# 2. Restore database
sudo cp /var/backups/db_latest.tar.gz /tmp/
sudo tar -xzf /tmp/db_latest.tar.gz -C /var/lib/chordmaster

# 3. Rebuild indexes
chordmaster database --database-path /var/lib/chordmaster/vectors --operation rebuild

# 4. Start application
sudo systemctl start chordmaster
```

## Scaling and High Availability

### Horizontal Scaling

#### Load Balancer Setup
```haproxy
# HAProxy configuration
frontend http_front
    bind *:80
    bind *:443 ssl crt /etc/ssl/certs/chordmaster.pem
    default_backend chordmaster_backend

backend chordmaster_backend
    balance roundrobin
    option httpchk GET /health
    server app1 192.168.1.10:8000 check
    server app2 192.168.1.11:8000 check
    server app3 192.168.1.12:8000 check
```

#### Auto-Scaling Rules
```bash
# AWS Auto Scaling Group
aws autoscaling create-auto-scaling-group \
  --auto-scaling-group-name chordmaster-asg \
  --launch-configuration-name chordmaster-lc \
  --min-size 2 \
  --max-size 10 \
  --desired-capacity 3 \
  --availability-zones us-east-1a us-east-1b

# Scaling policies
aws autoscaling put-scaling-policy \
  --auto-scaling-group-name chordmaster-asg \
  --policy-name scale-up \
  --adjustment-type ChangeInCapacity \
  --scaling-adjustment 1 \
  --cooldown 300

aws autoscaling put-scaling-policy \
  --auto-scaling-group-name chordmaster-asg \
  --policy-name scale-down \
  --adjustment-type ChangeInCapacity \
  --scaling-adjustment -1 \
  --cooldown 300
```

### Database Scaling

#### ChromaDB Clustering
```bash
# Multi-node ChromaDB setup
chromadb run --host 0.0.0.0 --port 8001 --settings settings.json

# Settings for clustering
{
  "is_persistent": true,
  "persist_directory": "/shared/storage/vectors",
  "anonymized_telemetry": false,
  "is_throttling_enabled": true
}
```

#### Read Replicas
```bash
# ChromaDB read replica configuration
chromadb run \
  --host 0.0.0.0 \
  --port 8002 \
  --read-only \
  --primary-host primary-db:8001 \
  --settings replica_settings.json
```

## Troubleshooting Deployment Issues

### Common Deployment Issues

#### Application Won't Start
```bash
# Check logs
sudo journalctl -u chordmaster -f

# Check process status
sudo systemctl status chordmaster

# Check port availability
netstat -tlnp | grep :8000

# Check environment variables
env | grep CHORDMASTER
```

#### Database Connection Issues
```bash
# Test database connectivity
chordmaster database --database-path /var/lib/chordmaster/vectors --operation info

# Check database permissions
ls -la /var/lib/chordmaster/vectors

# Check disk space
df -h /var/lib/chordmaster
```

#### Performance Issues
```bash
# Monitor system resources
htop

# Check application metrics
curl http://localhost:8000/metrics

# Profile application
python -m cProfile -s time chordmaster generate --key C --mode major --length 8

# Check database performance
chordmaster database --database-path /var/lib/chordmaster/vectors --operation stats
```

#### Network Issues
```bash
# Test network connectivity
curl -v http://localhost:8000/health

# Check firewall rules
sudo ufw status

# Test DNS resolution
nslookup yourdomain.com

# Check SSL certificates
openssl s_client -connect yourdomain.com:443 -servername yourdomain.com
```

### Debug Mode

#### Enable Debug Logging
```bash
# Set debug environment
export CHORDMASTER_LOG_LEVEL=DEBUG
export CHORDMASTER_DEBUG=true

# Restart service
sudo systemctl restart chordmaster
```

#### Debug Database
```bash
# Enable database debug mode
export CHROMADB_LOG_LEVEL=DEBUG

# Check database internals
chordmaster database --database-path /var/lib/chordmaster/vectors --operation debug
```

#### Memory Profiling
```bash
# Install memory profiler
pip install memory-profiler

# Run with memory profiling
mprof run chordmaster serve --host 0.0.0.0 --port 8000

# View memory usage
mprof plot
```

## Post-Deployment Tasks

### Verification Checklist
- [ ] Application starts successfully
- [ ] Health check endpoint responds
- [ ] Database is accessible and functional
- [ ] All configuration settings applied
- [ ] Security measures in place
- [ ] Monitoring and logging working
- [ ] Backup systems operational
- [ ] Performance meets requirements
- [ ] Documentation updated

### User Acceptance Testing
- [ ] Basic functionality tests pass
- [ ] Performance requirements met
- [ ] Security requirements satisfied
- [ ] Usability requirements met
- [ ] Compatibility requirements met

### Documentation Updates
- [ ] Deployment guide updated
- [ ] Configuration documentation updated
- [ ] Troubleshooting guide updated
- [ ] User manuals updated
- [ ] API documentation updated

### Training and Handover
- [ ] System administrators trained
- [ ] End users trained
- [ ] Support staff briefed
- [ ] Operations manual provided
- [ ] Emergency procedures documented

## Maintenance and Updates

### Regular Maintenance Tasks
- [ ] Monitor system performance
- [ ] Update security patches
- [ ] Backup critical data
- [ ] Review and rotate logs
- [ ] Test backup recovery
- [ ] Update documentation
- [ ] Train new staff

### Update Procedures
```bash
# 1. Plan update
# 2. Communicate downtime
# 3. Create backup
# 4. Deploy updates
# 5. Test functionality
# 6. Monitor performance
# 7. Rollback if necessary
# 8. Communicate completion
```

### Emergency Procedures
```bash
# 1. Identify issue
# 2. Assess impact
# 3. Implement workaround
# 4. Communicate status
# 5. Implement fix
# 6. Test solution
# 7. Monitor resolution
# 8. Document incident
```

This deployment guide provides comprehensive instructions for deploying ChordMaster in production environments. For specific deployment scenarios or troubleshooting, consult the [Troubleshooting Guide](../support/troubleshooting.md) and [Support Documentation](../support/).