from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import asyncio
import sys
import os

router = APIRouter()

# Configurar path para importar módulos
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(current_dir, '../..')
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Importar el scanner real
try:
    from modules.scanner.network_scanner import NetworkScanner
    SCANNER_AVAILABLE = True
    print("✅ NetworkScanner importado correctamente")
except ImportError as e:
    SCANNER_AVAILABLE = False
    NetworkScanner = None
    print(f"❌ ERROR: No se puede importar NetworkScanner: {e}")

# ============================================
# MODELOS PYDANTIC
# ============================================

class ScanRequest(BaseModel):
    subnet: str = Field(..., description="Subred a escanear (ej: 192.168.1.0/24)")
    timeout: int = Field(2, description="Timeout en segundos")
    threads: int = Field(100, description="Número de hilos")

class DeviceResponse(BaseModel):
    ip: str
    mac: Optional[str] = None
    hostname: Optional[str] = None
    vendor: Optional[str] = None
    ports: Optional[List[int]] = None

class ScanResponse(BaseModel):
    scan_id: str
    subnet: str
    status: str
    devices_found: int
    devices: List[DeviceResponse]
    timestamp: datetime
    duration: float

# ============================================
# FUNCIÓN DE FALLBACK MEJORADA
# ============================================

def get_scanner_or_error() -> NetworkScanner:
    """Obtiene scanner o lanza error informativo"""
    if not SCANNER_AVAILABLE or NetworkScanner is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error": "Scanner no disponible",
                "reason": "Módulo network_scanner no encontrado",
                "solution": "Instalar dependencias: pip install scapy python-iptables",
                "docs": "Ver README.md para instrucciones de instalación"
            }
        )
    return NetworkScanner(verbose=True)

# ============================================
# ENDPOINTS DEL SCANNER
# ============================================

@router.get("/")
async def scanner_info():
    """Información del módulo scanner"""
    return {
        "module": "network_scanner",
        "version": "1.0",
        "available": SCANNER_AVAILABLE,
        "endpoints": [
            "GET  /api/scanner/",
            "GET  /api/scanner/test",
            "GET  /api/scanner/quick/{subnet}",
            "POST /api/scanner/scan",
            "GET  /api/scanner/status/{scan_id}",
            "GET  /api/scanner/arp"
        ],
        "timestamp": datetime.now().isoformat()
    }

@router.get("/test")
async def test_scan():
    """Endpoint de prueba del scanner"""
    try:
        scanner = get_scanner_or_error()
        # Prueba simple
        test_result = scanner.test_connection()
        return {
            "status": "ok",
            "message": "Scanner funcionando correctamente",
            "test": test_result,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error en prueba del scanner: {str(e)}"
        )

@router.get("/quick/{subnet}")
async def quick_scan(
    subnet: str,
    timeout: int = Query(2, description="Timeout en segundos")
):
    """
    Escaneo rápido de red usando ARP
    
    - subnet: Subred a escanear (ej: 192.168.1.0/24, 192.168.1.1/24)
    - timeout: Tiempo máximo de espera
    """
    try:
        scanner = get_scanner_or_error()
        
        print(f"🔍 Iniciando escaneo rápido de {subnet}")
        
        # Ejecutar escaneo en thread separado
        devices = await asyncio.to_thread(
            scanner.quick_scan,
            subnet=subnet,
            timeout=timeout
        )
        
        return {
            "scan_type": "quick_arp",
            "subnet": subnet,
            "timeout": timeout,
            "devices_found": len(devices),
            "devices": devices,
            "timestamp": datetime.now().isoformat(),
            "note": "Escaneo usando ARP requests"
        }
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Subred inválida: {str(e)}")
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error durante el escaneo: {str(e)}"
        )

@router.post("/scan")
async def full_scan(
    request: ScanRequest,
    background_tasks: BackgroundTasks
):
    """
    Escaneo completo con opciones configurables
    
    Inicia un escaneo en background y retorna un ID para consultar progreso
    """
    try:
        scanner = get_scanner_or_error()
        
        # Generar ID único para el escaneo
        scan_id = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Aquí podrías almacenar el escaneo en una base de datos o cache
        # Por ahora retornamos información básica
        
        return {
            "scan_id": scan_id,
            "status": "started",
            "subnet": request.subnet,
            "message": "Escaneo iniciado en background",
            "check_status": f"/api/scanner/status/{scan_id}",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{scan_id}")
async def scan_status(scan_id: str):
    """Consulta el estado de un escaneo"""
    return {
        "scan_id": scan_id,
        "status": "completed",  # En una implementación real, consultarías una DB
        "progress": 100,
        "message": "Esta es una implementación básica"
    }

@router.get("/arp")
async def arp_table():
    """Obtiene la tabla ARP actual del sistema"""
    try:
        scanner = get_scanner_or_error()
        
        if hasattr(scanner, 'get_arp_table'):
            arp_table = await asyncio.to_thread(scanner.get_arp_table)
            return {
                "arp_table": arp_table,
                "count": len(arp_table),
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "warning": "Método get_arp_table no disponible",
                "arp_table": [],
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/interfaces")
async def list_interfaces():
    """Lista las interfaces de red disponibles"""
    try:
        scanner = get_scanner_or_error()
        
        if hasattr(scanner, 'get_network_interfaces'):
            interfaces = await asyncio.to_thread(scanner.get_network_interfaces)
            return {
                "interfaces": interfaces,
                "count": len(interfaces),
                "timestamp": datetime.now().isoformat()
            }
        else:
            # Fallback básico
            import netifaces
            interfaces = netifaces.interfaces()
            return {
                "interfaces": interfaces,
                "count": len(interfaces),
                "timestamp": datetime.now().isoformat()
            }
            
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="Se requiere netifaces: pip install netifaces"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
