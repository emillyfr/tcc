import 'package:flutter/material.dart';

// Os valores de texto (primeiro argumento) precisam ser IGUAIS aos do enum
// TipoSensor do backend (modelos/sensor.py).
enum TipoSensor {
  temperatura('temperatura', 'Temperatura', Icons.thermostat, Colors.orange),
  umidade('umidade', 'Umidade', Icons.water_drop, Colors.blue),
  luminosidade('luminosidade', 'Luminosidade', Icons.wb_sunny, Colors.amber),
  ph('ph', 'pH do solo', Icons.science, Colors.green),

  // Só existe no app: usado quando o servidor devolve um tipo antigo ou
  // desconhecido. Não aparece na lista de escolha e nunca é enviado.
  desconhecido('desconhecido', 'Outro', Icons.sensors, Colors.indigo);

  const TipoSensor(this.valor, this.rotulo, this.icone, this.cor);

  final String valor; // o que vai e volta na API
  final String rotulo; // o que aparece na tela
  final IconData icone;
  final Color cor;

  // Converte o texto vindo da API; se não reconhecer, não quebra a tela.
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

  // Valor pronto para a tela: 1 casa decimal, vírgula e unidade.
  String formatar(num valor) {
    final texto = valor.toStringAsFixed(1).replaceAll('.', ',');
    return unidade.isEmpty ? texto : '$texto $unidade';
  }

  // Opções oferecidas no formulário
  static List<TipoSensor> get selecionaveis =>
      TipoSensor.values.where((tipo) => tipo != TipoSensor.desconhecido).toList();
}