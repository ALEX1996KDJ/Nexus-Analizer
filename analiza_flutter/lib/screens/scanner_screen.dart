import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../models/device.dart';

class ScannerScreen extends StatefulWidget {
  const ScannerScreen({super.key});

  @override
  State<ScannerScreen> createState() => _ScannerScreenState();
}

class _ScannerScreenState extends State<ScannerScreen> {
  final ApiService _apiService = ApiService();
  List<NetworkDevice> _devices = [];
  bool _isLoading = false;
  bool _apiConnected = false;
  String _subnet = '192.168.1.0/24';
  String _statusMessage = 'Presiona ESCANEAR para comenzar';

  @override
  void initState() {
    super.initState();
    _checkApiConnection();
  }

  Future<void> _checkApiConnection() async {
    setState(() {
      _statusMessage = 'Conectando con la API...';
    });
    
    final connected = await _apiService.checkConnection();
    
    setState(() {
      _apiConnected = connected;
      _statusMessage = connected 
          ? 'API conectada. Listo para escanear.'
          : 'No se pudo conectar con la API. Asegúrate de que el servidor esté ejecutándose.';
    });
  }

  Future<void> _performScan() async {
    if (_isLoading || !_apiConnected) return;
    
    setState(() {
      _isLoading = true;
      _devices.clear();
      _statusMessage = 'Escaneando red $_subnet...';
    });

    try {
      final devices = await _apiService.quickScan(_subnet);
      
      setState(() {
        _devices = devices;
        _statusMessage = devices.isEmpty
            ? 'No se encontraron dispositivos en $_subnet'
            : 'Encontrados ${devices.length} dispositivos';
      });
    } catch (e) {
      setState(() {
        _statusMessage = 'Error: $e';
      });
      _showErrorSnackbar('Error durante el escaneo: $e');
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  void _showErrorSnackbar(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
        duration: const Duration(seconds: 3),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Nexus Network Analyzer'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _checkApiConnection,
            tooltip: 'Reconectar con API',
          ),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Tarjeta de estado
            Card(
              elevation: 3,
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(
                          _apiConnected ? Icons.check_circle : Icons.error,
                          color: _apiConnected ? Colors.green : Colors.red,
                          size: 24,
                        ),
                        const SizedBox(width: 10),
                        Text(
                          _apiConnected ? 'API Conectada' : 'API No disponible',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 16,
                            color: _apiConnected ? Colors.green : Colors.red,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(
                      _statusMessage,
                      style: const TextStyle(color: Colors.grey),
                    ),
                  ],
                ),
              ),
            ),
            
            const SizedBox(height: 20),
            
            // Controles de escaneo
            Card(
              elevation: 3,
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  children: [
                    TextField(
                      decoration: const InputDecoration(
                        labelText: 'Subnet a escanear',
                        hintText: '192.168.1.0/24',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.network_check),
                      ),
                      onChanged: (value) => _subnet = value,
                      controller: TextEditingController(text: _subnet),
                    ),
                    
                    const SizedBox(height: 16),
                    
                    ElevatedButton(
                      onPressed: _isLoading ? null : _performScan,
                      style: ElevatedButton.styleFrom(
                        minimumSize: const Size(double.infinity, 50),
                        backgroundColor: Colors.blue[900],
                        foregroundColor: Colors.white,
                      ),
                      child: _isLoading
                          ? const Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                CircularProgressIndicator(color: Colors.white),
                                SizedBox(width: 12),
                                Text('ESCANEANDO...'),
                              ],
                            )
                          : const Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(Icons.search),
                                SizedBox(width: 10),
                                Text('ESCANEAR RED', style: TextStyle(fontSize: 16)),
                              ],
                            ),
                    ),
                  ],
                ),
              ),
            ),
            
            const SizedBox(height: 20),
            
            // Resultados
            Expanded(
              child: _devices.isEmpty
                  ? Center(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(
                            Icons.devices_other,
                            size: 80,
                            color: Colors.grey[300],
                          ),
                          const SizedBox(height: 20),
                          Text(
                            _statusMessage,
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              fontSize: 16,
                              color: Colors.grey,
                            ),
                          ),
                          if (!_apiConnected)
                            TextButton(
                              onPressed: _checkApiConnection,
                              child: const Text('Reintentar conexión'),
                            ),
                        ],
                      ),
                    )
                  : ListView.builder(
                      itemCount: _devices.length,
                      itemBuilder: (context, index) {
                        final device = _devices[index];
                        return Card(
                          margin: const EdgeInsets.only(bottom: 10),
                          child: ListTile(
                            leading: CircleAvatar(
                              backgroundColor: Colors.blue[50],
                              child: Text(
                                device.icon,
                                style: const TextStyle(fontSize: 20),
                              ),
                            ),
                            title: Text(
                              device.ip,
                              style: const TextStyle(
                                fontWeight: FontWeight.bold,
                                fontSize: 16,
                              ),
                            ),
                            subtitle: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text('MAC: ${device.mac}'),
                                Text('Fabricante: ${device.vendor}'),
                                Text(
                                  'Estado: ${device.status}',
                                  style: TextStyle(
                                    color: device.statusColor,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                              ],
                            ),
                            trailing: const Icon(Icons.chevron_right),
                            onTap: () {
                              // TODO: Navegar a detalles del dispositivo
                            },
                          ),
                        );
                      },
                    ),
            ),
          ],
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: _performScan,
        backgroundColor: Colors.blue[900],
        foregroundColor: Colors.white,
        child: const Icon(Icons.search),
        tooltip: 'Escanear red',
      ),
    );
  }

  @override
  void dispose() {
    _apiService.dispose();
    super.dispose();
  }
}