# Runbook - Code Agent Operations

## Overview

This runbook provides operational procedures for deploying, monitoring, and maintaining the Code Agent system in production environments.

## Table of Contents

- [System Requirements](#system-requirements)
- [Deployment Procedures](#deployment-procedures)
- [Configuration Management](#configuration-management)
- [Monitoring & Alerting](#monitoring--alerting)
- [Backup & Recovery](#backup--recovery)
- [Troubleshooting](#troubleshooting)
- [Maintenance Procedures](#maintenance-procedures)
- [Emergency Response](#emergency-response)

## System Requirements

### Production Environment

#### Minimum Requirements
- **CPU**: 4 cores (8 vCPUs recommended)
- **Memory**: 8GB RAM (16GB recommended)
- **Storage**: 100GB SSD (500GB recommended)
- **Network**: 1Gbps bandwidth
- **OS**: Ubuntu 20.04 LTS or CentOS 8

#### Recommended Production Setup
- **Load Balancer**: NGINX or AWS ALB
- **Application Servers**: 3+ instances for HA
- **Database**: PostgreSQL 14+ with read replicas
- **Cache**: Redis Cluster (3+ nodes)
- **Vector Store**: ChromaDB with persistent storage
- **Container Orchestration**: Kubernetes 1.24+

### Development Environment
- **CPU**: 2 cores minimum
- **Memory**: 4GB RAM minimum
- **Storage**: 50GB available space
- **Docker**: 20.10+ with Docker Compose

## Deployment Procedures

### Initial Setup

#### 1. Infrastructure Provisioning
```bash
# Using Terraform (example)
cd infrastructure/
terraform init
terraform plan -var-file="production.tfvars"
terraform apply
```

#### 2. Application Deployment
```bash
# Build and push images
docker build -t codeagent:latest .
docker tag codeagent:latest registry.company.com/codeagent:v1.0.0
docker push registry.company.com/codeagent:v1.0.0

# Deploy with Kubernetes
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

#### 3. Database Setup
```bash
# Run migrations
kubectl exec -it deployment/codeagent -- python manage.py migrate

# Create admin user
kubectl exec -it deployment/codeagent -- python manage.py createsuperuser

# Load initial data
kubectl exec -it deployment/codeagent -- python manage.py loaddata fixtures/initial_data.json
```

### Standard Deployment Process

#### Pre-deployment Checklist
- [ ] All tests pass in CI/CD pipeline
- [ ] Security scans completed
- [ ] Database migrations tested
- [ ] Rollback plan prepared
- [ ] Monitoring alerts configured
- [ ] Team notified of deployment window

#### Rolling Deployment
```bash
# 1. Deploy to staging
kubectl set image deployment/codeagent-staging codeagent=codeagent:v1.1.0

# 2. Run smoke tests
./scripts/smoke-tests.sh staging

# 3. Deploy to production (rolling update)
kubectl set image deployment/codeagent-prod codeagent=codeagent:v1.1.0

# 4. Monitor rollout
kubectl rollout status deployment/codeagent-prod --timeout=300s

# 5. Verify health
./scripts/health-check.sh production
```

#### Blue-Green Deployment
```bash
# 1. Deploy to green environment
kubectl apply -f k8s/deployment-green.yaml

# 2. Test green environment
./scripts/integration-tests.sh green

# 3. Switch traffic to green
kubectl patch service codeagent -p '{"spec":{"selector":{"version":"green"}}}'

# 4. Monitor and verify
./scripts/monitor-switch.sh

# 5. Cleanup blue environment (after verification)
kubectl delete deployment codeagent-blue
```

### Rollback Procedures

#### Quick Rollback
```bash
# Rollback to previous version
kubectl rollout undo deployment/codeagent-prod

# Verify rollback
kubectl rollout status deployment/codeagent-prod
./scripts/health-check.sh production
```

#### Database Rollback
```bash
# Rollback database migrations (if needed)
kubectl exec -it deployment/codeagent -- python manage.py migrate app_name 0042

# Restore from backup (if needed)
./scripts/restore-database.sh backup-timestamp
```

## Configuration Management

### Environment Variables

#### Required Configuration
```bash
# Application
export NODE_ENV=production
export PORT=3000
export API_VERSION=v1

# Database
export DATABASE_URL=postgresql://user:pass@host:5432/codeagent
export REDIS_URL=redis://user:pass@host:6379/0

# External Services
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=ant-...

# Security
export JWT_SECRET=your-jwt-secret
export API_KEY_ENCRYPTION_SECRET=your-encryption-secret

# Monitoring
export DATADOG_API_KEY=your-datadog-key
export SENTRY_DSN=https://...@sentry.io/...
```

#### Configuration Files
```yaml
# config/production.yaml
database:
  host: prod-db.company.com
  port: 5432
  name: codeagent_prod
  ssl: true
  pool_size: 20

cache:
  type: redis
  cluster:
    - redis-1.company.com:6379
    - redis-2.company.com:6379
    - redis-3.company.com:6379

monitoring:
  metrics_port: 9090
  health_check_path: /health
  log_level: info
```

### Secrets Management
```bash
# Using Kubernetes secrets
kubectl create secret generic codeagent-secrets \
  --from-literal=database-password=secure-password \
  --from-literal=jwt-secret=jwt-secret-key \
  --from-literal=openai-api-key=sk-...

# Using external secret management
# AWS Secrets Manager, Azure Key Vault, etc.
```

## Monitoring & Alerting

### Health Checks

#### Application Health
```bash
# Basic health check
curl -f http://localhost:3000/health

# Detailed health check
curl http://localhost:3000/health/detailed
```

**Health Check Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "services": {
    "database": "healthy",
    "redis": "healthy",
    "vector_store": "healthy",
    "external_apis": "healthy"
  },
  "metrics": {
    "memory_usage": "65%",
    "cpu_usage": "23%",
    "active_connections": 45
  }
}
```

### Metrics & Monitoring

#### Key Metrics to Monitor

**Application Metrics:**
- Request rate (requests/second)
- Response time (p95, p99)
- Error rate (4xx, 5xx responses)
- Active connections
- Queue length

**System Metrics:**
- CPU utilization
- Memory usage
- Disk I/O
- Network traffic
- Container restarts

**Business Metrics:**
- API usage by endpoint
- User requests per hour
- Code analysis requests
- Generation success rate

#### Monitoring Stack
```yaml
# Prometheus configuration
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'codeagent'
    static_configs:
      - targets: ['codeagent:9090']
    metrics_path: '/metrics'
    scrape_interval: 10s
```

#### Alert Rules
```yaml
# alerts.yaml
groups:
  - name: codeagent
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          
      - alert: HighResponseTime
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High response time detected"
          
      - alert: DatabaseDown
        expr: up{job="postgresql"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Database is down"
```

### Logging

#### Log Configuration
```yaml
# logging.yaml
version: 1
formatters:
  structured:
    format: '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s", "module": "%(name)s"}'
    
handlers:
  console:
    class: logging.StreamHandler
    formatter: structured
    level: INFO
    
  file:
    class: logging.handlers.RotatingFileHandler
    filename: /var/log/codeagent/app.log
    maxBytes: 100000000
    backupCount: 10
    formatter: structured
    level: INFO

loggers:
  codeagent:
    level: INFO
    handlers: [console, file]
    propagate: false
```

#### Log Analysis Queries
```bash
# Find errors in last hour
grep "ERROR" /var/log/codeagent/app.log | tail -100

# Monitor API response times
jq 'select(.response_time > 1000)' /var/log/codeagent/app.log

# Count requests by endpoint
jq -r '.endpoint' /var/log/codeagent/app.log | sort | uniq -c | sort -nr
```

## Backup & Recovery

### Database Backups

#### Automated Backups
```bash
#!/bin/bash
# backup-database.sh
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="codeagent_backup_${TIMESTAMP}.sql"

pg_dump -h $DB_HOST -U $DB_USER -d codeagent_prod > /backups/${BACKUP_FILE}
gzip /backups/${BACKUP_FILE}

# Upload to S3
aws s3 cp /backups/${BACKUP_FILE}.gz s3://codeagent-backups/database/

# Cleanup old backups (keep last 30 days)
find /backups -name "codeagent_backup_*.sql.gz" -mtime +30 -delete
```

#### Backup Schedule
```bash
# Crontab entry
0 2 * * * /scripts/backup-database.sh
0 14 * * 0 /scripts/backup-full-system.sh  # Weekly full backup
```

### Recovery Procedures

#### Database Recovery
```bash
# 1. Stop application
kubectl scale deployment codeagent-prod --replicas=0

# 2. Restore database
gunzip -c backup_file.sql.gz | psql -h $DB_HOST -U $DB_USER -d codeagent_prod

# 3. Verify data integrity
psql -h $DB_HOST -U $DB_USER -d codeagent_prod -c "SELECT COUNT(*) FROM users;"

# 4. Restart application
kubectl scale deployment codeagent-prod --replicas=3
```

#### Vector Store Recovery
```bash
# Backup vector store data
kubectl exec -it deployment/chromadb -- chromadb-backup /data/backup/

# Restore vector store
kubectl exec -it deployment/chromadb -- chromadb-restore /data/backup/latest/
```

## Troubleshooting

### Common Issues

#### High Memory Usage
```bash
# Check memory usage
kubectl top pods -l app=codeagent

# Analyze memory leaks
kubectl exec -it deployment/codeagent -- python -m memory_profiler main.py

# Increase memory limits if needed
kubectl patch deployment codeagent -p '{"spec":{"template":{"spec":{"containers":[{"name":"codeagent","resources":{"limits":{"memory":"4Gi"}}}]}}}}'
```

#### Database Connection Issues
```bash
# Check database connectivity
kubectl exec -it deployment/codeagent -- pg_isready -h $DB_HOST -p 5432

# Check connection pool
kubectl exec -it deployment/codeagent -- psql -h $DB_HOST -U $DB_USER -c "SELECT * FROM pg_stat_activity;"

# Restart database connections
kubectl rollout restart deployment/codeagent
```

#### External API Rate Limits
```bash
# Check API usage
kubectl logs deployment/codeagent | grep "rate_limit"

# Implement circuit breaker
# Update configuration to enable backoff
kubectl patch configmap codeagent-config -p '{"data":{"circuit_breaker_enabled":"true"}}'
```

### Performance Issues

#### Slow Response Times
1. **Check resource utilization**
   ```bash
   kubectl top pods
   kubectl top nodes
   ```

2. **Analyze slow queries**
   ```sql
   SELECT query, mean_time, calls 
   FROM pg_stat_statements 
   ORDER BY mean_time DESC 
   LIMIT 10;
   ```

3. **Enable query optimization**
   ```bash
   # Update database configuration
   kubectl exec -it deployment/postgresql -- psql -c "ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';"
   ```

4. **Scale horizontally**
   ```bash
   kubectl scale deployment codeagent-prod --replicas=5
   ```

### Debugging Steps

#### Application Debugging
```bash
# Enable debug logging
kubectl patch deployment codeagent -p '{"spec":{"template":{"spec":{"containers":[{"name":"codeagent","env":[{"name":"LOG_LEVEL","value":"DEBUG"}]}]}}}}'

# Get detailed logs
kubectl logs -f deployment/codeagent --tail=100

# Execute commands in container
kubectl exec -it deployment/codeagent -- /bin/bash
```

#### Network Debugging
```bash
# Test connectivity between services
kubectl exec -it deployment/codeagent -- nc -zv postgresql 5432
kubectl exec -it deployment/codeagent -- nc -zv redis 6379

# Check DNS resolution
kubectl exec -it deployment/codeagent -- nslookup postgresql.default.svc.cluster.local
```

## Maintenance Procedures

### Regular Maintenance

#### Weekly Tasks
- Review system metrics and alerts
- Check backup integrity
- Update security patches
- Clean up old logs and temporary files
- Review and optimize database queries

#### Monthly Tasks
- Update dependencies and base images
- Review and update monitoring dashboards
- Capacity planning review
- Security audit and vulnerability assessment
- Performance optimization review

#### Quarterly Tasks
- Disaster recovery testing
- Infrastructure cost optimization
- Documentation updates
- Team training and knowledge sharing

### System Updates

#### OS Updates
```bash
# Update base images
docker pull ubuntu:20.04
docker build -t codeagent:v1.1.1 .

# Rolling update
kubectl set image deployment/codeagent codeagent=codeagent:v1.1.1
```

#### Dependency Updates
```bash
# Update Node.js dependencies
npm update
npm audit fix

# Update Python dependencies
pip-review --local --auto

# Rebuild and test
docker build -t codeagent:test .
./scripts/run-tests.sh
```

### Database Maintenance

#### Regular Maintenance
```bash
# Analyze and vacuum tables
kubectl exec -it deployment/postgresql -- psql -c "ANALYZE; VACUUM;"

# Reindex if needed
kubectl exec -it deployment/postgresql -- psql -c "REINDEX DATABASE codeagent_prod;"

# Update statistics
kubectl exec -it deployment/postgresql -- psql -c "SELECT pg_stat_reset();"
```

## Emergency Response

### Incident Response Plan

#### Severity Levels

**Critical (P1)**: Complete service outage
- Response time: 15 minutes
- Escalation: Immediately to on-call engineer
- Communication: Status page update within 30 minutes

**High (P2)**: Partial service degradation
- Response time: 1 hour
- Escalation: During business hours
- Communication: Internal notification

**Medium (P3)**: Minor issues
- Response time: 24 hours
- Escalation: Next business day
- Communication: Internal ticket

#### Emergency Contacts
```
Primary On-call: +1-555-0101
Secondary On-call: +1-555-0102
Engineering Manager: +1-555-0103
CTO: +1-555-0104

Slack: #incidents
Email: oncall@company.com
```

### Disaster Recovery

#### Complete System Failure
1. **Assess Impact**
   - Determine scope of failure
   - Estimate recovery time
   - Communicate with stakeholders

2. **Emergency Restoration**
   ```bash
   # Restore from backup
   ./scripts/emergency-restore.sh
   
   # Verify system integrity
   ./scripts/verify-system.sh
   
   # Gradual traffic restoration
   ./scripts/gradual-restore-traffic.sh
   ```

3. **Post-Incident**
   - Document lessons learned
   - Update procedures
   - Conduct post-mortem meeting

## Appendices

### Useful Commands
```bash
# Quick health check
curl -f http://localhost:3000/health

# Tail all logs
kubectl logs -f deployment/codeagent --all-containers=true

# Database connection count
kubectl exec -it deployment/postgresql -- psql -c "SELECT count(*) FROM pg_stat_activity;"

# Redis memory usage
kubectl exec -it deployment/redis -- redis-cli INFO memory

# Container resource usage
kubectl top pods --containers=true
```

### Configuration Files
- Production config: `/config/production.yaml`
- Logging config: `/config/logging.yaml`
- Monitoring config: `/config/monitoring.yaml`

### External Resources
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [PostgreSQL Monitoring](https://www.postgresql.org/docs/current/monitoring.html)
- [Redis Operations](https://redis.io/documentation)
- [Prometheus Best Practices](https://prometheus.io/docs/practices/naming/)

---

**Document Version**: 1.0  
**Last Updated**: 2024-01-01  
**Next Review**: 2024-04-01