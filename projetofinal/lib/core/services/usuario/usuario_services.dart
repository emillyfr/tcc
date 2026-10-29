import "package:projetofinal/core/network/response_types/response.dart";
import "package:projetofinal/models/usuario_model.dart";




abstract class UsuarioServices {
  Future<({Response result, List<Usuario> usuario})> getUsers();
  Future<({Response result, Usuario? usuario})> createUser(
      Usuario usuario);
  Future<({Response result, Usuario? usuario})> updateUser(
      int id, Usuario usuario);
  Future<({Response result, bool success})> deleteUser(int id);
  Future<({Response result, Usuario? usuario})> getUser(int id);
}
