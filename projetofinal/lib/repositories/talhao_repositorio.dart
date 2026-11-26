import "package:projetofinal/models/talhao_model.dart";
import "package:projetofinal/core/services/api.dart";

class TalhaoRepositorio {
  final ApiClient _api;
  TalhaoRepositorio(this._api);

   Future<List<Talhao>> listarTodos() async {
    final resposta = await _api.get('/talhoes/');
    final lista = resposta as List;
    return lista.map((json) => Talhao.fromJson(json)).toList();
  }

  Future<List<Talhao>> listarPorPropriedade(int propriedadeId) async {
    final resposta = await _api.get('/talhoes/?propriedade_id=$propriedadeId');
    final lista = resposta as List;
    return lista.map((json) => Talhao.fromJson(json)).toList();
  }

  Future<Talhao> criar({required int propriedadeId, required String nome}) async {
    final resposta = await _api.post('/talhoes/', {
      'propriedade_id': propriedadeId,
      'nome': nome,
    });
    return Talhao.fromJson(resposta);
  }

  Future<void> remover(int id) async {
    await _api.delete('/talhoes/$id');
  }

  Future<Talhao> renomear(int id, String nome) async {
    final resposta = await _api.patch('/talhoes/$id', {'nome': nome});
    return Talhao.fromJson(resposta);
}
}
