#!/usr/bin/env python3
import sys
import os

# Configurar path ABSOLUTAMENTE
current_dir = os.getcwd()
sys.path.insert(0, current_dir)

print(f"📁 Directorio: {current_dir}")
print(f"🐍 Path: {sys.path[0]}")

try:
    from src.api.main import app
    print("✅ App importada correctamente")
    
    import uvicorn
    print("🚀 Iniciando servidor...")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
