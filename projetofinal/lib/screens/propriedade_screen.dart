import 'package:flutter/material.dart';
import "package:projetofinal/models/propriedade_model.dart";
import '../repositories/propriedade_repositorio.dart';
import "package:projetofinal/core/services/api.dart";
import 'talhoes_screen.dart';
import "package:projetofinal/widgets/novosNomes.dart";

class PropriedadesScreen extends StatefulWidget {
  final ApiClient api;
  const PropriedadesScreen({super.key, required this.api});

  @override
  State<PropriedadesScreen> createState() => _PropriedadesScreenState();
}

class _PropriedadesScreenState extends State<PropriedadesScreen> {
  late final PropriedadeRepositorio _repo;
  late Future<List<Propriedade>> _futuroPropriedades;

  @override
  void initState() {
    super.initState();
    _repo = PropriedadeRepositorio(widget.api);
    _carregar();
  }

  void _carregar() {
    setState(() {
      _futuroPropriedades = _repo.listar();
    });
  }

  Future<void> _renomear(Propriedade propriedade) async {
    final novoNome = await pedirNovoNome(
      context,
      titulo: 'Renomear propriedade',
      atual: propriedade.nome,
    );
    if (novoNome == null || novoNome == propriedade.nome || !mounted) return;

    try {
      await _repo.renomear(propriedade.id, novoNome);
      _carregar();
    } on ApiException catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(e.mensagem)));
    }
  }

  Future<void> _abrirFormularioNovaPropriedade() async {
    final nomeController = TextEditingController();
    final localizacaoController = TextEditingController();

    final criar = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('Nova propriedade'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: nomeController,
              decoration: const InputDecoration(labelText: 'Nome'),
            ),
            TextField(
              controller: localizacaoController,
              decoration: const InputDecoration(
                labelText: 'Localização (opcional)',
              ),
            ),
          ],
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
        nome: nomeController.text.trim(),
        localizacao: localizacaoController.text.trim().isEmpty
            ? null
            : localizacaoController.text.trim(),
      );
      _carregar();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Minhas propriedades')),
      body: FutureBuilder<List<Propriedade>>(
        future: _futuroPropriedades,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Erro ao carregar: ${snapshot.error}'));
          }

          final propriedades = snapshot.data ?? [];
          if (propriedades.isEmpty) {
            return const Center(
              child: Text('Nenhuma propriedade cadastrada ainda.'),
            );
          }

          return RefreshIndicator(
            onRefresh: () async => _carregar(),
            child: ListView.builder(
              itemCount: propriedades.length,
              itemBuilder: (context, indice) {
                final propriedade = propriedades[indice];
                return ListTile(
                  title: Text(propriedade.nome),
                  subtitle: Text(propriedade.localizacao ?? 'Sem localização'),
                  onTap: () {
                    Navigator.of(context).push(
                      MaterialPageRoute(
                        builder: (_) => TalhoesScreen(
                          api: widget.api,
                          propriedade: propriedade,
                        ),
                      ),
                    );
                  },
                  trailing: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      IconButton(
                        icon: const Icon(Icons.edit_outlined),
                        tooltip: 'Renomear',
                        onPressed: () => _renomear(propriedade),
                      ),
                      IconButton(
                        icon: const Icon(Icons.delete_outline),
                        tooltip: 'Excluir',
                        onPressed: () async {
                          await _repo.remover(propriedade.id);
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
        onPressed: _abrirFormularioNovaPropriedade,
        child: const Icon(Icons.add),
      ),
    );
  }
}
