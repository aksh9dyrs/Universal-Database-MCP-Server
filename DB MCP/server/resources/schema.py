# server/resources/schema.py
import logging
from server.config import mcp
from server.tools.query import execute_query

logger = logging.getLogger("db-mcp.resources.schema")

def get_schema_queries(dialect: str):
    """Get database-specific queries for schema information."""
    
    if dialect == "postgresql":
        return {
            "list_schemas": """
                SELECT schema_name, schema_owner
                FROM information_schema.schemata 
                WHERE schema_name NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
                ORDER BY schema_name
            """,
            "list_tables": """
                SELECT 
                    table_name,
                    table_type,
                    table_schema
                FROM information_schema.tables 
                WHERE table_schema = $1
                ORDER BY table_name
            """,
            "list_columns": """
                SELECT 
                    column_name,
                    data_type,
                    is_nullable,
                    column_default,
                    ordinal_position
                FROM information_schema.columns 
                WHERE table_schema = $1 AND table_name = $2
                ORDER BY ordinal_position
            """
        }
    
    elif dialect == "mysql":
        return {
            "list_schemas": """
                SELECT SCHEMA_NAME as schema_name, NULL as schema_owner
                FROM information_schema.SCHEMATA 
                WHERE SCHEMA_NAME NOT IN ('information_schema', 'mysql', 'performance_schema', 'sys')
                ORDER BY SCHEMA_NAME
            """,
            "list_tables": """
                SELECT 
                    TABLE_NAME as table_name,
                    TABLE_TYPE as table_type,
                    TABLE_SCHEMA as table_schema
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s
                ORDER BY TABLE_NAME
            """,
            "list_columns": """
                SELECT 
                    COLUMN_NAME as column_name,
                    DATA_TYPE as data_type,
                    IS_NULLABLE as is_nullable,
                    COLUMN_DEFAULT as column_default,
                    ORDINAL_POSITION as ordinal_position
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
            """
        }
    
    elif dialect == "sqlite":
        return {
            "list_schemas": """
                SELECT 'main' as schema_name, NULL as schema_owner
            """,
            "list_tables": """
                SELECT 
                    name as table_name,
                    type as table_type,
                    'main' as table_schema
                FROM sqlite_master 
                WHERE type IN ('table', 'view')
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """,
            "list_columns": """
                PRAGMA table_info({table_name})
            """
        }
    
    else:
        # Generic SQL queries that might work with other databases
        return {
            "list_schemas": "SELECT schema_name FROM information_schema.schemata",
            "list_tables": "SELECT table_name FROM information_schema.tables WHERE table_schema = ?",
            "list_columns": "SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = ? AND table_name = ?"
        }

def register_schema_resources():
    """Register database schema resources with the MCP server."""
    logger.info("Registering schema resources")

    @mcp.resource("dbmcp://{conn_id}/", mime_type="application/json")
    async def get_database_info(conn_id: str):
        """Get comprehensive database information."""
        try:
            # Get database adapter to determine dialect
            db_manager = mcp.state["db"]
            adapter = await db_manager.get_adapter(conn_id)
            dialect = adapter.get_dialect()
            
            # Get schema information
            queries = get_schema_queries(dialect)
            schemas = await execute_query(queries["list_schemas"], conn_id)
            
            database_info = {
                "database_type": dialect,
                "connection_id": conn_id,
                "schemas": schemas
            }
            
            return database_info
            
        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            return {"error": str(e)}

    @mcp.resource("dbmcp://{conn_id}/schemas", mime_type="application/json")
    async def list_schemas(conn_id: str):
        """Get all schemas in the database."""
        try:
            # Get database adapter to determine dialect
            db_manager = mcp.state["db"]
            adapter = await db_manager.get_adapter(conn_id)
            dialect = adapter.get_dialect()
            
            queries = get_schema_queries(dialect)
            result = await execute_query(queries["list_schemas"], conn_id)
            
            return {"schemas": result}
            
        except Exception as e:
            logger.error(f"Failed to list schemas: {e}")
            return {"error": str(e)}

    @mcp.resource("dbmcp://{conn_id}/schemas/{schema}/tables", mime_type="application/json")
    async def list_tables(conn_id: str, schema: str):
        """Get all tables in a specific schema."""
        try:
            # Get database adapter to determine dialect
            db_manager = mcp.state["db"]
            adapter = await db_manager.get_adapter(conn_id)
            dialect = adapter.get_dialect()
            
            queries = get_schema_queries(dialect)
            
            if dialect == "sqlite":
                # SQLite doesn't have schemas in the traditional sense
                result = await execute_query(queries["list_tables"], conn_id)
            else:
                result = await execute_query(queries["list_tables"], conn_id, [schema])
            
            return {"tables": result}
            
        except Exception as e:
            logger.error(f"Failed to list tables: {e}")
            return {"error": str(e)}

    @mcp.resource("dbmcp://{conn_id}/schemas/{schema}/tables/{table}/columns", mime_type="application/json")
    async def list_columns(conn_id: str, schema: str, table: str):
        """Get all columns in a specific table."""
        try:
            # Get database adapter to determine dialect
            db_manager = mcp.state["db"]
            adapter = await db_manager.get_adapter(conn_id)
            dialect = adapter.get_dialect()
            
            queries = get_schema_queries(dialect)
            
            if dialect == "sqlite":
                # SQLite uses PRAGMA for column info
                query = f"PRAGMA table_info({table})"
                result = await execute_query(query, conn_id)
                # Convert SQLite PRAGMA result to standard format
                columns = []
                for row in result:
                    columns.append({
                        "column_name": row.get("name"),
                        "data_type": row.get("type"),
                        "is_nullable": "YES" if not row.get("notnull") else "NO",
                        "column_default": row.get("dflt_value"),
                        "ordinal_position": row.get("cid")
                    })
                result = columns
            else:
                result = await execute_query(queries["list_columns"], conn_id, [schema, table])
            
            return {"columns": result}
            
        except Exception as e:
            logger.error(f"Failed to list columns: {e}")
            return {"error": str(e)}