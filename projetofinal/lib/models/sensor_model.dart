import 'package:projetofinal/models/tipoSensor.dart';

class Sensor {
  final int id;
  final int talhaoId;
  final TipoSensor tipo;
  final String identificador;
 

  Sensor({
    required this.id,
    required this.talhaoId,
    required this.tipo,
    required this.identificador,
  });

  factory Sensor.fromJson(Map<String, dynamic> json) {
    return Sensor(
      id: json['id_'] ?? json['id'],
      talhaoId: json['talhao_id'],
      tipo: TipoSensor.deApi(json['tipo']),
      identificador: json['identificador'],
    );
  }

  Map<String, dynamic> paraCriar() {
    return {
      'talhao_id': talhaoId,
      'tipo': tipo,
      'identificador': identificador,
    };
  }
}
