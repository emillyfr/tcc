import 'package:dio/dio.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/foundation.dart' show VoidCallback;
class ApiException implements Exception {
  final int statusCode;
  final String mensagem;
  ApiException(this.statusCode, this.mensagem);

  @override
  String toString() => 'ApiException($statusCode): $mensagem';
}

class ApiClient {
  final Dio _dio;
  String? _token;
  VoidCallback? aoSessaoExpirar;
  ApiClient({required String baseUrl})
      : _dio = Dio(
          BaseOptions(
            baseUrl: baseUrl,
            // sem isso, uma API fora do ar deixa o app esperando sem fim
            connectTimeout: const Duration(seconds: 10),
            receiveTimeout: const Duration(seconds: 10),
          ),
        ) {
    // Coloca o token em toda requisição, assim as telas não precisam se preocupar
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) {
          if (_token != null) {
            options.headers['Authorization'] = 'Bearer $_token';
          }
          handler.next(options);
        },
      ),
    );
  }

  // ---------- Sessão ----------

  // ---------- Sessão ----------

bool get estaLogado => _token != null;

// O token fica só na memória: ao recarregar a página, ele some
// e o app volta para o login.
Future<void> definirToken(String token) async {
  _token = token;
}

Future<void> limparToken() async {
  _token = null;
}

// Apaga um token que versões antigas do app gravaram no navegador.
// Chame uma vez no main(); depois de um tempo pode remover.
Future<void> descartarTokenAntigo() async {
  final prefs = await SharedPreferences.getInstance();
  await prefs.remove('token');
}

  // ---------- Requisições ----------

  Future<dynamic> get(String caminho) async {
    try {
      final resposta = await _dio.get(caminho);
      return resposta.data;
    } on DioException catch (e) {
      debugPrint('ERRO DIO: tipo=${e.type} erro=${e.error} msg=${e.message}');
      throw _tratarErro(e);
    }
  }

  Future<dynamic> post(String caminho, Map<String, dynamic> corpo) async {
    try {
      final resposta = await _dio.post(caminho, data: corpo);
      return resposta.data;
    } on DioException catch (e) {
      debugPrint('ERRO DIO: tipo=${e.type} erro=${e.error} msg=${e.message}');
      throw _tratarErro(e);
    }
  }

  Future<dynamic> put(String caminho, Map<String, dynamic> corpo) async {
    try {
      final resposta = await _dio.put(caminho, data: corpo);
      return resposta.data;
    } on DioException catch (e) {
      debugPrint('ERRO DIO: tipo=${e.type} erro=${e.error} msg=${e.message}');
      throw _tratarErro(e);

    }
  }

  Future<void> delete(String caminho) async {
    try {
      await _dio.delete(caminho);
    } on DioException catch (e) {
      throw _tratarErro(e);
    }
  }

  ApiException _tratarErro(DioException e) {
    // Não chegou no servidor: sem internet, IP errado, API desligada...
    if (e.type == DioExceptionType.connectionError ||
        e.type == DioExceptionType.connectionTimeout ||
        e.type == DioExceptionType.sendTimeout ||
        e.type == DioExceptionType.receiveTimeout) {
      return ApiException(0, 'Sem conexão com o servidor. Verifique a internet.');
    }

    final statusCode = e.response?.statusCode ?? 0;
    final ehLogin = e.requestOptions.path.contains('/login');
      if (statusCode == 401 && !ehLogin && _token != null) {
        limparToken();           // apaga o token salvo
        aoSessaoExpirar?.call(); // manda o app voltar para o login
      }

    final corpo = e.response?.data;

    String mensagem = 'Erro inesperado';
    if (corpo is Map && corpo['detail'] != null) {
      final detalhe = corpo['detail'];
      // o FastAPI manda texto nos erros que a gente levanta (401, 409...)
      // e uma lista quando a validação falha (422)
      mensagem = detalhe is String ? detalhe : 'Dados inválidos';
    }

    return ApiException(statusCode, mensagem);
  }
}