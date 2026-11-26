import "package:projetofinal/models/propriedade_model.dart";
import "package:projetofinal/core/services/api.dart";
class PropriedadeRepositorio {
  final ApiClient _api;
  PropriedadeRepositorio(this._api);

  Future<List<Propriedade>> listar() async {
    final resposta = await _api.get('/propriedades/');
    final lista = resposta as List;
    return lista.map((json) => Propriedade.fromJson(json)).toList();
  }

  Future<Propriedade> criar({required String nome, String? localizacao}) async {
    final resposta = await _api.post('/propriedades/', {
      'nome': nome,
      'localizacao': ?localizacao,
    });
    return Propriedade.fromJson(resposta);
  }

  Future<Propriedade> atualizar(int id, {String? nome, String? localizacao}) async {
    final resposta = await _api.put('/propriedades/$id', {
      'nome': ?nome,
      'localizacao': ?localizacao,
    });
    return Propriedade.fromJson(resposta);
  }

  Future<void> remover(int id) async {
    await _api.delete('/propriedades/$id');
  }


  Future<Propriedade> renomear(int id, String nome) async {
    final resposta = await _api.patch('/propriedades/$id', {'nome': nome});
    return Propriedade.fromJson(resposta);
  }
}