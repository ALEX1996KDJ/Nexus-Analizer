from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/")
async def scanner_info():
    return {
        "module": "network_scanner",
        "version": "1.0",
        "endpoints": [
            "/api/scanner/scan",
            "/api/scanner/quick/{subnet}",
            "/api/scanner/test"
        ]
    }

@router.get("/test")
async def test():
    return {"status": "ok", "message": "Scanner API funcionando"}

@router.get("/quick/{subnet}")
async def quick_scan(subnet: str):
    return {
        "scan_type": "quick",
        "subnet": subnet,
        "devices": [
            {"ip": "192.168.1.1", "mac": "AA:BB:CC:DD:EE:FF", "vendor": "Router"},
            {"ip": "192.168.1.100", "mac": "11:22:33:44:55:66", "vendor": "PC"}
        ],
        "timestamp": datetime.now().isoformat()
    }
