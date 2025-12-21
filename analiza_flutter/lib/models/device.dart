import 'package:flutter/material.dart';

class NetworkDevice {
  final String ip;
  final String mac;
  final String vendor;
  final String status;
  final DateTime timestamp;

  NetworkDevice({
    required this.ip,
    required this.mac,
    required this.vendor,
    required this.status,
    required this.timestamp,
  });

  factory NetworkDevice.fromJson(Map<String, dynamic> json) {
    return NetworkDevice(
      ip: json['ip'] ?? '',
      mac: json['mac'] ?? '',
      vendor: json['vendor'] ?? 'Unknown',
      status: json['status'] ?? 'unknown',
      timestamp: DateTime.parse(json['timestamp'] ?? DateTime.now().toIso8601String()),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'ip': ip,
      'mac': mac,
      'vendor': vendor,
      'status': status,
      'timestamp': timestamp.toIso8601String(),
    };
  }

  String get icon {
    final vendorLower = vendor.toLowerCase();
    if (vendorLower.contains('apple')) return '🍎';
    if (vendorLower.contains('samsung')) return '📱';
    if (vendorLower.contains('cisco')) return '🌐';
    if (vendorLower.contains('tp-link') || vendorLower.contains('d-link')) return '📶';
    if (vendorLower.contains('raspberry')) return '🟢';
    if (vendorLower.contains('android')) return '🤖';
    return '💻';
  }

  Color get statusColor {
    if (status.toLowerCase() == 'active') return Colors.green;
    return Colors.grey;
  }
}