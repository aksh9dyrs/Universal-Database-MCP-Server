#!/usr/bin/env python
# example-clients/simple_test.py
"""
Simple test client for the Universal Database MCP server.
"""
import asyncio
import json
import os
from mcp import ClientSession
from mcp.client.sse import sse_client

# Get environment variables
SAMBANOVA_API_KEY = os.getenv("SAMBANOVA_API_KEY", "8376e688-8a55-4e0c-9416-95219322ec7c")
DATABASE_URL5 = os.getenv("DATABASE_URL5", "postgresql://postgres:NewPassword@localhost:5111/postgres")
SERVER_URL = os.getenv("PG_MCP_URL", "http://localhost:8002/sse")

async def main():
    print(f"Connecting to MCP server at {SERVER_URL}...")
    print(f"Using SambaNova API Key: {SAMBANOVA_API_KEY}")
    print(f"Using Database URL: {DATABASE_URL5}")

    try:
        async with sse_client(url=SERVER_URL) as streams:
            async with ClientSession(*streams) as session:
                await session.initialize()
                print("✓ Connected and initialized")

                # List tools
                tools = await session.list_tools()
                print(f"✓ Available tools: {[t.name for t in tools.tools]}")

                # Connect to the provided database
                print("\n--- Testing PostgreSQL Connection ---")
                try:
                    connect_result = await session.call_tool(
                        "connect",
                        {"connection_string": DATABASE_URL5}
                    )
                    if connect_result.content:
                        result = json.loads(connect_result.content[0].text)
                        if result.get("success"):
                            conn_id = result.get("conn_id")
                            print(f"✓ Connected with ID: {conn_id[:8]}...")

                            # Query to get table rows in public schema
                            query_result = await session.call_tool(
                                "db_query",
                                {
                                    "query": """
                                        SELECT 
                                            schemaname,
                                            tablename,
                                            tableowner,
                                            hasindexes,
                                            hasrules,
                                            hastriggers
                                        FROM pg_tables 
                                        WHERE schemaname = 'public'
                                        ORDER BY tablename;
                                    """,
                                    "conn_id": conn_id
                                }
                            )
                            if query_result.content:
                                data = json.loads(query_result.content[0].text)
                                print(f"✓ Tables in public schema:")
                                
                                # Handle both single object and list responses
                                if isinstance(data, dict):
                                    # Single table result
                                    print(f"  📊 {data.get('tablename', 'Unknown')} (owner: {data.get('tableowner', 'Unknown')})")
                                    print(f"      Indexes: {data.get('hasindexes', False)}, Rules: {data.get('hasrules', False)}, Triggers: {data.get('hastriggers', False)}")
                                elif isinstance(data, list) and data:
                                    # Multiple tables result
                                    for table in data:
                                        print(f"  📊 {table.get('tablename', 'Unknown')} (owner: {table.get('tableowner', 'Unknown')})")
                                        print(f"      Indexes: {table.get('hasindexes', False)}, Rules: {table.get('hasrules', False)}, Triggers: {table.get('hastriggers', False)}")
                                else:
                                    print("  📭 No tables found in public schema")

                            # Disconnect
                            await session.call_tool("disconnect", {"conn_id": conn_id})
                            print("✓ Disconnected")
                        else:
                            print(f"✗ Connection failed: {result.get('error')}")
                    else:
                        print("✗ No response from connect tool")
                except Exception as e:
                    print(f"✗ PostgreSQL test failed: {e}")

                print("\n✅ Test completed!")
    except Exception as e:
        print(f"✗ Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())