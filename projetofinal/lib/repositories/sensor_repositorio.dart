import "package:projetofinal/models/sensor_model.dart";
import "package:projetofinal/core/services/api.dart";
import "package:projetofinal/models/tipoSensor.dart";

class SensorRepositorio {
  final ApiClient _api;
  SensorRepositorio(this._api);

  Future<List<Sensor>> listarPorTalhao(int talhaoId) async {
    final resposta = await _api.get('/sensores/?talhao_id=$talhaoId');
    final lista = resposta as List;
    return lista.map((json) => Sensor.fromJson(json)).toList();
  }

  Future<Sensor> criar({
    required int talhaoId,
    required TipoSensor tipo,
    required String identificador,
  }) async {
    final resposta = await _api.post('/sensores/', {
      'talhao_id': talhaoId,
      'tipo': tipo.valor,
      'identificador': identificador,
    });
    return Sensor.fromJson(resposta);
  }

  Future<void> remover(int id) async {
    await _api.delete('/sensores/$id');
  }
}
