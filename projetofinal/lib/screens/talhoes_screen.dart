import 'package:flutter/material.dart';
import "package:projetofinal/models/talhao_model.dart";
import "package:projetofinal/models/propriedade_model.dart";
import "package:projetofinal/repositories/talhao_repositorio.dart";
import "package:projetofinal/screens/sensor/sensor_screen.dart";
import "package:projetofinal/core/services/api.dart";
import "package:projetofinal/widgets/novosNomes.dart";
import "package:projetofinal/core/services/api.dart";

class TalhoesScreen extends StatefulWidget {
  final ApiClient api;
  final Propriedade propriedade;
  const TalhoesScreen({
    super.key,
    required this.api,
    required this.propriedade,
  });

  @override
  State<TalhoesScreen> createState() => _TalhoesScreenState();
}

class _TalhoesScreenState extends State<TalhoesScreen> {
  late final TalhaoRepositorio _repo;
  late Future<List<Talhao>> _futuroTalhoes;

  @override
  void initState() {
    super.initState();
    _repo = TalhaoRepositorio(widget.api);
    _carregar();
  }

  Future<void> _renomear(Talhao talhao) async {
    final novoNome = await pedirNovoNome(
      context,
      titulo: 'Renomear talhão',
      atual: talhao.nome,
    );
    if (novoNome == null || novoNome == talhao.nome || !mounted) return;

    try {
      await _repo.renomear(talhao.id, novoNome);
      _carregar();
    } on ApiException catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(e.mensagem)));
    }
  }

  void _carregar() {
    setState(() {
      _futuroTalhoes = _repo.listarPorPropriedade(widget.propriedade.id);
    });
  }

  Future<void> _abrirFormularioNovoTalhao() async {
    final nomeController = TextEditingController();

    final criar = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('Novo talhão'),
        content: TextField(
          controller: nomeController,
          decoration: const InputDecoration(labelText: 'Nome'),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Cancelar'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.of(context).pop(true),
            child: const Text('Criar'),
          ),
        ],
      ),
    );

    if (criar == true && nomeController.text.trim().isNotEmpty) {
      await _repo.criar(
        propriedadeId: widget.propriedade.id,
        nome: nomeController.text.trim(),
      );
      _carregar();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Talhão — ${widget.propriedade.nome}')),
      body: FutureBuilder<List<Talhao>>(
        future: _futuroTalhoes,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Erro ao carregar: ${snapshot.error}'));
          }

          final talhoes = snapshot.data ?? [];
          if (talhoes.isEmpty) {
            return const Center(child: Text('Nenhum talhão cadastrado ainda.'));
          }

          return RefreshIndicator(
            onRefresh: () async => _carregar(),
            child: ListView.builder(
              itemCount: talhoes.length,
              itemBuilder: (context, indice) {
                final talhao = talhoes[indice];
                return ListTile(
                  title: Text(talhao.nome),
                  onTap: () {
                    Navigator.of(context).push(
                      MaterialPageRoute(
                        builder: (_) =>
                            SensorScreen(api: widget.api, talhao: talhao),
                      ),
                    );
                  },
                  trailing: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      IconButton(
                        icon: const Icon(Icons.edit_outlined),
                        tooltip: 'Renomear',
                        onPressed: () => _renomear(talhao),
                      ),
                      IconButton(
                        icon: const Icon(Icons.delete_outline),
                        tooltip: 'Excluir',
                        onPressed: () async {
                          await _repo.remover(talhao.id);
                          _carregar();
                        },
                      ),
                    ],
                  ),
                );
              },
            ),
          );
        },
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: _abrirFormularioNovoTalhao,
        child: const Icon(Icons.add),
      ),
    );
  }
}
