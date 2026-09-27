abstract class Response {
  const Response();

  
  bool get isSuccess;

 
  String? get message;
}


class Success extends Response {
  const Success();

  @override
  bool get isSuccess => true;

  @override
  String? get message => null;
}


class GeneralFailure extends Response {
  final String? _message;

  const GeneralFailure({String? message}) : _message = message;

  @override
  bool get isSuccess => false;

  @override
  String? get message => _message ?? 'Erro geral';
}


class ConnectionFailure extends Response {
  final String? _message;

  const ConnectionFailure({String? message}) : _message = message;

  @override
  bool get isSuccess => false;

  @override
  String? get message => _message ?? 'Erro de conexão';
}