# server/resources/data.py
import logging
from server.config import mcp
from server.tools.query import execute_query

logger = logging.getLogger("db-mcp.resources.data")

def register_data_resources():
    """Register database data resources with the MCP server."""
    logger.info("Registering data resources")
    
    @mcp.resource("dbmcp://{conn_id}/schemas/{schema}/tables/{table}/sample")
    async def sample_table_data(conn_id: str, schema: str, table: str):
        """Get a sample of data from a specific table."""
        try:
            # Get database adapter to determine dialect
            db_manager = mcp.state["db"]
            adapter = await db_manager.get_adapter(conn_id)
            dialect = adapter.get_dialect()
            
            # Create appropriate sample query based on database type
            if dialect == "sqlite":
                # SQLite doesn't have schemas in the traditional sense
                sample_query = f"SELECT * FROM {table} LIMIT 10"
            elif dialect == "mysql":
                sample_query = f"SELECT * FROM `{schema}`.`{table}` LIMIT 10"
            else:
                # PostgreSQL and others
                sample_query = f'SELECT * FROM "{schema}"."{table}" LIMIT 10'
            
            result = await execute_query(sample_query, conn_id)
            return {"sample_data": result}
            
        except Exception as e:
            logger.error(f"Failed to get sample data: {e}")
            return {"error": str(e)}
    
    @mcp.resource("dbmcp://{conn_id}/schemas/{schema}/tables/{table}/count")
    async def get_table_count(conn_id: str, schema: str, table: str):
        """Get the row count for a specific table."""
        try:
            # Get database adapter to determine dialect
            db_manager = mcp.state["db"]
            adapter = await db_manager.get_adapter(conn_id)
            dialect = adapter.get_dialect()
            
            # Create appropriate count query based on database type
            if dialect == "sqlite":
                count_query = f"SELECT COUNT(*) as row_count FROM {table}"
            elif dialect == "mysql":
                count_query = f"SELECT COUNT(*) as row_count FROM `{schema}`.`{table}`"
            else:
                # PostgreSQL and others
                count_query = f'SELECT COUNT(*) as row_count FROM "{schema}"."{table}"'
            
            result = await execute_query(count_query, conn_id)
            return {"row_count": result[0]["row_count"] if result else 0}
            
        except Exception as e:
            logger.error(f"Failed to get table count: {e}")
            return {"error": str(e)}