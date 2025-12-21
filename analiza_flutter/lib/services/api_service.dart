import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/device.dart';

class ApiService {
  // IMPORTANTE: Para Linux/Web usa localhost
  // Para Android emulador usa 10.0.2.2
  static const String baseUrl = 'http://localhost:8000';
  
  final http.Client client = http.Client();

  Future<bool> checkConnection() async {
    try {
      // Versión sin timeout (compatible)
      final response = await client.get(Uri.parse('$baseUrl/health'));
      return response.statusCode == 200;
    } catch (e) {
      print('Connection error: $e');
      return false;
    }
  }

  Future<Map<String, dynamic>> getApiInfo() async {
    try {
      final response = await client.get(Uri.parse('$baseUrl/api/info'));
      
      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      }
      throw Exception('Failed to get API info');
    } catch (e) {
      throw Exception('API error: $e');
    }
  }

  Future<List<NetworkDevice>> scanNetwork(String subnet) async {
    try {
      final response = await client.post(
        Uri.parse('$baseUrl/api/scanner/scan'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'subnet': subnet,
          'scan_type': 'full',
          'export_format': null,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data['success'] == true) {
          final devices = List<Map<String, dynamic>>.from(data['devices'] ?? []);
          return devices.map((d) => NetworkDevice.fromJson(d)).toList();
        }
      }
      return [];
    } catch (e) {
      throw Exception('Scan failed: $e');
    }
  }

  Future<List<NetworkDevice>> quickScan(String subnet) async {
    try {
      final response = await client.get(
        Uri.parse('$baseUrl/api/scanner/quick/$subnet'),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final devices = List<Map<String, dynamic>>.from(data['devices'] ?? []);
        return devices.map((d) => NetworkDevice.fromJson(d)).toList();
      }
      return [];
    } catch (e) {
      throw Exception('Quick scan failed: $e');
    }
  }

  Future<Map<String, dynamic>> getScannerInfo() async {
    try {
      final response = await client.get(Uri.parse('$baseUrl/api/scanner/'));
      
      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      }
      throw Exception('Failed to get scanner info');
    } catch (e) {
      throw Exception('Scanner info error: $e');
    }
  }

  void dispose() {
    client.close();
  }
}