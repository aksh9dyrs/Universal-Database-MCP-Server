# server/app.py
import os
import logging
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uvicorn

from server.config import mcp, global_db_manager
from server.resources.schema import register_schema_resources
from server.resources.data import register_data_resources
from server.tools.connection import register_connection_tools
from server.tools.query import register_query_tools

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("db-mcp.app")

# Pydantic models for API documentation
class ConnectionRequest(BaseModel):
    connection_string: str
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "connection_string": "mcp://postgresql://user:password@localhost:5432/dbname"
            }
        }
    }

class ConnectionResponse(BaseModel):
    success: bool
    conn_id: str
    database_type: str
    message: str

class DisconnectionRequest(BaseModel):
    conn_id: str

class QueryRequest(BaseModel):
    conn_id: str
    query: str
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "conn_id": "abc123",
                "query": "SELECT * FROM users LIMIT 5;"
            }
        }
    }

class StatusResponse(BaseModel):
    status: str
    server: str
    active_connections: int
    endpoints: Dict[str, Any]

# HTTP API handlers for browser compatibility
async def http_connect(request: ConnectionRequest) -> ConnectionResponse:
    """
    Connect to a database using MCP URL format
    
    - **connection_string**: MCP database URL (e.g., mcp://postgresql://user:pass@host:port/db)
    - Returns connection details including unique connection ID
    """
    try:
        logger.info(f"Received connection request: {request}")
        logger.info(f"Request type: {type(request)}")
        logger.info(f"Request dict: {request.dict() if hasattr(request, 'dict') else 'No dict method'}")
        
        mcp_url = request.connection_string
        logger.info(f"Extracted connection_string: '{mcp_url}' (type: {type(mcp_url)})")
        
        if not mcp_url:
            raise HTTPException(status_code=400, detail="connection_string required")
        
        # Extract actual database URL from mcp:// format
        if mcp_url.startswith('mcp://'):
            connection_string = mcp_url[6:]  # Remove 'mcp://' prefix
            logger.info(f"Extracted URL: '{connection_string}' from MCP URL: '{mcp_url}'")
        else:
            connection_string = mcp_url  # Support both formats for compatibility
            logger.info(f"Using URL as-is: '{connection_string}'")
        
        # Use the global database manager to create connection
        conn_id = await global_db_manager.register_connection(connection_string)
        
        # Get database info for response
        adapter = global_db_manager.connections.get(conn_id)
        db_type = adapter.__class__.__name__.replace('Adapter', '').lower() if adapter else 'unknown'
        
        return ConnectionResponse(
            success=True,
            conn_id=conn_id,
            database_type=db_type,
            message=f"Connected to {db_type} database successfully"
        )
        
    except Exception as e:
        logger.error(f"HTTP connect failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def http_disconnect(request: DisconnectionRequest):
    """
    Disconnect from a database
    
    - **conn_id**: Connection ID returned from connect endpoint
    - Closes the database connection and removes it from active connections
    """
    try:
        conn_id = request.conn_id
        
        if not conn_id:
            raise HTTPException(status_code=400, detail="conn_id required")
        
        await global_db_manager.close_connection(conn_id)
        
        return {"success": True, "message": "Disconnected successfully"}
        
    except Exception as e:
        logger.error(f"HTTP disconnect failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
async def http_query(request: QueryRequest):
    """
    Execute SQL query on connected database
    
    - **conn_id**: Connection ID from connect endpoint
    - **query**: SQL query to execute
    - Returns query results as JSON array
    """
    try:
        conn_id = request.conn_id
        query = request.query
        
        if not conn_id or not query:
            raise HTTPException(status_code=400, detail="conn_id and query required")
        
        # Execute query using database manager
        result = await global_db_manager.execute_query(conn_id, query)
        
        return result
        
    except Exception as e:
        logger.error(f"HTTP query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def http_status() -> StatusResponse:
    """
    Get server status and available endpoints
    
    - Returns server information, active connections count, and available API endpoints
    """
    return StatusResponse(
        status="running",
        server="Universal Database MCP Server",
        active_connections=len(global_db_manager.connections),
        endpoints={
            "sse": "/sse",
            "http_api": {
                "connect": "/api/connect",
                "disconnect": "/api/disconnect", 
                "query": "/api/query",
                "status": "/api/status"
            },
            "docs": {
                "swagger": "/docs",
                "redoc": "/redoc",
                "openapi": "/openapi.json"
            }
        }
    )# Register tools and resources with the MCP server
logger.info("Registering resources and tools")
register_schema_resources()
register_data_resources()
register_connection_tools()
register_query_tools()

@asynccontextmanager
async def starlette_lifespan(app):
    """Manage application lifecycle."""
    logger.info("Starlette application starting up")
    yield
    logger.info("Starlette application shutting down, closing all database connections")
    await global_db_manager.close_all()

if __name__ == "__main__":
    logger.info("Starting Universal Database MCP server with SSE + HTTP transport + API Docs")
    
    # Create FastAPI app with documentation
    app = FastAPI(
        title="Universal Database MCP Server",
        description="""
        A Model Context Protocol (MCP) server that provides universal database connectivity.
        
        ## Features
        
        * **Multi-Database Support**: Connect to PostgreSQL, MySQL, SQLite, and more
        * **MCP Protocol**: Full MCP SSE transport support  
        * **HTTP API**: Browser-compatible REST endpoints
        * **Real-time Queries**: Execute SQL queries with live results
        * **Connection Management**: Persistent database connections with unique IDs
        
        ## MCP URL Format
        
        Use the unified MCP URL format for database connections:
        
        * **PostgreSQL**: `mcp://postgresql://user:pass@host:port/database`
        * **MySQL**: `mcp://mysql://user:pass@host:port/database` 
        * **SQLite**: `mcp://sqlite:///path/to/file.db`
        
        ## Usage
        
        1. Connect to database using `/api/connect`
        2. Execute queries using `/api/query` with connection ID
        3. Disconnect when done using `/api/disconnect`
        """,
        version="1.0.0",
        lifespan=starlette_lifespan
    )
    
    # Add CORS middleware for browser requests
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Add API routes
    app.post("/api/connect", response_model=ConnectionResponse, 
             summary="Connect to Database",
             description="Connect to any supported database using MCP URL format")(http_connect)
    
    app.post("/api/disconnect", 
             summary="Disconnect from Database",
             description="Close database connection and remove from active connections")(http_disconnect)
    
    app.post("/api/query", 
             summary="Execute SQL Query",
             description="Execute SQL query on connected database and return results")(http_query)
    
    app.get("/api/status", response_model=StatusResponse,
            summary="Server Status", 
            description="Get server status, active connections, and available endpoints")(http_status)
    
    app.get("/", response_model=StatusResponse,
            summary="Root Status",
            description="Same as /api/status - server information")(http_status)
    
    # Mount MCP SSE app
    from starlette.applications import Starlette  
    from starlette.routing import Mount
    mcp_sse_app = mcp.sse_app()
    app.mount('/sse', mcp_sse_app)
    
    # Run the server
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8002, 
        log_level="info"
    )