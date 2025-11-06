# Universal Database MCP Server

A comprehensive Model Context Protocol (MCP) server that provides a unified interface for connecting to and querying multiple database types including PostgreSQL, MySQL, SQLite, and more. Now enhanced with FastAPI for improved documentation and HTTP API access.

## 🚀 Features

### Multi-Database Support
- **PostgreSQL**: Full support with asyncpg
- **MySQL**: Complete compatibility with aiomysql  
- **SQLite**: Lightweight database support with aiosqlite
- **Extensible**: Easy to add support for more database types

### Connection Management
- **Connect Tool**: Register database connections and get secure connection IDs
- **Disconnect Tool**: Explicitly close database connections
- **Connection Pooling**: Efficient connection management with database-specific pooling

### Query Tools
- **db_query**: Execute read-only SQL queries using connection ID
- **db_explain**: Get database-specific execution plans

### Schema Discovery Resources
- List schemas with database-specific information
- List tables with metadata
- Get column details with data types
- Database-agnostic resource URLs

### Data Access Resources
- Sample table data (with limits)
- Get table row counts
- Database-specific optimizations

### FastAPI Integration
- **Interactive API Documentation**: Swagger UI at `/docs` endpoint
- **Alternative Documentation**: ReDoc interface at `/redoc` endpoint
- **OpenAPI Specification**: Machine-readable API spec at `/openapi.json`
- **HTTP REST API**: Direct HTTP access to MCP tools and resources
- **Pydantic Models**: Type-safe request/response validation
- **CORS Support**: Cross-origin requests enabled for web frontends

### Modern Web Frontend
- **Dark Theme UI**: Beautiful glassmorphism design with gradient backgrounds
- **Dynamic Effects**: Hover animations, particle effects, and smooth transitions
- **Database Format Guide**: Visual reference for connection string formats
- **Real-time Testing**: Interactive SQL query execution with syntax highlighting
- **Responsive Design**: Mobile-friendly interface with CSS Grid layouts
- **Connection Management**: Visual database connection status and management

## 📋 Prerequisites

- Python 3.11+
- Database servers (PostgreSQL, MySQL, SQLite, etc.)

## 🐳 Quick Start with Docker (Recommended)

```bash
# Clone and start everything with one command
git clone <your-repo-url>
cd "DB MCP"
docker-compose up --build
```

This starts:
- **Universal DB MCP Server**: Backend API on port 8002, Frontend UI on port 8001
- **PostgreSQL test database**: port 5432 with sample data
- **MySQL test database**: port 3306 with sample data  
- **Adminer database admin**: port 8080 for database management

### Docker Access Points
- **Frontend UI**: http://localhost:8001 (Modern dark-themed interface)
- **API Documentation**: http://localhost:8002/docs (Swagger UI)
- **Database Admin**: http://localhost:8080 (Adminer interface)

### Pre-configured Test Connections
- **PostgreSQL**: `postgresql://testuser:testpass@localhost:5432/testdb`
- **MySQL**: `mysql://testuser:testpass@localhost:3306/testdb`

> 📖 **Detailed Docker Guide**: See [DOCKER.md](DOCKER.md) for comprehensive Docker setup, troubleshooting, and production deployment instructions.

## 🔧 Manual Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server (will start on http://127.0.0.1:8002)
python -m server.app

# Alternative: Use VS Code task (if available)
# Run task: "Start Universal DB MCP Server"
```

### Server Endpoints

Once the server is running, you can access:

- **Main Server**: `http://127.0.0.1:8002` (MCP SSE endpoint)
- **API Documentation**: `http://127.0.0.1:8002/docs` (Swagger UI)
- **Alternative Docs**: `http://127.0.0.1:8002/redoc` (ReDoc)
- **OpenAPI Spec**: `http://127.0.0.1:8002/openapi.json`
- **Web Frontend**: `http://127.0.0.1:8001` (when running frontend server)

> **Note**: The server runs on port 8002 by default. You can modify the port in `server/app.py` if needed.

## 💡 Usage

### Connection Examples

The server automatically detects database type from connection strings:

```python
# PostgreSQL
postgresql://user:password@localhost:5432/database

# MySQL  
mysql://user:password@localhost:3306/database

# SQLite
sqlite:///path/to/database.db
```

### Testing the Server

#### Method 1: Using the Web Frontend (Recommended)
```bash
# Terminal 1: Start the backend server
python -m server.app

# Terminal 2: Start the frontend server
cd frontend
python serve.py
```

The frontend will automatically open at `http://127.0.0.1:8001` with a beautiful dark-themed interface.

#### Method 2: Using FastAPI Documentation
```bash
# Start the server
python -m server.app

# Open browser to http://127.0.0.1:8002/docs
# Test API endpoints directly through Swagger UI
```

#### Method 3: Using Command Line Tests
```bash
# Start the server first
python -m server.app

# In another terminal, run the simple test
python example-clients/simple_test.py

# Run comprehensive integration test
python example-clients/integration_test.py
```

### Environment Variables

The project integrates with external services via environment variables:

```bash
# SambaNova API integration
SAMBANOVA_API_KEY=8376e688-8a55-4e0c-9416-95219322ec7c

# Database connection
DATABASE_URL5=postgresql://postgres:NewPassword@localhost:5111/postgres

# MCP Server URL
PG_MCP_URL=http://localhost:8002/sse
```

### API Usage Examples

#### Using FastAPI HTTP Endpoints

```bash
# Connect to a database
curl -X POST "http://127.0.0.1:8002/connect" \
  -H "Content-Type: application/json" \
  -d '{"connection_string": "postgresql://user:pass@localhost:5432/db"}'

# Execute a query (replace {connection_id} with actual ID)
curl -X POST "http://127.0.0.1:8002/query" \
  -H "Content-Type: application/json" \
  -d '{"connection_id": "conn_123", "query": "SELECT * FROM users LIMIT 5"}'
```

#### Using Python Requests

```python
import requests

# Connect to database
response = requests.post(
    "http://127.0.0.1:8002/connect",
    json={"connection_string": "sqlite:///example.db"}
)
connection_id = response.json()["connection_id"]

# Execute query
response = requests.post(
    "http://127.0.0.1:8002/query",
    json={
        "connection_id": connection_id,
        "query": "SELECT name, email FROM users WHERE active = 1"
    }
)
results = response.json()
```

### For AI Agents

Example prompt for use with AI agents:

```
Use the Universal Database MCP server to analyze databases.

Available tools:
- connect: Register a database connection string and get connection ID
- disconnect: Close a database connection  
- db_query: Execute SQL queries using connection ID
- db_explain: Get query execution plans (database-specific)

Resource URLs (replace {conn_id}, {schema}, {table} with actual values):
- `dbmcp://{conn_id}/` - Database overview
- `dbmcp://{conn_id}/schemas` - List all schemas  
- `dbmcp://{conn_id}/schemas/{schema}/tables` - List tables in schema
- `dbmcp://{conn_id}/schemas/{schema}/tables/{table}/columns` - List columns
- `dbmcp://{conn_id}/schemas/{schema}/tables/{table}/sample` - Sample data
- `dbmcp://{conn_id}/schemas/{schema}/tables/{table}/count` - Row count

HTTP API Endpoints:
- POST /connect - Register database connection
- POST /query - Execute SQL queries
- GET /docs - Interactive API documentation
```

## 🏗️ Architecture

### Core Components

- **FastAPI**: Modern web framework with automatic OpenAPI documentation
- **FastMCP**: Model Context Protocol server framework  
- **Database Adapters**: Abstraction layer for different database types
- **Connection Manager**: Handles multiple concurrent database connections
- **Resource Handlers**: Provide schema and data discovery endpoints
- **Query Tools**: Execute queries with database-specific optimizations
- **Web Frontend**: Modern dark-themed UI with dynamic effects

### Database Adapters

Each database type has a specialized adapter:

```python
class DatabaseAdapter(ABC):
    @abstractmethod
    async def connect(self, connection_string: str)
    
    @abstractmethod  
    async def execute_query(self, query: str, params=None)
    
    @abstractmethod
    async def close(self)
    
    @abstractmethod
    def get_dialect(self) -> str
```

### Supported Databases

| Database | Adapter | Driver | Features |
|----------|---------|---------|----------|
| PostgreSQL | PostgreSQLAdapter | asyncpg | Full schema discovery, JSON EXPLAIN |
| MySQL | MySQLAdapter | aiomysql | Schema discovery, JSON EXPLAIN |  
| SQLite | SQLiteAdapter | aiosqlite | Basic schema discovery, PRAGMA support |

## 🔒 Security

- Read-only query execution by default
- Connection strings never exposed in URLs (only opaque connection IDs)
- Database credentials sent only once during connection registration
- Automatic connection cleanup on server shutdown

## 🛠️ Development

### Adding New Database Support

1. Create a new adapter class inheriting from `DatabaseAdapter`
2. Implement the required abstract methods
3. Add detection logic in `DatabaseManager._detect_database_type()`
4. Add adapter creation in `DatabaseManager._create_adapter()`
5. Update schema queries in `get_schema_queries()` if needed

### Project Structure

```
server/
├── app.py              # FastAPI application with MCP integration
├── config.py           # MCP server configuration  
├── connections.py      # Database connection management
├── resources/          # MCP resource handlers
│   ├── schema.py       # Schema discovery resources
│   └── data.py         # Data access resources
├── tools/              # Database operation tools
│   ├── connection.py   # Connection management tools
│   └── query.py        # Query execution tools
└── extensions/         # Future: YAML extension descriptions

frontend/               # Modern web interface
├── index.html          # Dark-themed UI with dynamic effects
└── serve.py           # Frontend development server

example-clients/        # Example client implementations
├── simple_test.py      # Basic MCP functionality test
├── integration_test.py # Comprehensive testing
└── test_client.py      # HTTP API testing

docker-compose.yml      # Multi-database test environment
Dockerfile              # Container definition  
requirements.txt        # Python dependencies (FastAPI, Pydantic, etc.)
README.md              # This comprehensive guide
```

## 🚀 Quick Start Guide

### For Windows Users

1. **Clone the repository**
   ```powershell
   git clone <your-repo-url>
   cd "DB MCP"
   ```

2. **Install Python dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Start the backend server**
   ```powershell
   python -m server.app
   ```

4. **Start the frontend (new terminal)**
   ```powershell
   cd frontend
   python serve.py
   ```

5. **Access the application**
   - Web Interface: `http://127.0.0.1:8001`
   - API Documentation: `http://127.0.0.1:8002/docs`

### For Linux/Mac Users

```bash
# Clone and setup
git clone <your-repo-url>
cd "DB MCP"
pip install -r requirements.txt

# Terminal 1: Backend
python -m server.app

# Terminal 2: Frontend  
cd frontend && python serve.py
```

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- Additional database adapters (SQL Server, Oracle, MongoDB, etc.)
- Enhanced schema introspection and query optimization
- Advanced frontend features (query builder, data visualization)
- Performance monitoring and connection pooling improvements
- Database-specific extension contexts and custom functions

## � Troubleshooting

### Common Issues

#### Port Already in Use
```powershell
# Windows: Find and kill process using port 8002
netstat -ano | findstr :8002
taskkill /PID <process_id> /F

# Linux/Mac: Find and kill process
lsof -ti:8002 | xargs kill -9
```

#### Module Import Errors
```bash
# Ensure you're in the project root directory
cd "DB MCP"

# Install missing dependencies
pip install -r requirements.txt

# Check Python version (requires 3.11+)
python --version
```

#### Database Connection Issues
- Verify database server is running
- Check connection string format in the frontend guide
- Ensure database user has proper permissions
- Test connection string with database client first

#### Frontend Not Loading
```bash
# Check if frontend server started successfully
cd frontend
python serve.py

# Verify port 8001 is available
# Try accessing http://127.0.0.1:8001 directly
```

### Performance Tips

- Use connection pooling for high-traffic scenarios
- Limit query result sets with LIMIT clauses
- Index frequently queried columns in your databases
- Monitor connection count and close unused connections

## �📄 License

MIT License - see LICENSE file for details

## 🔗 Related Projects

Based on the excellent [pg-mcp-server](https://github.com/stuzero/pg-mcp-server) project, extending it to support multiple database types through a unified interface.