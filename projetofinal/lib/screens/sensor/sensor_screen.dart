import 'package:flutter/material.dart';

class SensorScreen extends StatelessWidget {
  final String titulo;

  const SensorScreen({required this.titulo});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          titulo,
          style: const TextStyle(
            fontSize: 22,
            fontWeight: FontWeight.bold,
            color: Colors.white,
            letterSpacing: 1.2,
          ),
        ),
        backgroundColor: Colors.indigo,
        elevation: 0,
      ),

      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildInfoCard(
              "Temperatura Atual",
              "24°C",
              Icons.thermostat,
              Colors.orange,
            ),
            const SizedBox(height: 16),
            _buildInfoCard(
              "Umidade do Solo",
              "65%",
              Icons.water_drop,
              Colors.blue,
            ),
            const SizedBox(height: 16),
            _buildInfoCard(
              "Última Leitura",
              "Há 5 minutos",
              Icons.access_time,
              Colors.grey,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoCard(String label, String valor, IconData icone, Color cor) {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Row(
          children: [
            CircleAvatar(
              backgroundColor: cor.withOpacity(0.1),
              child: Icon(icone, color: cor),
            ),
            const SizedBox(width: 20),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  label,
                  style: TextStyle(fontSize: 14, color: Colors.grey.shade600),
                ),
                Text(
                  valor,
                  style: const TextStyle(
                    fontSize: 22,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
