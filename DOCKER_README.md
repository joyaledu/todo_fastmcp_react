# Docker Deployment Guide

This guide explains how to deploy the Todo App using Docker Compose with PostgreSQL.

## 🏗️ Architecture

The application consists of three main components:

- **PostgreSQL Database**: Persistent data storage
- **FastAPI Backend**: REST API with JWT authentication
- **React Frontend**: Modern web interface served by Nginx

## 📋 Prerequisites

- Docker and Docker Compose installed
- At least 2GB of available RAM
- Ports 80, 8000, and 5432 available

## 🚀 Quick Start

### 1. Clone and Navigate
```bash
cd /path/to/your/project
```

### 2. Deploy with Script
```bash
./deploy.sh
```

### 3. Or Deploy Manually
```bash
# Build and start all services
docker-compose up --build -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

## 🌐 Access Points

Once deployed, you can access:

- **Frontend**: http://localhost
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432

## 📁 File Structure

```
fastapi_react/
├── docker-compose.yml          # Main orchestration file
├── deploy.sh                   # Deployment script
├── init.sql                    # Database initialization
├── backend/
│   ├── Dockerfile              # Backend container
│   ├── .dockerignore           # Backend exclusions
│   ├── database_models.py      # SQLAlchemy models
│   ├── database_config.py      # Database configuration
│   ├── database_service.py     # Database operations
│   └── requirements.txt        # Python dependencies
└── frontend/
    ├── Dockerfile              # Frontend container
    ├── .dockerignore           # Frontend exclusions
    └── nginx.conf              # Nginx configuration
```

## 🔧 Configuration

### Environment Variables

**Backend (.env or docker-compose.yml):**
```env
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/tododb
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

**Frontend (.env or docker-compose.yml):**
```env
REACT_APP_API_URL=http://localhost:8000
```

### Database Configuration

**PostgreSQL:**
- Database: `tododb`
- User: `postgres`
- Password: `postgres`
- Port: `5432`

## 🛠️ Management Commands

### View Services
```bash
docker-compose ps
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Rebuild Services
```bash
docker-compose up --build -d
```

### Access Database
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U postgres -d tododb

# Or use external client
psql -h localhost -p 5432 -U postgres -d tododb
```

## 🔍 Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Check what's using the port
   lsof -i :80
   lsof -i :8000
   lsof -i :5432
   
   # Stop conflicting services
   sudo systemctl stop nginx  # if using port 80
   ```

2. **Database Connection Issues**
   ```bash
   # Check if PostgreSQL is running
   docker-compose logs postgres
   
   # Restart database
   docker-compose restart postgres
   ```

3. **Backend Not Starting**
   ```bash
   # Check backend logs
   docker-compose logs backend
   
   # Check if database is ready
   docker-compose exec postgres pg_isready -U postgres
   ```

4. **Frontend Build Issues**
   ```bash
   # Rebuild frontend
   docker-compose build --no-cache frontend
   docker-compose up -d frontend
   ```

### Health Checks

```bash
# Check all services
curl http://localhost/health
curl http://localhost:8000/health

# Check database
docker-compose exec postgres pg_isready -U postgres
```

## 🔒 Security Considerations

### Production Deployment

1. **Change Default Passwords**
   ```yaml
   # In docker-compose.yml
   environment:
     POSTGRES_PASSWORD: your-secure-password
   ```

2. **Use Environment Variables**
   ```bash
   # Create .env file
   SECRET_KEY=your-very-secure-secret-key
   POSTGRES_PASSWORD=your-secure-password
   ```

3. **Enable SSL/TLS**
   - Configure Nginx with SSL certificates
   - Use HTTPS for all communications

4. **Network Security**
   - Use Docker networks for service isolation
   - Configure firewall rules
   - Limit database access

### Environment Variables

Create a `.env` file in the project root:

```env
# Database
POSTGRES_PASSWORD=your-secure-password
DATABASE_URL=postgresql://postgres:your-secure-password@postgres:5432/tododb

# Backend
SECRET_KEY=your-very-secure-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Frontend
REACT_APP_API_URL=http://localhost:8000
```

## 📊 Monitoring

### Resource Usage
```bash
# Check container resource usage
docker stats

# Check disk usage
docker system df
```

### Logs Analysis
```bash
# Search for errors
docker-compose logs | grep ERROR

# Search for specific patterns
docker-compose logs backend | grep "database"
```

## 🧹 Cleanup

### Remove Everything
```bash
# Stop and remove containers, networks, volumes
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Clean up unused resources
docker system prune -a
```

### Backup Database
```bash
# Create backup
docker-compose exec postgres pg_dump -U postgres tododb > backup.sql

# Restore backup
docker-compose exec -T postgres psql -U postgres tododb < backup.sql
```

## 🚀 Production Deployment

For production deployment, consider:

1. **Use a reverse proxy** (Nginx, Traefik)
2. **Enable SSL/TLS** certificates
3. **Set up monitoring** (Prometheus, Grafana)
4. **Configure backups** for the database
5. **Use secrets management** for sensitive data
6. **Set up CI/CD** pipelines
7. **Configure logging** aggregation
8. **Set up health checks** and auto-restart

## 📞 Support

If you encounter issues:

1. Check the logs: `docker-compose logs -f`
2. Verify all services are running: `docker-compose ps`
3. Check resource usage: `docker stats`
4. Review this troubleshooting guide
5. Check the main README.md for application-specific issues 