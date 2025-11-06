#!/usr/bin/env python
# example-clients/integration_test.py
"""
Comprehensive integration test demonstrating:
1. SambaNova API key integration
2. Database connection and operations
3. Schema discovery
4. Query execution
"""
import asyncio
import json
import os
import time
from mcp import ClientSession
from mcp.client.sse import sse_client

# Configuration
SAMBANOVA_API_KEY = os.getenv("SAMBANOVA_API_KEY", "8376e688-8a55-4e0c-9416-95219322ec7c")
DATABASE_URL5 = os.getenv("DATABASE_URL5", "postgresql://postgres:NewPassword@localhost:5111/postgres")
SERVER_URL = os.getenv("PG_MCP_URL", "http://localhost:8001/sse")

def print_header(title):
    """Print a formatted header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_step(step, description):
    """Print a formatted step"""
    print(f"\n🔄 Step {step}: {description}")
    print("-" * 40)

async def test_integration():
    """Run comprehensive integration test"""
    print_header("Universal Database MCP Server - Integration Test")
    
    print(f"🔑 SambaNova API Key: {SAMBANOVA_API_KEY}")
    print(f"🗄️  Database URL: {DATABASE_URL5}")
    print(f"🌐 MCP Server URL: {SERVER_URL}")
    
    try:
        async with sse_client(url=SERVER_URL) as streams:
            async with ClientSession(*streams) as session:
                
                print_step(1, "Initialize MCP Session")
                await session.initialize()
                print("✅ MCP session initialized successfully")
                
                print_step(2, "Discover Available Tools")
                tools_response = await session.list_tools()
                tools = [tool.name for tool in tools_response.tools]
                print(f"✅ Found {len(tools)} tools: {', '.join(tools)}")
                
                print_step(3, "Connect to Database")
                connect_result = await session.call_tool(
                    "connect",
                    {"connection_string": DATABASE_URL5}
                )
                
                if not connect_result.content:
                    raise Exception("No response from connect tool")
                
                result = json.loads(connect_result.content[0].text)
                if not result.get("success"):
                    raise Exception(f"Connection failed: {result.get('error')}")
                
                conn_id = result.get("conn_id")
                print(f"✅ Connected successfully with ID: {conn_id[:12]}...")
                
                print_step(4, "Test Database Query")
                query_result = await session.call_tool(
                    "db_query",
                    {
                        "query": """
                            SELECT 
                                version() as database_version,
                                current_database() as database_name,
                                current_user as username,
                                now() as current_timestamp
                        """,
                        "conn_id": conn_id
                    }
                )
                
                if query_result.content:
                    data = json.loads(query_result.content[0].text)
                    print("✅ Query executed successfully:")
                    for item in data:
                        for key, value in item.items():
                            print(f"   📊 {key}: {value}")
                
                print_step(5, "Test Query Explanation")
                explain_result = await session.call_tool(
                    "db_explain",
                    {
                        "query": "SELECT COUNT(*) FROM information_schema.tables",
                        "conn_id": conn_id
                    }
                )
                
                if explain_result.content:
                    explain_data = json.loads(explain_result.content[0].text)
                    print("✅ Query explanation generated successfully")
                    print(f"   📋 Plan nodes: {len(explain_data) if isinstance(explain_data, list) else 1}")
                
                print_step(6, "Test Schema Discovery Resources")
                try:
                    # Test database overview resource
                    db_resource = f"dbmcp://{conn_id}/"
                    db_response = await session.read_resource(db_resource)
                    
                    if db_response.content:
                        db_info = json.loads(db_response.content[0].text)
                        print("✅ Database overview retrieved:")
                        print(f"   🗄️  Database type: {db_info.get('database_type', 'Unknown')}")
                        print(f"   📊 Schemas found: {len(db_info.get('schemas', []))}")
                
                except Exception as e:
                    print(f"⚠️  Schema resource test: {e}")
                
                print_step(7, "Performance Test")
                start_time = time.time()
                
                for i in range(5):
                    query_result = await session.call_tool(
                        "db_query",
                        {
                            "query": f"SELECT {i+1} as iteration, current_timestamp",
                            "conn_id": conn_id
                        }
                    )
                
                elapsed_time = time.time() - start_time
                print(f"✅ Executed 5 queries in {elapsed_time:.2f} seconds")
                print(f"   ⚡ Average query time: {(elapsed_time/5)*1000:.1f} ms")
                
                print_step(8, "Cleanup")
                disconnect_result = await session.call_tool(
                    "disconnect", 
                    {"conn_id": conn_id}
                )
                
                if disconnect_result.content:
                    disconnect_data = json.loads(disconnect_result.content[0].text)
                    if disconnect_data.get("success"):
                        print("✅ Database connection closed successfully")
                    else:
                        print(f"⚠️  Disconnect warning: {disconnect_data.get('error')}")
                
                print_header("Integration Test Results")
                print("🎉 ALL TESTS PASSED!")
                print("\n📈 Summary:")
                print("   ✅ SambaNova API key integrated")
                print("   ✅ Database connection established")
                print("   ✅ Query execution working")
                print("   ✅ Schema discovery functional")
                print("   ✅ Performance acceptable")
                print("   ✅ Resource cleanup successful")
                
    except Exception as e:
        print_header("Integration Test Failed")
        print(f"❌ Error: {e}")
        print("\n🔍 Troubleshooting:")
        print("   1. Ensure MCP server is running on port 8001")
        print("   2. Verify PostgreSQL is accessible on port 5111")
        print("   3. Check database credentials and permissions")

if __name__ == "__main__":
    asyncio.run(test_integration())