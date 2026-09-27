import 'package:dio/dio.dart' hide Response;
import 'package:projetofinal/core/network/response_types/response.dart';
import 'package:projetofinal/core/services/usuario/usuario_services.dart';
import 'package:projetofinal/models/usuario_model.dart';

class UsuarioServiceApi implements UsuarioServices {
  Dio get client() {
    final dio = Dio();
    dio.options.baseUrl = "http://127.0.0.1:8000/Usuarios/";
    return dio;
  }

  @override
  Future<({Response result, List<UsuarioModel> usuario})> getUsers() async {
    final result = await client.get("");
    final data = result.data as List;
    final usuarios = data.map((u) => UsuarioModel.fromJson(u)).toList();
    return (usuario: usuarios, result: const Success());
  }

  @override
  Future<({Response result, UsuarioModel? usuario})> createUser(UsuarioModel usuario,) async {
    final result = await client.post("", data: usuario.toJson(),);

    if(result.statusCode ==201){
      return (usuario: usuario, result: const Success());
    }
    return (usuario: null, result: const GeneralFailure(message: "Erro idefinido"));
  }

  @override
  Future<({Response result, UsuarioModel? usuario})> updateUser(
    int id,
    UsuarioModel usuario,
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
  Future<({Response result, UsuarioModel? usuario})> getUser(int id) async {
    final result = await client.get("/$id");
    final usuario =  UsuarioModel.fromJson(result.data);
    return (usuario: usuario, result: Success());
  }
}
