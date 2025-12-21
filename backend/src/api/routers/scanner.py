"""
Router para el módulo de escaneo de red
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
import asyncio
import sys
import os

router = APIRouter()

# ============================================
# CONFIGURACIÓN E IMPORTS
# ============================================

# Configurar path para importar módulos
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(current_dir, '../..')
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Intentar importar el scanner real
try:
    from modules.scanner.network_scanner import NetworkScanner
    SCANNER_AVAILABLE = True
    print("✅ NetworkScanner importado correctamente")
except ImportError as e:
    print(f"⚠️ Error importando NetworkScanner: {e}")
    SCANNER_AVAILABLE = False
    
    # Clase dummy para desarrollo
    class NetworkScanner:
        def __init__(self, verbose=False):
            self.verbose = verbose
            self.stats = {}
            print(f"[DEV] Scanner dummy creado")
        
        def scan_sync(self, subnet):
            """Escaneo simulado para desarrollo"""
            print(f"[DEV] Escaneando {subnet} (simulado)")
            return [
                {
                    "ip": "192.168.1.1",
                    "mac": "AA:BB:CC:DD:EE:FF",
                    "vendor": "Router (TP-Link)",
                    "status": "active",
                    "timestamp": datetime.now().isoformat()
                },
                {
                    "ip": "192.168.1.100", 
                    "mac": "11:22:33:44:55:66",
                    "vendor": "Laptop (Dell)",
                    "status": "active",
                    "timestamp": datetime.now().isoformat()
                },
                {
                    "ip": "192.168.1.150",
                    "mac": "77:88:99:AA:BB:CC",
                    "vendor": "Smartphone (Samsung)",
                    "status": "active", 
                    "timestamp": datetime.now().isoformat()
                }
            ]
        
        def scan_single(self, ip):
            """Escaneo individual simulado"""
            print(f"[DEV] Escaneando {ip} (simulado)")
            return {
                "ip": ip,
                "mac": "00:11:22:33:44:55",
                "vendor": "Test Device",
                "status": "active",
                "timestamp": datetime.now().isoformat()
            }
        
        def get_vendor(self, mac):
            """Obtener vendor simulado"""
            vendors = {
                "AA:BB:CC": "TP-Link",
                "11:22:33": "Dell",
                "77:88:99": "Samsung",
                "00:11:22": "Test Vendor"
            }
            prefix = mac.upper().replace(':', '')[:6]
            return vendors.get(prefix, "Unknown Vendor")

# ============================================
# MODELOS PYDANTIC
# ============================================

class ScanRequest(BaseModel):
    subnet: str = Field(
        default="192.168.1.0/24",
        description="Subnet a escanear en formato CIDR",
        examples=["192.168.1.0/24", "10.0.0.0/16", "192.168.0.0/24"]
    )
    scan_type: str = Field(
        default="full",
        description="Tipo de escaneo",
        enum=["full", "quick", "single"]
    )
    export_format: Optional[str] = Field(
        default=None,
        description="Formato de exportación",
        enum=["json", "csv", "both", None]
    )

class DeviceResponse(BaseModel):
    ip: str
    mac: str
    vendor: str
    status: str
    timestamp: str

class ScanResponse(BaseModel):
    success: bool
    message: str
    subnet: str
    scan_type: str
    devices_found: int
    devices: List[DeviceResponse]
    scan_duration: Optional[float] = None
    export_paths: Optional[Dict] = None
    timestamp: str

# ============================================
# ENDPOINTS DEL SCANNER
# ============================================

@router.get("/", response_model=Dict)
async def get_scanner_info():
    """Información del módulo de escaneo"""
    return {
        "module": "network_scanner",
        "version": "1.0",
        "available": SCANNER_AVAILABLE,
        "description": "Módulo de escaneo de red usando ARP",
        "capabilities": [
            "Escaneo de subnet completa",
            "Escaneo de IP individual",
            "Detección de fabricante por MAC",
            "Exportación a JSON/CSV"
        ],
        "endpoints": [
            {"method": "GET", "path": "/api/scanner/", "description": "Información del módulo"},
            {"method": "POST", "path": "/api/scanner/scan", "description": "Escaneo completo"},
            {"method": "GET", "path": "/api/scanner/quick/{subnet}", "description": "Escaneo rápido"},
            {"method": "GET", "path": "/api/scanner/single/{ip}", "description": "Escaneo individual"},
            {"method": "GET", "path": "/api/scanner/vendor/{mac}", "description": "Buscar fabricante"},
            {"method": "GET", "path": "/api/scanner/test", "description": "Endpoint de prueba"}
        ],
        "default_subnet": "192.168.1.0/24",
        "requires_sudo": True
    }

@router.post("/scan", response_model=ScanResponse)
async def scan_network(
    request: ScanRequest,
    background_tasks: BackgroundTasks
):
    """
    Realiza un escaneo de red
    
    - **subnet**: Red a escanear (ej: 192.168.1.0/24)
    - **scan_type**: Tipo de escaneo (full, quick, single)
    - **export_format**: Formato para exportar resultados
    """
    try:
        # Validar que el scanner esté disponible
        if not SCANNER_AVAILABLE:
            raise HTTPException(
                status_code=503,
                detail="Scanner module not available. Running in development mode."
            )
        
        # Crear scanner
        scanner = NetworkScanner(verbose=False)
        
        # Realizar escaneo según tipo
        start_time = datetime.now()
        
        if request.scan_type == "single":
            # Escanear solo una IP (primera de la subnet)
            import ipaddress
            try:
                network = ipaddress.ip_network(request.subnet, strict=False)
                hosts = list(network.hosts())
                ip_to_scan = str(hosts[0]) if hosts else request.subnet.split('/')[0]
            except:
                ip_to_scan = request.subnet.split('/')[0]
            
            device = scanner.scan_single(ip_to_scan)
            devices = [device] if device else []
            
        elif request.scan_type == "quick":
            # Escaneo rápido (solo primeros 20 hosts)
            devices = scanner.scan_sync(request.subnet)
            devices = devices[:20]  # Limitar para quick scan
            
        else:  # full
            # Escaneo completo
            devices = scanner.scan_sync(request.subnet)
        
        scan_duration = (datetime.now() - start_time).total_seconds()
        
        # Preparar respuesta
        response_data = {
            "success": True,
            "message": f"Escaneo {request.scan_type} completado exitosamente",
            "subnet": request.subnet,
            "scan_type": request.scan_type,
            "devices_found": len(devices),
            "devices": devices,
            "scan_duration": scan_duration,
            "timestamp": datetime.now().isoformat()
        }
        
        # Exportar si se solicita
        if request.export_format and devices:
            export_paths = {}
            
            if request.export_format in ["json", "both"]:
                json_path = f"data/scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                import json
                os.makedirs("data", exist_ok=True)
                with open(json_path, 'w') as f:
                    json.dump({
                        "scan_info": response_data,
                        "devices": devices
                    }, f, indent=2)
                export_paths["json"] = json_path
            
            if request.export_format in ["csv", "both"]:
                csv_path = f"data/scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                import csv
                os.makedirs("data", exist_ok=True)
                if devices:
                    with open(csv_path, 'w', newline='') as f:
                        writer = csv.DictWriter(f, fieldnames=devices[0].keys())
                        writer.writeheader()
                        writer.writerows(devices)
                    export_paths["csv"] = csv_path
            
            if export_paths:
                response_data["export_paths"] = export_paths
        
        # Actualizar estadísticas globales (si estamos en el contexto de la app)
        try:
            from src.api.main import app_state
            app_state.scans_performed += 1
            app_state.devices_found += len(devices)
        except:
            pass
        
        return ScanResponse(**response_data)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error durante el escaneo: {str(e)}"
        )

@router.get("/quick/{subnet}", response_model=ScanResponse)
async def quick_scan(subnet: str):
    """Escaneo rápido de una subnet (limitado a 10 dispositivos)"""
    try:
        scanner = NetworkScanner(verbose=False)
        devices = scanner.scan_sync(subnet)
        
        # Limitar para quick scan
        limited_devices = devices[:10]
        
        return ScanResponse(
            success=True,
            message=f"Escaneo rápido completado. Mostrando 10 de {len(devices)} dispositivos",
            subnet=subnet,
            scan_type="quick",
            devices_found=len(devices),
            devices=limited_devices,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/single/{ip}")
async def scan_single_ip(ip: str):
    """Escanea un solo dispositivo por IP"""
    try:
        # Validar formato de IP
        import ipaddress
        ipaddress.ip_address(ip)
        
        scanner = NetworkScanner(verbose=False)
        device = scanner.scan_single(ip)
        
        if device:
            return {
                "success": True,
                "found": True,
                "device": device,
                "message": f"Dispositivo {ip} encontrado"
            }
        else:
            return {
                "success": True,
                "found": False,
                "device": None,
                "message": f"Dispositivo {ip} no responde o no existe"
            }
            
    except ValueError:
        raise HTTPException(status_code=400, detail="Dirección IP inválida")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/vendor/{mac}")
async def get_vendor_by_mac(mac: str):
    """Obtiene el fabricante de una dirección MAC"""
    try:
        scanner = NetworkScanner(verbose=False)
        vendor = scanner.get_vendor(mac)
        
        return {
            "mac": mac.upper(),
            "vendor": vendor,
            "oui": mac.upper().replace(':', '')[:6],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/test")
async def test_scanner():
    """Endpoint de prueba del scanner"""
    return {
        "status": "ok",
        "message": "Scanner API funcionando correctamente",
        "scanner_available": SCANNER_AVAILABLE,
        "timestamp": datetime.now().isoformat(),
        "test_data": [
            {"ip": "192.168.1.1", "mac": "AA:BB:CC:DD:EE:FF", "vendor": "Router"},
            {"ip": "192.168.1.100", "mac": "11:22:33:44:55:66", "vendor": "PC de escritorio"},
            {"ip": "192.168.1.150", "mac": "77:88:99:AA:BB:CC", "vendor": "Smartphone"}
        ]
    }

@router.get("/history")
async def get_scan_history():
    """Obtiene historial de escaneos guardados"""
    import glob
    import json
    import os
    
    if not os.path.exists("data"):
        return {"history": [], "message": "No hay datos guardados"}
    
    scan_files = sorted(glob.glob("data/scan_*.json"), reverse=True)[:5]
    history = []
    
    for file_path in scan_files:
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                history.append({
                    "file": os.path.basename(file_path),
                    "timestamp": data.get("scan_info", {}).get("timestamp"),
                    "subnet": data.get("scan_info", {}).get("subnet"),
                    "devices_found": data.get("scan_info", {}).get("devices_found"),
                    "size_kb": os.path.getsize(file_path) / 1024
                })
        except:
            continue
    
    return {
        "total_files": len(glob.glob("data/scan_*.json")),
        "recent_scans": history
    }

# ============================================
# ENDPOINTS DE MONITOREO
# ============================================

@router.get("/status")
async def scanner_status():
    """Estado del módulo de escaneo"""
    return {
        "module": "network_scanner",
        "status": "active" if SCANNER_AVAILABLE else "development_mode",
        "requires_root": True,
        "last_updated": datetime.now().isoformat(),
        "capabilities": {
            "arp_scan": True,
            "vendor_lookup": True,
            "export_json": True,
            "export_csv": True
        }
    }
