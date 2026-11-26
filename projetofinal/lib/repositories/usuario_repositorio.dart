import "package:projetofinal/models/usuario_model.dart";
import "package:projetofinal/core/services/api.dart";

class UsuarioRepositorio {
  final ApiClient _api;
  UsuarioRepositorio(this._api);

  Future<Usuario> login(String email, String senha) async {
    final resposta = await _api.post('/usuarios/login', {
      'email': email,
      'senha': senha,
    });

    await _api.definirToken(
      resposta['token'] as String,
      refreshToken: resposta['refresh_token'] as String?,
    );
    return Usuario.fromJson(resposta['usuario']);
  }

  Future<Usuario> cadastrar({
    required String nome,
    required String email,
    required String senha,
  }) async {
    final resposta = await _api.post('/usuarios/', {
      'nome': nome,
      'email': email,
      'senha': senha,
    });
    return Usuario.fromJson(resposta);
  }

  Future<void> logout() async {
    await _api.encerrarSessao();
  }
}