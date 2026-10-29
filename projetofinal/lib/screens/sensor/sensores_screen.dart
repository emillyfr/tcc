import 'package:flutter/material.dart';
import "package:projetofinal/models/talhao_model.dart";
import "package:projetofinal/models/sensor_model.dart";
import "package:projetofinal/models/tipoSensor.dart";
import "package:projetofinal/repositories/sensor_repositorio.dart";
import "package:projetofinal/screens/medicoes_screen.dart";
import "package:projetofinal/core/services/api.dart";

class SensoresScreen extends StatefulWidget {
  final ApiClient api;
  final Talhao talhao;
  const SensoresScreen({super.key, required this.api, required this.talhao});

  @override
  State<SensoresScreen> createState() => _SensoresScreenState();
}

class _SensoresScreenState extends State<SensoresScreen> {
  late final SensorRepositorio _repo;
  late Future<List<Sensor>> _futuroSensores;

  @override
  void initState() {
    super.initState();
    _repo = SensorRepositorio(widget.api);
    _carregar();
  }

  void _carregar() {
    setState(() {
      _futuroSensores = _repo.listarPorTalhao(widget.talhao.id);
    });
  }

  Future<void> _abrirFormularioNovoSensor() async {
  TipoSensor? tipoSelecionado;
  final identificadorController = TextEditingController();

  final criar = await showDialog<bool>(
    context: context,
    builder: (dialogContext) => AlertDialog(
      title: const Text('Novo sensor'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          DropdownMenu<TipoSensor>(
            label: const Text('Tipo de sensor'),
            expandedInsets: EdgeInsets.zero, // ocupa a largura toda
            requestFocusOnTap: false, // só escolhe, não digita
            onSelected: (tipo) => tipoSelecionado = tipo,
            dropdownMenuEntries: [
              for (final tipo in TipoSensor.selecionaveis)
                DropdownMenuEntry(
                  value: tipo,
                  label: tipo.rotulo,
                  leadingIcon: Icon(tipo.icone, color: tipo.cor),
                ),
            ],
          ),
          const SizedBox(height: 12),
          TextField(
            controller: identificadorController,
            decoration: const InputDecoration(
              labelText: 'Identificador (o mesmo gravado no Arduino)',
            ),
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.of(dialogContext).pop(false),
          child: const Text('Cancelar'),
        ),
        ElevatedButton(
          onPressed: () => Navigator.of(dialogContext).pop(true),
          child: const Text('Criar'),
        ),
      ],
    ),
  );

  if (criar != true || !mounted) return;

  final identificador = identificadorController.text.trim();
  if (tipoSelecionado == null || identificador.isEmpty) {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Escolha o tipo e informe o identificador')),
    );
    return;
  }

  try {
    await _repo.criar(
      talhaoId: widget.talhao.id,
      tipo: tipoSelecionado!,
      identificador: identificador,
    );
    _carregar();
  } on ApiException catch (e) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.mensagem)));
  }
}

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Sensores — ${widget.talhao.nome}')),
      body: FutureBuilder<List<Sensor>>(
        future: _futuroSensores,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Erro ao carregar: ${snapshot.error}'));
          }

          final sensores = snapshot.data ?? [];
          if (sensores.isEmpty) {
            return const Center(child: Text('Nenhum sensor cadastrado ainda.'));
          }

          return RefreshIndicator(
            onRefresh: () async => _carregar(),
            child: ListView.builder(
              itemCount: sensores.length,
              itemBuilder: (context, indice) {
                final sensor = sensores[indice];
                return ListTile(
                  title: Text(sensor.tipo.rotulo),
                  subtitle: Text(sensor.identificador),
                  onTap: () {
                    Navigator.of(context).push(
                      MaterialPageRoute(
                        builder: (_) =>
                            MedicoesScreen(api: widget.api, sensor: sensor),
                      ),
                    );
                  },
                  trailing: IconButton(
                    icon: const Icon(Icons.delete_outline),
                    onPressed: () async {
                      await _repo.remover(sensor.id);
                      _carregar();
                    },
                  ),
                );
              },
            ),
          );
        },
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: _abrirFormularioNovoSensor,
        child: const Icon(Icons.add),
      ),
    );
  }
}
