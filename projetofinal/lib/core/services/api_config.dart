class ApiConfig {
  // Ajuste conforme onde você está rodando:
  // - Emulador Android -> 10.0.2.2 (é o "localhost" da sua máquina, visto de dentro do emulador)
  // - iOS Simulator    -> localhost funciona normalmente
  // - Celular físico    -> IP da sua máquina na rede local (ex: 192.168.0.10), igual você
  //                        já deve ter configurado pro Arduino achar a API
  // - API hospedada     -> a URL pública dela (https://...)
  static const String baseUrl = 'http://127.0.0.1:8000';
}
