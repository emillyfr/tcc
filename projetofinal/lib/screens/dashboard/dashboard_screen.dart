import 'package:flutter/material.dart';
import 'package:projetofinal/screens/sensor/sensor_screen.dart';
import 'package:projetofinal/widgets/quadro_card.dart';
import 'package:projetofinal/widgets/sensor_card.dart';
import 'package:projetofinal/models/talhao_model.dart';
import 'package:projetofinal/repositories/talhao_repositorio.dart';
import "package:projetofinal/core/services/api.dart";

class Dashboard_screen extends StatefulWidget {
  final ApiClient api;
  const Dashboard_screen({super.key, required this.api});

  @override
  State<Dashboard_screen> createState() => _Dashboard_screenState();
}

class _Dashboard_screenState extends State<Dashboard_screen> {
  late final TalhaoRepositorio _repo;
  late Future<List<Talhao>> _futuroTalhoes;

  @override
  void initState() {
    super.initState();
    _repo = TalhaoRepositorio(widget.api);
    _carregar();
  }

  void _carregar() {
    setState(() => _futuroTalhoes = _repo.listarTodos());
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'DashBoard',
          style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
        ),
        backgroundColor: Colors.indigo,
      ),
      body: FutureBuilder<List<Talhao>>(
        future: _futuroTalhoes,
        builder: (context, snapshot) {
          final carregando = snapshot.connectionState == ConnectionState.waiting;
          final erro = snapshot.hasError;
          final talhoes = snapshot.data ?? [];

          return RefreshIndicator(
            onRefresh: () async => _carregar(),
            child: ListView(
              children: [
                TopPanel(
                  status: erro
                      ? "Erro de conexão"
                      : carregando
                          ? "Carregando..."
                          : "Sistema online",
                  mensagem: erro
                      ? "Não foi possível falar com a API."
                      : carregando
                          ? "Buscando seus talhões..."
                          : "${talhoes.length} talhão(ões) monitorado(s).",
                ),
                const SizedBox(height: 20),
                if (!carregando && !erro && talhoes.isEmpty)
                  const Padding(
                    padding: EdgeInsets.all(24),
                    child: Center(child: Text('Nenhum talhão cadastrado ainda.')),
                  ),
                Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      for (final talhao in talhoes) ...[
                        SensorCard(
                          titulo: talhao.nome,
                          icone: Icons.grass,
                          cor: Colors.indigoAccent,
                          onTap: () => _abrirDetalhes(context, talhao),
                        ),
                        const SizedBox(height: 16),
                      ],
                    ],
                  ),
                ),
              ],
            ),
          );
        },
      ),
    );
  }

  void _abrirDetalhes(BuildContext context, Talhao talhao) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => SensorScreen(api: widget.api, talhao: talhao),
      ),
    );
  }
}
