"""
Risk Portal - FastAPI Backend
Version: 0.5-demo
Purpose: Migration pitch demo - Databricks HTAP & Lakehouse
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import os

# Import API routes
from backend.api.routes import (
    home,
    pnl,
    greeks,
    scenario,
    monitor,
    limits,
    pipeline,
    governance
)

# Initialize FastAPI app
app = FastAPI(
    title="Risk Portal API",
    description="Real-time risk management system on Databricks",
    version="0.5-demo"
)

# CORS configuration
cors_origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(home.router, prefix="/api/home", tags=["home"])
app.include_router(pnl.router, prefix="/api/pnl", tags=["pnl"])
app.include_router(greeks.router, prefix="/api/greeks", tags=["greeks"])
app.include_router(scenario.router, prefix="/api/scenario", tags=["scenario"])
app.include_router(monitor.router, prefix="/api/monitor", tags=["monitor"])
app.include_router(limits.router, prefix="/api/limits", tags=["limits"])
app.include_router(pipeline.router, prefix="/api/pipeline", tags=["pipeline"])
app.include_router(governance.router, prefix="/api/governance", tags=["governance"])

# WebSocket connection manager for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

@app.websocket("/ws/risk-updates")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time risk updates"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back for now - will integrate with simulator later
            await websocket.send_json({"type": "pong", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Serve React frontend
frontend_path = Path(__file__).parent.parent / "frontend" / "build"

if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path / "static")), name="static")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        """Serve React app for all non-API routes"""
        if full_path.startswith("api/"):
            return {"error": "API endpoint not found"}

        file_path = frontend_path / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(frontend_path / "index.html")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "0.5-demo",
        "components": {
            "backend": "ok",
            "lakebase": "checking...",
            "unity_catalog": "checking..."
        }
    }

@app.get("/api")
async def api_root():
    """API root endpoint"""
    return {
        "message": "Risk Portal API",
        "version": "0.5-demo",
        "docs": "/docs",
        "endpoints": {
            "home": "/api/home",
            "pnl": "/api/pnl",
            "greeks": "/api/greeks",
            "scenario": "/api/scenario",
            "monitor": "/api/monitor",
            "limits": "/api/limits",
            "pipeline": "/api/pipeline",
            "governance": "/api/governance"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
