#!/usr/bin/env python3
"""
Prueba completa de la API Nexus Analyzer
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"🧪 {title}")
    print(f"{'='*60}")

def test_endpoint(url, method="GET", data=None):
    """Función genérica para probar endpoints"""
    try:
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, f"Status {response.status_code}: {response.text}"
            
    except Exception as e:
        return False, f"Error: {e}"

def main():
    print("🚀 INICIANDO PRUEBA COMPLETA DE NEXUS ANALYZER API")
    print("=" * 60)
    
    tests = []
    
    # 1. Conexión básica
    print_section("1. CONEXIÓN BÁSICA")
    success, result = test_endpoint(f"{BASE_URL}/")
    if success:
        print(f"✅ Conexión exitosa")
        print(f"   Mensaje: {result.get('message')}")
        print(f"   Status: {result.get('status')}")
        tests.append(("Conexión básica", True))
    else:
        print(f"❌ {result}")
        tests.append(("Conexión básica", False))
    
    # 2. Health check
    print_section("2. HEALTH CHECK")
    success, result = test_endpoint(f"{BASE_URL}/health")
    if success:
        print(f"✅ Health check OK")
        print(f"   Status: {result.get('status')}")
        print(f"   Version: {result.get('version')}")
        tests.append(("Health check", True))
    else:
        print(f"❌ {result}")
        tests.append(("Health check", False))
    
    # 3. Info de API
    print_section("3. INFORMACIÓN DE API")
    success, result = test_endpoint(f"{BASE_URL}/api/info")
    if success:
        print(f"✅ Info obtenida")
        print(f"   Nombre: {result.get('api', {}).get('name')}")
        print(f"   Versión: {result.get('api', {}).get('version')}")
        print(f"   Escaneos: {result.get('statistics', {}).get('scans_performed')}")
        tests.append(("Info API", True))
    else:
        print(f"❌ {result}")
        tests.append(("Info API", False))
    
    # 4. Info del scanner
    print_section("4. INFORMACIÓN DEL SCANNER")
    success, result = test_endpoint(f"{BASE_URL}/api/scanner/")
    if success:
        print(f"✅ Scanner info obtenida")
        print(f"   Módulo: {result.get('module')}")
        print(f"   Disponible: {result.get('available')}")
        print(f"   Endpoints: {len(result.get('endpoints', []))}")
        tests.append(("Scanner info", True))
    else:
        print(f"❌ {result}")
        tests.append(("Scanner info", False))
    
    # 5. Test del scanner
    print_section("5. PRUEBA DEL SCANNER")
    success, result = test_endpoint(f"{BASE_URL}/api/scanner/test")
    if success:
        print(f"✅ Scanner test OK")
        print(f"   Status: {result.get('status')}")
        print(f"   Disponible: {result.get('scanner_available')}")
        tests.append(("Scanner test", True))
    else:
        print(f"❌ {result}")
        tests.append(("Scanner test", False))
    
    # 6. Escaneo rápido (simulado)
    print_section("6. ESCANEO RÁPIDO (SIMULADO)")
    success, result = test_endpoint(f"{BASE_URL}/api/scanner/quick/192.168.1.0/24")
    if success:
        print(f"✅ Escaneo rápido completado")
        print(f"   Subnet: {result.get('subnet')}")
        print(f"   Dispositivos: {result.get('devices_found')}")
        print(f"   Tipo: {result.get('scan_type')}")
        
        devices = result.get('devices', [])
        if devices:
            print(f"\n📱 Dispositivos detectados:")
            for i, device in enumerate(devices[:3], 1):
                print(f"   {i}. {device.get('ip')} - {device.get('vendor')}")
        
        tests.append(("Escaneo rápido", True))
    else:
        print(f"❌ {result}")
        tests.append(("Escaneo rápido", False))
    
    # 7. Búsqueda de vendor
    print_section("7. BÚSQUEDA DE FABRICANTE")
    success, result = test_endpoint(f"{BASE_URL}/api/scanner/vendor/AA:BB:CC:DD:EE:FF")
    if success:
        print(f"✅ Vendor lookup OK")
        print(f"   MAC: {result.get('mac')}")
        print(f"   Fabricante: {result.get('vendor')}")
        print(f"   OUI: {result.get('oui')}")
        tests.append(("Vendor lookup", True))
    else:
        print(f"❌ {result}")
        tests.append(("Vendor lookup", False))
    
    # 8. Escaneo POST (completo)
    print_section("8. ESCANEO COMPLETO (POST)")
    scan_data = {
        "subnet": "192.168.1.0/24",
        "scan_type": "full",
        "export_format": None
    }
    success, result = test_endpoint(f"{BASE_URL}/api/scanner/scan", "POST", scan_data)
    if success:
        print(f"✅ Escaneo POST completado")
        print(f"   Success: {result.get('success')}")
        print(f"   Mensaje: {result.get('message')}")
        print(f"   Dispositivos: {result.get('devices_found')}")
        print(f"   Duración: {result.get('scan_duration')} segundos")
        tests.append(("Escaneo POST", True))
    else:
        print(f"❌ {result}")
        tests.append(("Escaneo POST", False))
    
    # Resumen
    print_section("📊 RESUMEN DE PRUEBAS")
    
    passed = sum(1 for _, success in tests if success)
    total = len(tests)
    
    for test_name, success in tests:
        status = "✅" if success else "❌"
        print(f"   {status} {test_name}")
    
    print(f"\n🎯 Resultado: {passed}/{total} pruebas exitosas")
    
    if passed == total:
        print("🎉 ¡TODAS LAS PRUEBAS PASARON!")
    elif passed >= total * 0.8:
        print("⚠️  La mayoría de pruebas pasaron - Buen estado")
    elif passed >= total * 0.6:
        print("🔧 Algunas pruebas fallaron - Revisar configuración")
    else:
        print("❌ Problemas significativos - Revisar instalación")
    
    print(f"\n🌐 API disponible en: {BASE_URL}")
    print(f"📚 Documentación: {BASE_URL}/api/docs")
    print(f"🔧 Scanner manual: sudo python src/modules/scanner/network_scanner.py")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Prueba interrumpida por el usuario")
        exit(1)
