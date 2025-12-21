"""
NEXUS ANALYZER API - Archivo principal
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn
import sys
import os

print(f"🚀 Iniciando Nexus Analyzer API desde: {os.getcwd()}")

# ============================================
# CONFIGURAR PATH
# ============================================
# Agregar el directorio backend al sys.path
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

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
# ENDPOINTS BÁSICOS (SIEMPRE FUNCIONAN)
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
        "directory": os.getcwd()
    }

# ============================================
# CARGAR ROUTERS ADICIONALES
# ============================================
try:
    print("🔍 Cargando router scanner...")
    from src.api.routers import scanner
    app.include_router(scanner.router, prefix="/api/scanner", tags=["scanner"])
    print("✅ Router scanner cargado")
    
    # Endpoint para verificar scanner
    @app.get("/api/scanner/status")
    async def scanner_status():
        return {"module": "scanner", "loaded": True}
        
except ImportError as e:
    print(f"⚠️ No se pudo cargar scanner: {e}")
    
    @app.get("/api/scanner")
    async def scanner_fallback():
        return {"error": "Scanner module not available", "detail": str(e)}

# ============================================
# PUNTO DE ENTRADA
# ============================================
if __name__ == "__main__":
    print("=" * 50)
    print("🌐 Servidor: http://localhost:8000")
    print("📚 Docs:    http://localhost:8000/docs")
    print("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
