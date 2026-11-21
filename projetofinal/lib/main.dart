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
      navigatorKey: navigatorKey,
      title: 'App Fazenda',
      theme: ThemeData(
        colorSchemeSeed: Color(0xFF85BC55),
        useMaterial3: true,
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFF85BC55),
          foregroundColor: Colors.white,
          elevation: 0,
          scrolledUnderElevation: 0, // evita a mudança de cor ao rolar a lista
          titleTextStyle: TextStyle(
            fontSize: 22,
            fontWeight: FontWeight.bold,
            color: Colors.white,
            letterSpacing: 1.2,
          ),
          iconTheme: IconThemeData(color: Colors.white),
          actionsIconTheme: IconThemeData(color: Colors.white),
        ),
      ),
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
    // Apaga o token que versões antigas do app gravaram no navegador.
    await _api.descartarTokenAntigo();

    // Se a sessão cair com o app aberto (token vencido, conta apagada),
    // volta para o login.
    _api.aoSessaoExpirar = () {
      navigatorKey.currentState?.pushAndRemoveUntil(
        MaterialPageRoute(builder: (_) => LoginScreen(api: _api)),
        (rota) => false,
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
