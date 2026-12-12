import 'package:flutter/foundation.dart' show kIsWeb, kReleaseMode;

class ApiConfig {

  static const String _definida = String.fromEnvironment('BASE_URL');


  static const String _celular = 'ENDERECO_LOCAL';

  
  static const String _webDesenvolvimento = 'ENDERECO_LOCAL';

  static String get baseUrl {
    if (_definida.isNotEmpty) return _definida;

    if (kIsWeb) {
      return kReleaseMode ? Uri.base.origin : _webDesenvolvimento;
    }

    return _celular;
  }
}