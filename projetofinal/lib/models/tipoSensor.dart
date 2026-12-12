import 'package:flutter/material.dart';


enum TipoSensor {
  temperatura('temperatura', 'Temperatura', Icons.thermostat, Colors.orange),
  umidade('umidade', 'Umidade', Icons.water_drop, Colors.blue),
  luminosidade('luminosidade', 'Luminosidade', Icons.wb_sunny, Colors.amber),
  ph('ph', 'pH do solo', Icons.science, Colors.green),

 
  desconhecido('desconhecido', 'Outro', Icons.sensors, Colors.indigo);

  const TipoSensor(this.valor, this.rotulo, this.icone, this.cor);

  final String valor; 
  final String rotulo; 
  final IconData icone;
  final Color cor;

  
  static TipoSensor deApi(String? texto) {
    return TipoSensor.values.firstWhere(
      (tipo) => tipo.valor == texto,
      orElse: () => TipoSensor.desconhecido,
    );
  }
    String get unidade => switch (this) {
        TipoSensor.temperatura => '°C',
        TipoSensor.umidade => '%',
        TipoSensor.luminosidade => 'lux',
        TipoSensor.ph => 'pH',
        TipoSensor.desconhecido => '',
      };


  String formatar(num valor) {
    final texto = valor.toStringAsFixed(1).replaceAll('.', ',');
    return unidade.isEmpty ? texto : '$texto $unidade';
  }

 
  static List<TipoSensor> get selecionaveis =>
      TipoSensor.values.where((tipo) => tipo != TipoSensor.desconhecido).toList();
}