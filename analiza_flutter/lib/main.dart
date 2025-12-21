import 'package:flutter/material.dart';
import 'screens/scanner_screen.dart';

void main() {
  runApp(const NexusAnalyzerApp());
}

class NexusAnalyzerApp extends StatelessWidget {
  const NexusAnalyzerApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Nexus Analyzer',
      theme: ThemeData(
        primarySwatch: Colors.blue,
        useMaterial3: true,
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFF1A237E),
          foregroundColor: Colors.white,
        ),
      ),
      home: const ScannerScreen(),
      debugShowCheckedModeBanner: false,
    );
  }
}
