class Medicao {
  final int id;
  final int sensorId;
  final double valor;
  final DateTime dataHora;

  Medicao({
    required this.id,
    required this.sensorId,
    required this.valor,
    required this.dataHora,
  });

  factory Medicao.fromJson(Map<String, dynamic> json) {
    return Medicao(
      id: json['id_'] ?? json['id'],
      sensorId: json['sensor_id'],
      valor: json['valor'] is String
          ? double.parse(json['valor'])
          : (json['valor'] as num).toDouble(),
      dataHora: DateTime.parse(json['data_hora']),
    );
  }
}
