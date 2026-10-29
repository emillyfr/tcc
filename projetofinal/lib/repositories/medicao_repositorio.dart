import "package:projetofinal/models/medicao_model.dart";
import "package:projetofinal/core/services/api.dart";

class MedicaoRepositorio {
  final ApiClient _api;
  MedicaoRepositorio(this._api);

 
  Future<List<Medicao>> listarPorSensor(int sensorId, {int limite = 100}) async {
    final resposta = await _api.get('/medicoes/?sensor_id=$sensorId&limite=$limite');
    final lista = resposta as List;
    return lista.map((json) => Medicao.fromJson(json)).toList();
  }
   Future<Medicao?> buscarUltima(int sensorId) async {
    final medicoes = await listarPorSensor(sensorId, limite: 1);
    return medicoes.isEmpty ? null : medicoes.first;
  }
}
