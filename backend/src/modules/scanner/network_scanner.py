"""
NEXUS NETWORK SCANNER v1.0
Escáner de red profesional usando ARP y Scapy
"""
import scapy.all as scapy
import asyncio
import ipaddress
from typing import List, Dict, Optional
from datetime import datetime
import json
import csv
import os
import sys
import time

class NetworkScanner:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.results: List[Dict] = []
        self.stats = {
            'start_time': None,
            'end_time': None,
            'devices_found': 0,
            'scan_duration': 0,
            'subnet': ''
        }
        
    def log(self, message: str):
        """Mensajes de log si verbose está activado"""
        if self.verbose:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] {message}")
    
    def get_network_range(self, subnet: str) -> List[str]:
        """Convierte notación CIDR a lista de IPs"""
        try:
            network = ipaddress.ip_network(subnet, strict=False)
            ips = [str(ip) for ip in network.hosts()]
            self.log(f"📊 Rango calculado: {len(ips)} IPs ({ips[0]} - {ips[-1]})")
            return ips
        except ValueError as e:
            self.log(f"❌ Error en formato de subnet: {e}")
            return []
    
    def scan_sync(self, subnet: str) -> List[Dict]:
        """Escaneo síncrono de red usando ARP"""
        self.log(f"🔍 Iniciando escaneo de {subnet}")
        self.stats['start_time'] = datetime.now()
        self.stats['subnet'] = subnet
        
        try:
            # Crear paquete ARP para el rango completo
            arp_request = scapy.ARP(pdst=subnet)
            broadcast = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")
            packet = broadcast / arp_request
            
            self.log("📡 Enviando solicitudes ARP...")
            
            # Enviar y recibir respuestas con timeout
            answered_list = scapy.srp(packet, timeout=5, verbose=False)[0]
            
            # Procesar resultados
            self.results = []
            for sent, received in answered_list:
                device = {
                    'ip': received.psrc,
                    'mac': received.hwsrc.upper(),
                    'vendor': self.get_vendor(received.hwsrc),
                    'status': 'active',
                    'response_time': 'N/A',
                    'timestamp': datetime.now().isoformat()
                }
                self.results.append(device)
                self.log(f"✅ Encontrado: {device['ip']} ({device['vendor']})")
            
            # Actualizar estadísticas
            self.stats['end_time'] = datetime.now()
            self.stats['devices_found'] = len(self.results)
            self.stats['scan_duration'] = (
                self.stats['end_time'] - self.stats['start_time']
            ).total_seconds()
            
            self.log(f"🎯 Escaneo completado. Dispositivos: {len(self.results)}")
            return self.results
            
        except PermissionError:
            self.log("❌ ERROR: Se necesitan permisos de administrador")
            self.log("💡 Ejecuta con: sudo python scanner.py")
            return []
        except Exception as e:
            self.log(f"❌ Error durante el escaneo: {e}")
            return []
    
    def get_vendor(self, mac_address: str) -> str:
        """Obtiene fabricante de la dirección MAC"""
        try:
            # Quitar separadores y tomar primeros 6 caracteres (OUI)
            mac_clean = mac_address.replace(':', '').replace('-', '').upper()[:6]
            
            # Base de datos simple de fabricantes comunes
            oui_database = {
                '000C29': 'VMware',
                '001C14': 'Apple',
                '0050F2': 'Microsoft',
                '00163E': 'Cisco',
                '001B67': 'TP-Link',
                'F04DA2': 'D-Link',
                'A0F3C1': 'TP-Link',
                'B827EB': 'Raspberry Pi',
                '9C65F9': 'ASUS',
                'D850E6': 'ASUS',
                'C8F650': 'Samsung',
                '14F42A': 'Samsung',
                '885395': 'Apple',
                'F0D1A9': 'Apple',
                '001CBF': 'NETGEAR',
                '001E2A': 'NETGEAR',
                '001B2B': 'Intel',
                '0022FA': 'Intel',
                '001A11': 'Google',
                '38F9D3': 'Google',
                'DC4A3E': 'Hewlett Packard',
                '70B3D5': 'Hewlett Packard',
                '080027': 'PCS Systemtechnik',
                '000D3A': 'Logitech',
                '001D92': 'Logitech',
                '001F20': 'D-Link',
                '14CC20': 'D-Link',
                '0016E6': 'Huawei',
                '7C6097': 'Huawei',
                'C05627': 'Belkin',
                'E0B52D': 'Belkin',
                '001D0E': 'Sony',
                '6C23B9': 'Sony'
            }
            
            vendor = oui_database.get(mac_clean, "Unknown Vendor")
            return vendor
            
        except:
            return "Unknown"
    
    def scan_single(self, ip: str) -> Optional[Dict]:
        """Escanea un solo dispositivo"""
        self.log(f"🎯 Escaneando IP única: {ip}")
        
        try:
            arp_request = scapy.ARP(pdst=ip)
            broadcast = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")
            packet = broadcast / arp_request
            
            answered_list = scapy.srp(packet, timeout=3, verbose=False)[0]
            
            if answered_list:
                sent, received = answered_list[0]
                device = {
                    'ip': received.psrc,
                    'mac': received.hwsrc.upper(),
                    'vendor': self.get_vendor(received.hwsrc),
                    'status': 'active',
                    'timestamp': datetime.now().isoformat()
                }
                self.log(f"✅ {ip} está activo ({device['vendor']})")
                return device
            else:
                self.log(f"❌ {ip} no responde")
                return None
                
        except Exception as e:
            self.log(f"⚠️ Error escaneando {ip}: {e}")
            return None
    
    def export_json(self, filename: str = None):
        """Exporta resultados a JSON"""
        if not self.results:
            self.log("⚠️ No hay resultados para exportar")
            return None
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data/scan_results_{timestamp}.json"
        
        # Asegurar que existe la carpeta data
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        data = {
            'scan_info': {
                'subnet': self.stats.get('subnet', 'unknown'),
                'timestamp': datetime.now().isoformat(),
                'devices_found': len(self.results),
                'scan_duration': self.stats.get('scan_duration', 0)
            },
            'devices': self.results,
            'statistics': self.stats
        }
        
        try:
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            self.log(f"�� JSON exportado: {filename}")
            return filename
        except Exception as e:
            self.log(f"❌ Error exportando JSON: {e}")
            return None
    
    def export_csv(self, filename: str = None):
        """Exporta resultados a CSV"""
        if not self.results:
            self.log("⚠️ No hay resultados para exportar")
            return None
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data/scan_results_{timestamp}.csv"
        
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                if self.results:
                    writer = csv.DictWriter(f, fieldnames=self.results[0].keys())
                    writer.writeheader()
                    writer.writerows(self.results)
            
            self.log(f"📊 CSV exportado: {filename}")
            return filename
        except Exception as e:
            self.log(f"❌ Error exportando CSV: {e}")
            return None
    
    def print_results_table(self):
        """Muestra resultados en formato de tabla"""
        if not self.results:
            print("\n📭 No se encontraron dispositivos")
            return
        
        try:
            from prettytable import PrettyTable
            
            table = PrettyTable()
            table.field_names = ["#", "IP", "MAC", "VENDOR", "STATUS"]
            table.align["VENDOR"] = "l"
            table.max_width["VENDOR"] = 30
            
            for i, device in enumerate(self.results, 1):
                # Emoji según fabricante
                vendor = device['vendor'].lower()
                emoji = "💻"
                
                if 'apple' in vendor: emoji = "🍎"
                elif 'samsung' in vendor: emoji = "📱"
                elif 'cisco' in vendor: emoji = "🌐"
                elif 'tp-link' in vendor or 'd-link' in vendor: emoji = "📶"
                elif 'raspberry' in vendor: emoji = "🟢"
                elif 'google' in vendor: emoji = "🔵"
                elif 'microsoft' in vendor: emoji = "🪟"
                elif 'vmware' in vendor: emoji = "☁️"
                
                vendor_display = f"{emoji} {device['vendor']}"
                
                table.add_row([
                    i,
                    device['ip'],
                    device['mac'],
                    vendor_display,
                    "🟢 ACTIVE"
                ])
            
            print("\n" + "═" * 80)
            print("📡 RESULTADOS DEL ESCANEO DE RED".center(80))
            print("═" * 80)
            print(table)
            
        except ImportError:
            # Fallback si prettytable no está disponible
            self.print_results_simple()
    
    def print_results_simple(self):
        """Muestra resultados simple sin prettytable"""
        print("\n" + "═" * 60)
        print("📡 DISPOSITIVOS ENCONTRADOS")
        print("═" * 60)
        
        for i, device in enumerate(self.results, 1):
            print(f"\n#{i:2d} {device['ip']}")
            print(f"   MAC:    {device['mac']}")
            print(f"   Vendor: {device['vendor']}")
            print(f"   Status: {device['status']}")
    
    def print_statistics(self):
        """Muestra estadísticas del escaneo"""
        print("\n" + "═" * 60)
        print("📊 ESTADÍSTICAS DEL ESCANEO")
        print("═" * 60)
        
        print(f"📅 Fecha:        {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🌐 Subnet:       {self.stats.get('subnet', 'N/A')}")
        print(f"🔍 Dispositivos: {self.stats.get('devices_found', 0)}")
        print(f"⏱️  Duración:     {self.stats.get('scan_duration', 0):.2f} segundos")
        
        if self.stats.get('start_time') and self.stats.get('end_time'):
            start = self.stats['start_time'].strftime('%H:%M:%S')
            end = self.stats['end_time'].strftime('%H:%M:%S')
            print(f"🕐 Inicio/Fin:   {start} → {end}")

def main():
    """Función principal para ejecutar desde línea de comandos"""
    print("\n" + "═" * 60)
    print("🚀 NEXUS NETWORK SCANNER v1.0".center(60))
    print("═" * 60)
    
    # Verificar permisos
    if os.geteuid() != 0:
        print("❌ Se necesitan permisos de administrador (sudo)")
        print("💡 Ejecuta con: sudo python network_scanner.py")
        sys.exit(1)
    
    # Obtener subnet de argumentos o pedirla
    if len(sys.argv) > 1:
        subnet = sys.argv[1]
    else:
        subnet = input("\n🌐 Ingresa subnet a escanear [192.168.1.0/24]: ").strip()
        if not subnet:
            subnet = "192.168.1.0/24"
    
    # Validar formato de subnet
    try:
        ipaddress.ip_network(subnet, strict=False)
    except ValueError:
        print(f"❌ Formato de subnet inválido: {subnet}")
        print("💡 Ejemplos válidos: 192.168.1.0/24, 10.0.0.0/16")
        sys.exit(1)
    
    # Crear y ejecutar escáner
    scanner = NetworkScanner(verbose=True)
    
    print(f"\n🎯 Objetivo: {subnet}")
    print("⏳ Iniciando escaneo...\n")
    
    try:
        # Escanear
        results = scanner.scan_sync(subnet)
        
        if not results:
            print("\n⚠️  No se encontraron dispositivos activos")
            print("   Posibles causas:")
            print("   • La subnet puede estar vacía")
            print("   • Firewall bloqueando respuestas ARP")
            print("   • Dispositivos apagados o fuera de línea")
        else:
            # Mostrar resultados
            scanner.print_results_table()
            scanner.print_statistics()
            
            # Preguntar por exportación
            export = input("\n📤 ¿Exportar resultados? [JSON/CSV/Ambos/N]: ").strip().lower()
            
            if export in ['json', 'j']:
                scanner.export_json()
            elif export in ['csv', 'c']:
                scanner.export_csv()
            elif export in ['ambos', 'a', 'both', 'b']:
                scanner.export_json()
                scanner.export_csv()
            
            print(f"\n💾 Archivos guardados en: {os.path.abspath('data')}/")
        
        print("\n✅ Escaneo finalizado!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Escaneo interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error crítico: {e}")

if __name__ == "__main__":
    main()
