# Universal Database MCP Server with FastAPI
FROM python:3.11-slim

# Set metadata
LABEL maintainer="Universal DB MCP Server"
LABEL description="FastAPI-based MCP server with modern web frontend for multiple database types"

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash --user-group dbmcp

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Change ownership to non-root user
RUN chown -R dbmcp:dbmcp /app

# Switch to non-root user
USER dbmcp

# Create startup script
RUN echo '#!/bin/bash\n\
echo "Starting Universal Database MCP Server..."\n\
echo "Backend API: http://localhost:8002"\n\
echo "API Documentation: http://localhost:8002/docs"\n\
echo "Frontend UI: http://localhost:8001"\n\
echo ""\n\
# Start backend server in background\n\
python -m server.app &\n\
BACKEND_PID=$!\n\
\n\
# Wait a moment for backend to start\n\
sleep 3\n\
\n\
# Start frontend server\n\
cd frontend && python serve.py &\n\
FRONTEND_PID=$!\n\
\n\
# Function to handle shutdown\n\
shutdown() {\n\
    echo "Shutting down servers..."\n\
    kill $BACKEND_PID 2>/dev/null\n\
    kill $FRONTEND_PID 2>/dev/null\n\
    exit 0\n\
}\n\
\n\
# Trap signals\n\
trap shutdown SIGTERM SIGINT\n\
\n\
# Wait for both processes\n\
wait $BACKEND_PID\n\
wait $FRONTEND_PID' > /app/start.sh && \
    chmod +x /app/start.sh

# Expose ports
EXPOSE 8001 8002

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8002/docs || exit 1

# Run the application
CMD ["/app/start.sh"]