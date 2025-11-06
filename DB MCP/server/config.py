# server/config.py
from mcp.server.fastmcp import FastMCP
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from server.connections import DatabaseManager
import logging

logger = logging.getLogger("db-mcp.config")

# Initialize global database manager
global_db_manager = DatabaseManager()
logger.info("Global database manager initialized")

@asynccontextmanager
async def app_lifespan(app: FastMCP) -> AsyncIterator[dict]:
    """Manage application lifecycle."""
    mcp.state = {"db": global_db_manager}
    logger.info("Application startup - using global database manager")
    
    try:
        yield {"db": global_db_manager}
    finally:
        # Clean up connections on shutdown
        await global_db_manager.close_all()

# Create the MCP instance
mcp = FastMCP(
    "universal-db-mcp-server", 
    debug=True, 
    lifespan=app_lifespan,
    dependencies=["asyncpg", "aiomysql", "aiosqlite", "mcp"]
)