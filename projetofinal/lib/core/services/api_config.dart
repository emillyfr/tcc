import 'package:flutter/foundation.dart' show kIsWeb, kReleaseMode;

class ApiConfig {
  // 1) Prioridade máxima: endereço passado na hora de rodar/compilar.
  //    Ex.: flutter run --dart-define=BASE_URL=https://seu-endereco
  static const String _definida = String.fromEnvironment('BASE_URL');

  // 2) No celular, sem --dart-define: o endereço do PC na rede Wi-Fi
  //    (confira com `ipconfig`) ou uma URL https:// pública.
  static const String _celular = 'http://192.168.0.51:8000';

  // 3) Chrome em desenvolvimento (flutter run -d chrome): a API está no PC.
  static const String _webDesenvolvimento = 'http://127.0.0.1:8000';

  static String get baseUrl {
    if (_definida.isNotEmpty) return _definida;

    if (kIsWeb) {
      // App publicado (flutter build web), aberto pelo endereço da própria API:
      // usa o mesmo endereço do site, seja o túnel, a nuvem ou o localhost.
      // Em desenvolvimento, o site roda numa porta do Flutter e a API em outra.
      return kReleaseMode ? Uri.base.origin : _webDesenvolvimento;
    }

    return _celular;
  }
}