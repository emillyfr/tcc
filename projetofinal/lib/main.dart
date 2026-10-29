import 'package:flutter/material.dart';
import 'package:projetofinal/core/services/api.dart';
import 'package:projetofinal/core/services/api_config.dart';
import 'package:projetofinal/screens/login_screen.dart';
import 'package:projetofinal/screens/propriedade_screen.dart';

// NOVO: permite trocar de tela sem ter um BuildContext.
// É o que o app usa para voltar ao login quando a sessão cai.
final navigatorKey = GlobalKey<NavigatorState>();

void main() {
  runApp(const AppFazenda());
}

class AppFazenda extends StatelessWidget {
  const AppFazenda({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      navigatorKey: navigatorKey, // NOVO
      title: 'App Fazenda',
      theme: ThemeData(colorSchemeSeed: Colors.green, useMaterial3: true),
      home: const _TelaInicial(),
    );
  }
}

// Decide se abre direto a lista de propriedades (token salvo e válido)
// ou pede login.
class _TelaInicial extends StatefulWidget {
  const _TelaInicial();

  @override
  State<_TelaInicial> createState() => _TelaInicialState();
}

class _TelaInicialState extends State<_TelaInicial> {
  final _api = ApiClient(baseUrl: ApiConfig.baseUrl);
  bool _carregando = true;

  @override
  void initState() {
    super.initState();
    _verificarLogin();
  }

  Future<void> _verificarLogin() async {
    await _api.carregarTokenSalvo();

    // NOVO: confere se o token salvo ainda vale. Se a conta não existe mais,
    // a API responde 401, o ApiClient apaga o token e o app já abre no login.
    if (_api.estaLogado) {
      try {
        await _api.get('/usuarios/me');
      } on ApiException {
        // sem conexão (statusCode 0) mantém o token; no 401 ele já foi apagado
      }
    }

    // NOVO: só depois da conferência, registra o que fazer se a sessão cair
    // com o app aberto (conta apagada, token vencido): volta para o login.
    _api.aoSessaoExpirar = () {
      navigatorKey.currentState?.pushAndRemoveUntil(
        MaterialPageRoute(builder: (_) => LoginScreen(api: _api)),
        (rota) => false, // limpa as telas anteriores (voltar não retorna)
      );
    };

    if (!mounted) return;
    setState(() => _carregando = false);
  }

  @override
  Widget build(BuildContext context) {
    if (_carregando) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    return _api.estaLogado
        ? PropriedadesScreen(api: _api)
        : LoginScreen(api: _api);
  }
}