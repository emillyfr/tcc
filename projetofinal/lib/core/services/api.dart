import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

class ApiException implements Exception {
  final int statusCode;
  final String mensagem;
  ApiException(this.statusCode, this.mensagem);

  @override
  String toString() => 'ApiException($statusCode): $mensagem';
}

class ApiClient {
  final Dio _dio;
  final Dio _dioSessao;

  String? _token;
  String? _refreshToken;
  Future<bool>? _renovacaoEmAndamento;

  VoidCallback? aoSessaoExpirar;

  ApiClient({required String baseUrl})
      : _dio = Dio(_opcoes(baseUrl)),
        _dioSessao = Dio(_opcoes(baseUrl)) {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) {
          if (_token != null) {
            options.headers['Authorization'] = 'Bearer $_token';
          }
          handler.next(options);
        },
        onError: (erro, handler) async {
          final opcoes = erro.requestOptions;
          final caminho = opcoes.path;

          final deveRenovar = erro.response?.statusCode == 401 &&
              _refreshToken != null &&
              !caminho.contains('/login') &&
              !caminho.contains('/logout') &&
              opcoes.extra['jaRenovou'] != true; 

          if (!deveRenovar) return handler.next(erro);

          try {
    
            final tokenUsado = opcoes.headers['Authorization'];
            final jaRenovadoPorOutra = tokenUsado != 'Bearer $_token';

            if (!jaRenovadoPorOutra) {
              final renovou = await _renovar();
              if (!renovou) {
                limparToken();
                aoSessaoExpirar?.call();
                return handler.next(erro);
              }
            }

            opcoes.extra['jaRenovou'] = true;
            final resposta = await _dio.fetch(opcoes); 
            return handler.resolve(resposta);
          } on DioException catch (e) {
         
            return handler.next(e);
          }
        },
      ),
    );
  }

  static BaseOptions _opcoes(String baseUrl) => BaseOptions(
        baseUrl: baseUrl,
    
        connectTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 10),
      );

 

  bool get estaLogado => _token != null;


  Future<void> definirToken(String token, {String? refreshToken}) async {
    _token = token;
    _refreshToken = refreshToken;
  }

  Future<void> limparToken() async {
    _token = null;
    _refreshToken = null;
  }

 
  Future<void> encerrarSessao() async {
    final refresh = _refreshToken;
    await limparToken();
    if (refresh != null) {
      try {
        await _dioSessao.post('/usuarios/logout', data: {'refresh_token': refresh});
      } catch (_) {
       
      }
    }
  }


  Future<void> descartarTokenAntigo() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token');
  }


  Future<bool> _renovar() {
    return _renovacaoEmAndamento ??=
        _executarRenovacao().whenComplete(() => _renovacaoEmAndamento = null);
  }

  Future<bool> _executarRenovacao() async {
    final refresh = _refreshToken;
    if (refresh == null) return false;

    try {
      final resposta = await _dioSessao.post(
        '/usuarios/refresh',
        data: {'refresh_token': refresh},
      );
      final dados = resposta.data as Map<String, dynamic>;
      _token = dados['token'] as String;
      _refreshToken = dados['refresh_token'] as String;
      return true;
    } on DioException catch (e) {
      if (e.response?.statusCode == 401) return false; 
      rethrow; 
    }
  }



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

  Future<dynamic> patch(String caminho, Map<String, dynamic> corpo) async {
    try {
      final resposta = await _dio.patch(caminho, data: corpo);
      return resposta.data;
    } on DioException catch (e) {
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
  
    if (e.type == DioExceptionType.connectionError ||
        e.type == DioExceptionType.connectionTimeout ||
        e.type == DioExceptionType.sendTimeout ||
        e.type == DioExceptionType.receiveTimeout) {
      return ApiException(0, 'Sem conexão com o servidor. Verifique a internet.');
    }

    final statusCode = e.response?.statusCode ?? 0;
    final ehLogin = e.requestOptions.path.contains('/login');
    if (statusCode == 401 && !ehLogin && _token != null) {
      limparToken(); 
      aoSessaoExpirar?.call(); 
    }

    final corpo = e.response?.data;

    String mensagem = 'Erro inesperado';
    if (corpo is Map && corpo['detail'] != null) {
      final detalhe = corpo['detail'];

      mensagem = detalhe is String ? detalhe : 'Dados inválidos';
    }

    return ApiException(statusCode, mensagem);
  }
}