# Docker Setup Guide for Universal Database MCP Server

This guide provides comprehensive instructions for building and running the Universal Database MCP Server using Docker.

## 🐳 Quick Start

### One-Command Setup
```bash
# Clone, build, and start everything
git clone <your-repo-url>
cd "DB MCP"
docker-compose up --build
```

### Access Points
Once running, access:
- **Frontend UI**: http://localhost:8001
- **API Documentation**: http://localhost:8002/docs
- **Database Admin**: http://localhost:8080 (Adminer)
- **PostgreSQL**: localhost:5432 (testuser/testpass)
- **MySQL**: localhost:3306 (testuser/testpass)

## 📋 Prerequisites

- Docker Engine 20.0+
- Docker Compose 2.0+
- 4GB+ available RAM
- Ports 8001, 8002, 8080, 3306, 5432 available

## 🔧 Detailed Setup

### 1. Build the Image
```bash
# Build the Universal DB MCP Server image
docker build -t universal-db-mcp .

# Or build with docker-compose
docker-compose build
```

### 2. Run Individual Components

#### Backend Only
```bash
docker run -p 8002:8002 universal-db-mcp
```

#### Full Stack with Databases
```bash
docker-compose up -d
```

### 3. Check Status
```bash
# View running containers
docker-compose ps

# View logs
docker-compose logs -f db-mcp-server

# Check health
docker-compose exec db-mcp-server curl http://localhost:8002/docs
```

## 🗄️ Database Configuration

### Pre-configured Test Databases

The docker-compose setup includes:

#### PostgreSQL
- **Host**: postgres (internal) / localhost:5432 (external)
- **Database**: testdb
- **User**: testuser
- **Password**: testpass
- **Connection String**: `postgresql://testuser:testpass@postgres:5432/testdb`

#### MySQL
- **Host**: mysql (internal) / localhost:3306 (external)
- **Database**: testdb
- **User**: testuser
- **Password**: testpass
- **Root Password**: rootpass
- **Connection String**: `mysql://testuser:testuser@mysql:3306/testdb`

### Sample Data

Both databases are initialized with sample tables:
- `users` - User information with profiles
- `products` - Product catalog with pricing
- `orders` - Order transactions and history
- Views: `active_users`, `order_summary`

## 🔍 Testing the Setup

### 1. Health Check
```bash
# Check if all services are healthy
docker-compose ps

# Test API endpoint
curl http://localhost:8002/docs
```

### 2. Database Connectivity
```bash
# Test PostgreSQL connection
docker-compose exec postgres psql -U testuser -d testdb -c "SELECT COUNT(*) FROM users;"

# Test MySQL connection
docker-compose exec mysql mysql -u testuser -ptestpass testdb -e "SELECT COUNT(*) FROM users;"
```

### 3. Frontend Access
Open browser to http://localhost:8001 and test:
- Connection to PostgreSQL: `postgresql://testuser:testpass@postgres:5432/testdb`
- Connection to MySQL: `mysql://testuser:testpass@mysql:3306/testdb`
- Sample query: `SELECT * FROM users LIMIT 5;`

## 🛠️ Development Mode

### With Volume Mounts
```bash
# Start with live code reloading
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

### Custom Environment
```bash
# Use custom environment variables
cp .env.example .env
# Edit .env with your settings
docker-compose --env-file .env up
```

## 🔧 Troubleshooting

### Common Issues

#### Port Conflicts
```bash
# Check what's using ports
netstat -tulpn | grep -E ':(8001|8002|8080|3306|5432)'

# Stop conflicting services
sudo systemctl stop postgresql mysql
```

#### Permission Issues
```bash
# Fix file permissions
sudo chown -R $USER:$USER .
chmod +x start.sh
```

#### Database Connection Failures
```bash
# Check database health
docker-compose exec postgres pg_isready -U testuser
docker-compose exec mysql mysqladmin ping -u testuser -ptestpass

# View database logs
docker-compose logs postgres
docker-compose logs mysql
```

#### Container Won't Start
```bash
# Check logs
docker-compose logs db-mcp-server

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

### Performance Optimization

#### Resource Limits
```yaml
# Add to docker-compose.yml services
deploy:
  resources:
    limits:
      memory: 512M
      cpus: '0.5'
```

#### Database Tuning
```bash
# PostgreSQL optimization
echo "shared_preload_libraries = 'pg_stat_statements'" >> postgresql.conf

# MySQL optimization  
echo "innodb_buffer_pool_size = 256M" >> my.cnf
```

## 🚀 Production Deployment

### Security Considerations
```bash
# Use secrets for passwords
docker secret create db_password password.txt

# Run as non-root user (already configured)
# Use read-only volumes where possible
# Enable container security scanning
```

### Scaling
```bash
# Scale MCP server instances
docker-compose up --scale db-mcp-server=3

# Use load balancer (nginx/traefik)
# Implement connection pooling
```

### Monitoring
```bash
# Add health checks
# Implement logging aggregation
# Use container orchestration (Kubernetes/Docker Swarm)
```

## 📝 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| LOG_LEVEL | INFO | Logging level |
| PYTHONPATH | /app | Python module path |
| DATABASE_URL_POSTGRES | (auto-set) | PostgreSQL connection |
| DATABASE_URL_MYSQL | (auto-set) | MySQL connection |

## 🤝 Contributing to Docker Setup

When adding new features:
1. Update Dockerfile if new dependencies needed
2. Add environment variables to docker-compose.yml
3. Update health checks
4. Test with `docker-compose build --no-cache`
5. Update this documentation

## 📞 Support

For Docker-specific issues:
- Check container logs: `docker-compose logs`
- Verify health status: `docker-compose ps`
- Test connectivity: `docker-compose exec service_name command`
- Review resource usage: `docker stats`