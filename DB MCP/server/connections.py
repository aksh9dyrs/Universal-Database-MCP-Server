# server/connections.py
import uuid
import asyncio
import logging
from typing import Dict, Any, Optional, Union
from contextlib import asynccontextmanager
from urllib.parse import urlparse
import asyncpg
import aiomysql
import aiosqlite
from abc import ABC, abstractmethod

logger = logging.getLogger("db-mcp.connections")

class DatabaseAdapter(ABC):
    """Abstract base class for database adapters."""
    
    @abstractmethod
    async def connect(self, connection_string: str):
        """Establish connection to the database."""
        pass
    
    @abstractmethod
    async def execute_query(self, query: str, params=None):
        """Execute a query and return results."""
        pass
    
    @abstractmethod
    async def close(self):
        """Close the database connection."""
        pass
    
    @abstractmethod
    def get_dialect(self) -> str:
        """Get the SQL dialect for this database."""
        pass

class PostgreSQLAdapter(DatabaseAdapter):
    """PostgreSQL database adapter using asyncpg."""
    
    def __init__(self):
        self.pool = None
        
    async def connect(self, connection_string: str):
        """Create a connection pool for PostgreSQL."""
        try:
            self.pool = await asyncpg.create_pool(
                connection_string,
                min_size=1,
                max_size=10
            )
            logger.info("PostgreSQL connection pool created")
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise
    
    @asynccontextmanager
    async def get_connection(self):
        """Get a connection from the pool."""
        if not self.pool:
            raise ValueError("Database not connected")
        
        async with self.pool.acquire() as conn:
            yield conn
    
    async def execute_query(self, query: str, params=None):
        """Execute query and return results as list of dictionaries."""
        async with self.get_connection() as conn:
            # Set read-only transaction
            async with conn.transaction():
                await conn.execute("SET TRANSACTION READ ONLY")
                if params:
                    rows = await conn.fetch(query, *params)
                else:
                    rows = await conn.fetch(query)
                
                # Convert to list of dictionaries
                return [dict(row) for row in rows]
    
    async def close(self):
        """Close the connection pool."""
        if self.pool:
            await self.pool.close()
            self.pool = None
    
    def get_dialect(self) -> str:
        return "postgresql"

class MySQLAdapter(DatabaseAdapter):
    """MySQL database adapter using aiomysql."""
    
    def __init__(self):
        self.pool = None
        
    async def connect(self, connection_string: str):
        """Create a connection pool for MySQL."""
        try:
            # Parse MySQL connection string
            parsed = urlparse(connection_string)
            
            self.pool = await aiomysql.create_pool(
                host=parsed.hostname,
                port=parsed.port or 3306,
                user=parsed.username,
                password=parsed.password,
                db=parsed.path.lstrip('/') if parsed.path else None,
                minsize=1,
                maxsize=10,
                autocommit=False
            )
            logger.info("MySQL connection pool created")
        except Exception as e:
            logger.error(f"Failed to connect to MySQL: {e}")
            raise
    
    @asynccontextmanager
    async def get_connection(self):
        """Get a connection from the pool."""
        if not self.pool:
            raise ValueError("Database not connected")
        
        async with self.pool.acquire() as conn:
            yield conn
    
    async def execute_query(self, query: str, params=None):
        """Execute query and return results as list of dictionaries."""
        async with self.get_connection() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                if params:
                    await cursor.execute(query, params)
                else:
                    await cursor.execute(query)
                
                result = await cursor.fetchall()
                return list(result)
    
    async def close(self):
        """Close the connection pool."""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
            self.pool = None
    
    def get_dialect(self) -> str:
        return "mysql"

class SQLiteAdapter(DatabaseAdapter):
    """SQLite database adapter using aiosqlite."""
    
    def __init__(self):
        self.connection = None
        self.db_path = None
        
    async def connect(self, connection_string: str):
        """Connect to SQLite database."""
        try:
            # Extract database path from connection string
            if connection_string.startswith('sqlite:///'):
                self.db_path = connection_string[10:]  # Remove 'sqlite:///'
            elif connection_string.startswith('sqlite://'):
                self.db_path = connection_string[9:]   # Remove 'sqlite://'
            else:
                self.db_path = connection_string
                
            self.connection = await aiosqlite.connect(self.db_path)
            self.connection.row_factory = aiosqlite.Row
            logger.info(f"SQLite connection created to {self.db_path}")
        except Exception as e:
            logger.error(f"Failed to connect to SQLite: {e}")
            raise
    
    async def execute_query(self, query: str, params=None):
        """Execute query and return results as list of dictionaries."""
        if not self.connection:
            raise ValueError("Database not connected")
        
        try:
            if params:
                cursor = await self.connection.execute(query, params)
            else:
                cursor = await self.connection.execute(query)
                
            rows = await cursor.fetchall()
            await cursor.close()
            
            # Convert to list of dictionaries
            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"SQLite query failed: {e}")
            raise
    
    async def close(self):
        """Close the SQLite connection."""
        if self.connection:
            await self.connection.close()
            self.connection = None
    
    def get_dialect(self) -> str:
        return "sqlite"

class DatabaseManager:
    """Manages multiple database connections with different adapters."""
    
    def __init__(self):
        self.connections: Dict[str, DatabaseAdapter] = {}
        self.connection_map: Dict[str, str] = {}  # conn_id -> connection_string
    
    def _detect_database_type(self, connection_string: str) -> str:
        """Detect database type from connection string."""
        connection_string = connection_string.lower()
        
        if connection_string.startswith('postgresql://') or connection_string.startswith('postgres://'):
            return 'postgresql'
        elif connection_string.startswith('mysql://') or 'mysql' in connection_string:
            return 'mysql'
        elif connection_string.startswith('sqlite://') or connection_string.endswith('.db') or connection_string.endswith('.sqlite'):
            return 'sqlite'
        else:
            # Default to PostgreSQL for compatibility
            return 'postgresql'
    
    def _create_adapter(self, db_type: str) -> DatabaseAdapter:
        """Create appropriate database adapter."""
        if db_type == 'postgresql':
            return PostgreSQLAdapter()
        elif db_type == 'mysql':
            return MySQLAdapter()
        elif db_type == 'sqlite':
            return SQLiteAdapter()
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
    
    def _connection_to_uuid(self, connection_string: str) -> str:
        """Generate a UUID for the connection string."""
        namespace = uuid.NAMESPACE_URL
        return str(uuid.uuid5(namespace, connection_string))
    
    async def register_connection(self, connection_string: str) -> str:
        """Register a new database connection and return connection ID."""
        conn_id = self._connection_to_uuid(connection_string)
        
        if conn_id in self.connections:
            logger.info(f"Connection {conn_id} already exists")
            return conn_id
        
        # Detect database type and create adapter
        db_type = self._detect_database_type(connection_string)
        adapter = self._create_adapter(db_type)
        
        try:
            await adapter.connect(connection_string)
            self.connections[conn_id] = adapter
            self.connection_map[conn_id] = connection_string
            logger.info(f"Registered {db_type} connection with ID: {conn_id}")
            return conn_id
        except Exception as e:
            logger.error(f"Failed to register connection: {e}")
            await adapter.close()
            raise
    
    async def get_adapter(self, conn_id: str) -> DatabaseAdapter:
        """Get database adapter for connection ID."""
        if conn_id not in self.connections:
            raise ValueError(f"Connection ID not found: {conn_id}")
        return self.connections[conn_id]
    
    async def execute_query(self, conn_id: str, query: str, params=None):
        """Execute query on specified connection."""
        adapter = await self.get_adapter(conn_id)
        return await adapter.execute_query(query, params)
    
    async def close_connection(self, conn_id: str):
        """Close specific database connection."""
        if conn_id in self.connections:
            adapter = self.connections[conn_id]
            await adapter.close()
            del self.connections[conn_id]
            del self.connection_map[conn_id]
            logger.info(f"Closed connection: {conn_id}")
    
    async def close_all(self):
        """Close all database connections."""
        for conn_id in list(self.connections.keys()):
            await self.close_connection(conn_id)
        logger.info("All connections closed")