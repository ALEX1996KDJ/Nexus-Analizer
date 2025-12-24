"""
NEXUS ANALYZER API - Archivo principal CORREGIDO
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn
import sys
import os

print(f"🚀 Iniciando Nexus Analyzer API desde: {os.getcwd()}")

# ============================================

# ============================================
# El directorio actual es donde está main.py
current_dir = os.path.dirname(os.path.abspath(__file__))
print(f"📁 Directorio actual del script: {current_dir}")

# Agregar el directorio src al path
src_dir = os.path.join(current_dir, '..')
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)
    print(f"📂 Añadido al path: {src_dir}")

# ============================================
# CREAR APLICACIÓN
# ============================================
app = FastAPI(
    title="Nexus Analyzer API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS para Flutter
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# ENDPOINTS BÁSICOS
# ============================================
@app.get("/")
async def root():
    return {
        "message": "🚀 Nexus Analyzer API v1.0",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "nexus-api"}

@app.get("/api/info")
async def api_info():
    import platform
    return {
        "name": "Nexus Analyzer",
        "python": sys.version,
        "platform": platform.platform(),
        "directory": os.getcwd(),
        "paths": sys.path[:3]  # Mostrar primeros 3 paths
    }

# ============================================
# IMPORTAR Y CONFIGURAR ROUTER SCANNER
# ============================================
print("\n🔍 Intentando cargar módulos...")

# Método 1: Importar directamente (más confiable)
try:
    print("1. Intentando import directo...")
    from api.routers.scanner import router as scanner_router
    app.include_router(scanner_router, prefix="/api/scanner", tags=["scanner"])
    print("✅ Scanner cargado vía import directo")
    
except ImportError as e1:
    print(f"❌ Error import directo: {e1}")
    
    # Método 2: Importar con path absoluto
    try:
        print("2. Intentando import con path absoluto...")
        import importlib.util
        
        scanner_path = os.path.join(current_dir, "routers", "scanner.py")
        print(f"   Buscando en: {scanner_path}")
        
        if os.path.exists(scanner_path):
            spec = importlib.util.spec_from_file_location("scanner", scanner_path)
            scanner_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(scanner_module)
            
            app.include_router(scanner_module.router, prefix="/api/scanner", tags=["scanner"])
            print("✅ Scanner cargado vía path absoluto")
        else:
            print(f"❌ Archivo no encontrado: {scanner_path}")
            
    except Exception as e2:
        print(f"❌ Error path absoluto: {e2}")
        
        # Fallback: Crear endpoints básicos
        @app.get("/api/scanner")
        async def scanner_fallback():
            return {
                "error": "Scanner module not loaded",
                "detail": f"Import directo: {e1}\nPath absoluto: {e2}",
                "solution": "Verificar que src/api/routers/scanner.py existe"
            }

# ============================================
# ENDPOINTS DE DIAGNÓSTICO (SIEMPRE DISPONIBLES)
# ============================================
@app.get("/api/diagnostic")
async def diagnostic():
    """Endpoint de diagnóstico del sistema"""
    import platform
    import subprocess
    
    # Verificar si scanner.py existe
    scanner_path = os.path.join(current_dir, "routers", "scanner.py")
    scanner_exists = os.path.exists(scanner_path)
    
    # Verificar imports
    imports_status = {}
    try:
        import scapy
        imports_status["scapy"] = "✅"
    except ImportError:
        imports_status["scapy"] = "❌"
        
    return {
        "timestamp": datetime.now().isoformat(),
        "system": {
            "python": sys.version,
            "platform": platform.platform(),
            "cwd": os.getcwd(),
            "script_dir": current_dir
        },
        "paths": sys.path[:5],
        "files": {
            "scanner_py": scanner_exists,
            "scanner_path": scanner_path
        },
        "imports": imports_status,
        "api_endpoints": [
            "/",
            "/health", 
            "/api/info",
            "/api/diagnostic",
            "/api/scanner/",
            "/docs",
            "/redoc"
        ]
    }

# ============================================
# PUNTO DE ENTRADA
# ============================================
if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("🌐 Servidor: http://localhost:8000")
    print("📚 Docs:    http://localhost:8000/docs")
    print("🔍 Diagnostic: http://localhost:8000/api/diagnostic")
    print("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)