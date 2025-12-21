#!/usr/bin/env python3
"""
Script para probar la API de Nexus Analyzer
"""
import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_health():
    """Probar health check"""
    print("🧪 Probando health check...")
    try:
        response = requests.get(f"{API_BASE}/api/health")
        if response.status_code == 200:
            print(f"✅ Health OK: {response.json()}")
            return True
        else:
            print(f"❌ Health check falló: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ No se pudo conectar a la API: {e}")
        return False

def test_api_info():
    """Probar info de API"""
    print("\n🧪 Probando info de API...")
    try:
        response = requests.get(f"{API_BASE}/api/info")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Info:")
            print(f"   Nombre: {data['api']['name']}")
            print(f"   Versión: {data['api']['version']}")
            print(f"   Escaneos realizados: {data['statistics']['scans_performed']}")
            return True
        else:
            print(f"❌ Info falló: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_scanner_info():
    """Probar info del scanner"""
    print("\n🧪 Probando scanner info...")
    try:
        response = requests.get(f"{API_BASE}/api/scanner/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Scanner Info:")
            print(f"   Módulo: {data['module']}")
            print(f"   Capacidades: {', '.join(data['capabilities'])}")
            return True
        else:
            print(f"❌ Scanner info falló: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_quick_scan():
    """Probar escaneo rápido"""
    print("\n🧪 Probando escaneo rápido...")
    try:
        # Escaneo rápido de subnet pequeña
        subnet = "192.168.1.0/28"  # Solo 14 hosts
        response = requests.get(f"{API_BASE}/api/scanner/scan/quick/{subnet}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Escaneo rápido completado:")
            print(f"   Subnet: {data['subnet']}")
            print(f"   Dispositivos encontrados: {data['devices_found']}")
            print(f"   Hosts escaneados: {data['hosts_scanned']}")
            
            if data['devices']:
                print("\n📱 Dispositivos encontrados:")
                for device in data['devices']:
                    print(f"   • {device['ip']} - {device['vendor']}")
            
            return True
        else:
            print(f"❌ Escaneo falló: {response.status_code}")
            print(f"   Respuesta: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_vendor_lookup():
    """Probar búsqueda de fabricante"""
    print("\n🧪 Probando búsqueda de fabricante...")
    try:
        # MAC de prueba (Apple)
        test_mac = "00:1C:14:00:00:00"
        response = requests.get(f"{API_BASE}/api/scanner/vendor/{test_mac}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Vendor lookup:")
            print(f"   MAC: {data['mac']}")
            print(f"   Fabricante: {data['vendor']}")
            print(f"   OUI: {data['oui']}")
            return True
        else:
            print(f"❌ Vendor lookup falló: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Función principal de prueba"""
    print("🚀 INICIANDO PRUEBAS DE NEXUS ANALYZER API")
    print("═" * 50)
    
    # Primero, verificar que el servidor está corriendo
    print("\n1. Verificando conexión con la API...")
    
    tests = [
        ("Health Check", test_health),
        ("API Info", test_api_info),
        ("Scanner Info", test_scanner_info),
        ("Vendor Lookup", test_vendor_lookup),
        ("Quick Scan", test_quick_scan),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 {test_name}:")
        if test_func():
            passed += 1
    
    print("\n" + "═" * 50)
    print(f"📊 RESULTADOS: {passed}/{total} pruebas pasadas")
    
    if passed == total:
        print("🎉 ¡Todas las pruebas pasaron!")
    else:
        print("⚠️  Algunas pruebas fallaron")
    
    print("\n🌐 API disponible en: http://localhost:8000")
    print("�� Documentación: http://localhost:8000/api/docs")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
