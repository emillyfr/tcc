import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:projetofinal/screens/sensor/sensor_screen.dart';
import 'package:projetofinal/widgets/quadro_card.dart';
import 'package:projetofinal/widgets/sensor_card.dart';

class Dashboard_screen extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'DashBoard',
          style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
        ),
        backgroundColor: Colors.indigo,
      ),

      body: Column(
        mainAxisAlignment: MainAxisAlignment.start,
        children: [
          const TopPanel(
            status: "Sistema online",
            mensagem: "Todos os sensores estão enviando dados.",
          ),

          const SizedBox(height: 20),

          Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                SensorCard(
                  titulo: "Sensor 1",
                  icone: Icons.wb_cloudy,
                  cor: Colors.indigoAccent,
                  onTap: () => {_abrirDetalhes(context, "Sensor 1")},
                ),
                const SizedBox(height: 16),
                SensorCard(
                  titulo: "Sensor 2",
                  icone: Icons.wb_sunny,
                  cor: Colors.indigoAccent,
                  onTap: () => {},
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  

  void _abrirDetalhes(BuildContext context, String nomeSensor) {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => SensorScreen(titulo: nomeSensor)),
    );
  }
}
