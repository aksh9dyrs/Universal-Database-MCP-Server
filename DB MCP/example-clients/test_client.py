#!/usr/bin/env python
# example-clients/test_client.py
"""
Test client for the Universal Database MCP server.
Demonstrates connecting to multiple database types and performing operations.
"""
import asyncio
import json
import sys
from mcp import ClientSession
from mcp.client.sse import sse_client

async def test_mcp_server():
    """Test the Universal Database MCP server functionality."""
    server_url = "http://localhost:8001/sse"
    
    # Example connection strings for different databases
    test_connections = {
        "PostgreSQL": "postgresql://testuser:testpass@localhost:5432/testdb",
        "MySQL": "mysql://testuser:testpass@localhost:3306/testdb", 
        "SQLite": "sqlite:///test.db"
    }
    
    try:
        print(f"Connecting to MCP server at {server_url}...")
        
        async with sse_client(url=server_url) as streams:
            async with ClientSession(*streams) as session:
                print("Session created, initializing...")
                await session.initialize()
                print("Connection initialized!")
                
                # List available tools
                tools_response = await session.list_tools()
                tools = tools_response.tools
                print(f"Available tools: {[tool.name for tool in tools]}")
                
                # Test each database type (if available)
                for db_name, conn_string in test_connections.items():
                    print(f"\n--- Testing {db_name} ---")
                    
                    try:
                        # Connect to database
                        connect_result = await session.call_tool(
                            "connect", 
                            {"connection_string": conn_string}
                        )
                        
                        if connect_result.content:
                            result_data = json.loads(connect_result.content[0].text)
                            if result_data.get("success"):
                                conn_id = result_data.get("conn_id")
                                print(f"Successfully connected with ID: {conn_id}")
                                
                                # Test a simple query
                                try:
                                    query_result = await session.call_tool(
                                        "db_query",
                                        {"query": "SELECT 1 as test_value", "conn_id": conn_id}
                                    )
                                    
                                    if query_result.content:
                                        query_data = json.loads(query_result.content[0].text)
                                        print(f"Test query result: {query_data}")
                                
                                except Exception as e:
                                    print(f"Query test failed: {e}")
                                
                                # Test schema resources
                                try:
                                    schema_resource = f"dbmcp://{conn_id}/schemas"
                                    schema_response = await session.read_resource(schema_resource)
                                    
                                    if schema_response.content:
                                        schema_data = json.loads(schema_response.content[0].text)
                                        print(f"Available schemas: {schema_data}")
                                
                                except Exception as e:
                                    print(f"Schema resource test failed: {e}")
                                
                                # Disconnect
                                await session.call_tool("disconnect", {"conn_id": conn_id})
                                print(f"Disconnected from {db_name}")
                            
                            else:
                                error = result_data.get("error", "Unknown error")
                                print(f"Connection failed: {error}")
                    
                    except Exception as e:
                        print(f"Failed to test {db_name}: {e}")
                
                print("\nTest completed!")
    
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_mcp_server())