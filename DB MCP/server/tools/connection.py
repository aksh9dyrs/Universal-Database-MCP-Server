# server/tools/connection.py
import logging
from server.config import mcp
from mcp.server.fastmcp import Context

logger = logging.getLogger("db-mcp.tools.connection")

def register_connection_tools():
    """Register database connection tools with the MCP server."""
    logger.info("Registering database connection tools")
    
    @mcp.tool()
    async def connect(connection_string: str, *, ctx: Context):
        """
        Register a database connection string and return its connection ID.
        Supports PostgreSQL, MySQL, SQLite, and other databases.
        
        Args:
            connection_string: Database connection string (required)
                Examples:
                - PostgreSQL: postgresql://user:pass@host:port/db
                - MySQL: mysql://user:pass@host:port/db  
                - SQLite: sqlite:///path/to/file.db
            ctx: Request context (injected by the framework)
            
        Returns:
            Dictionary containing the connection ID
        """
        # Get database manager from context
        db_manager = mcp.state["db"]
        
        try:
            # Register the connection to get a connection ID
            conn_id = await db_manager.register_connection(connection_string)
            
            # Return the connection ID
            logger.info(f"Registered database connection with ID: {conn_id}")
            return {"conn_id": conn_id, "success": True}
        
        except Exception as e:
            logger.error(f"Failed to register connection: {e}")
            return {"success": False, "error": str(e)}
    
    @mcp.tool()
    async def disconnect(conn_id: str, *, ctx: Context):
        """
        Close a specific database connection and remove it from the pool.
        
        Args:
            conn_id: Connection ID to disconnect (required)
            ctx: Request context (injected by the framework)
            
        Returns:
            Dictionary indicating success status
        """
        # Get database manager from context
        db_manager = mcp.state["db"]
        
        try:
            await db_manager.close_connection(conn_id)
            logger.info(f"Successfully disconnected database connection with ID: {conn_id}")
            return {"success": True}
            
        except Exception as e:
            logger.error(f"Error disconnecting connection {conn_id}: {e}")
            return {"success": False, "error": str(e)}