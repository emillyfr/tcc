import 'package:dio/dio.dart' hide Response;
import 'package:projetofinal/core/network/response_types/response.dart';
import 'package:projetofinal/core/services/usuario/usuario_services.dart';
import 'package:projetofinal/models/usuario_model.dart';
const String _baseUrl = "http://10.0.2.2:8000";

class UsuarioServiceApi implements UsuarioServices {
   final Dio client = Dio(BaseOptions(baseUrl: "$_baseUrl/usuarios"));

  @override
  Future<({Response result, List<Usuario> usuario})> getUsers() async {
    final result = await client.get("");
    final data = result.data as List;
    final usuarios = data.map((u) => Usuario.fromJson(u)).toList();
    return (usuario: usuarios, result: const Success());
  }

  @override
  Future<({Response result, Usuario? usuario})> createUser(Usuario usuario,) async {
    final result = await client.post("", data: usuario.toJson());

    if(result.statusCode ==201){
      return (usuario: usuario, result: const Success());
    }
    return (usuario: null, result: const GeneralFailure(message: "Erro idefinido"));
  }

  @override
  Future<({Response result, Usuario? usuario})> updateUser(
    int id,
    Usuario usuario,
  ) async{
    final result = await client.put("/$id", data: usuario.toJson(),);
    return (usuario: usuario, result: const Success());
  }

  @override
  Future<({Response result, bool success})> deleteUser(int id) async {
    final result = await client.delete("/id");
    if(result.statusCode == 201){
      return (result: Success(), success: true);
    }else{
      return(result: const GeneralFailure(), success:false);
    }
  }

  @override
  Future<({Response result, Usuario? usuario})> getUser(int id) async {
    final result = await client.get("/$id");
    final usuario =  Usuario.fromJson(result.data);
    return (usuario: usuario, result: Success());
  }
}
