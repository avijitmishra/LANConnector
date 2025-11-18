from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn
import json
import os
from datetime import datetime
import sqlite3
from pathlib import Path

# Initialize FastAPI app
app = FastAPI(title="LAN Connector Chatbot API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
DB_FILE = "lan_scan_results.db"

def init_db():
    """Initialize SQLite database"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS scan_results (
            scan_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            local_ip TEXT,
            gateway TEXT,
            num_devices INTEGER,
            raw_data TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        conn.commit()

# Initialize database on startup
init_db()

# Models
class DeviceInfo(BaseModel):
    ip: str
    hostname: str
    status: str
    mac: str = ""
    vendor: str = ""
    open_ports: Optional[List[Dict[str, str]]] = []
    last_seen: Optional[str] = None

class NetworkInfo(BaseModel):
    local_ip: str
    gateway: str
    subnet: str

class ScanResult(BaseModel):
    timestamp: str
    scanner_info: Dict[str, str]
    network_info: NetworkInfo
    devices: List[DeviceInfo]

# API Endpoints
@app.post("/api/scan/results")
async def receive_scan_results(scan_data: ScanResult):
    """Endpoint to receive scan results from LAN Connector"""
    try:
        # Generate a unique scan ID
        scan_id = f"scan_{int(datetime.now().timestamp())}"
        
        # Save to database
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute('''
            INSERT INTO scan_results 
            (scan_id, timestamp, local_ip, gateway, num_devices, raw_data)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                scan_id,
                scan_data.timestamp,
                scan_data.network_info.local_ip,
                scan_data.network_info.gateway,
                len(scan_data.devices),
                json.dumps(scan_data.dict(), indent=2)
            ))
            conn.commit()
        
        return {
            "success": True,
            "message": "Scan results received successfully",
            "scan_id": scan_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scan/status/{scan_id}")
async def get_scan_status(scan_id: str):
    """Get the status of a specific scan"""
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM scan_results WHERE scan_id = ?', (scan_id,))
        result = cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="Scan not found")
            
        return dict(result)

@app.get("/api/scan/latest")
async def get_latest_scan():
    """Get the most recent scan results"""
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM scan_results 
            ORDER BY created_at DESC 
            LIMIT 1
        ''')
        result = cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="No scans found")
            
        return dict(result)

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "chatbot_server:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        workers=1
    )
