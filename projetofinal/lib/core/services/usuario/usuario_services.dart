import "package:projetofinal/core/network/response_types/response.dart";
import "package:projetofinal/models/usuario_model.dart";



abstract class UsuarioServices {
  Future<({Response result, List<UsuarioModel> usuario})> getUsers();
  Future<({Response result, UsuarioModel? usuario})> createUser(
      UsuarioModel usuario);
  Future<({Response result, UsuarioModel? usuario})> updateUser(
      int id, UsuarioModel usuario);
  Future<({Response result, bool success})> deleteUser(int id);
  Future<({Response result, UsuarioModel? usuario})> getUser(int id);
}
