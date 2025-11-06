# server/tools/query.py
import logging
from server.config import mcp
from mcp.server.fastmcp import Context

logger = logging.getLogger("db-mcp.tools.query")

async def execute_query(query: str, conn_id: str, params=None):
    """Execute a database query using the connection ID."""
    try:
        # Get database manager from MCP state
        db_manager = mcp.state["db"]
        
        # Execute the query
        result = await db_manager.execute_query(conn_id, query, params)
        logger.info(f"Query executed successfully on connection {conn_id}")
        return result
        
    except Exception as e:
        logger.error(f"Query execution failed on connection {conn_id}: {e}")
        raise

def register_query_tools():
    """Register database query tools with the MCP server."""
    logger.info("Registering query tools")
    
    @mcp.tool()
    async def db_query(query: str, conn_id: str, params=None):
        """
        Execute a read-only SQL query against any supported database.
        
        Args:
            query: The SQL query to execute (must be read-only)
            conn_id: Connection ID previously obtained from the connect tool
            params: Parameters for the query (optional)
            
        Returns:
            Query results as a list of dictionaries
        """
        return await execute_query(query, conn_id, params)
    
    @mcp.tool()
    async def db_explain(query: str, conn_id: str, params=None):
        """
        Get execution plan for a SQL query (database-specific).
        
        Args:
            query: The SQL query to analyze
            conn_id: Connection ID previously obtained from the connect tool
            params: Parameters for the query (optional)
            
        Returns:
            Execution plan (format varies by database type)
        """
        try:
            # Get the database adapter to determine dialect
            db_manager = mcp.state["db"]
            adapter = await db_manager.get_adapter(conn_id)
            dialect = adapter.get_dialect()
            
            # Create appropriate explain query based on database type
            if dialect == "postgresql":
                explain_query = f"EXPLAIN (FORMAT JSON) {query}"
            elif dialect == "mysql":
                explain_query = f"EXPLAIN FORMAT=JSON {query}"
            elif dialect == "sqlite":
                explain_query = f"EXPLAIN QUERY PLAN {query}"
            else:
                explain_query = f"EXPLAIN {query}"
            
            # Execute the explain query
            result = await execute_query(explain_query, conn_id, params)
            return result
            
        except Exception as e:
            logger.error(f"Explain query failed: {e}")
            return {"error": str(e)}