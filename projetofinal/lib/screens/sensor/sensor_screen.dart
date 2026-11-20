import 'package:flutter/material.dart';

import "package:projetofinal/models/talhao_model.dart";
import "package:projetofinal/models/sensor_model.dart";
import "package:projetofinal/models/medicao_model.dart";
import "package:projetofinal/repositories/sensor_repositorio.dart";
import "package:projetofinal/repositories/medicao_repositorio.dart";
import "package:projetofinal/core/services/api.dart";
import 'sensores_screen.dart';

// Junta um Sensor com a leitura mais recente dele — não é uma tabela,
// é só uma composição pra facilitar de desenhar o card (mesma ideia do
// SensorComMedicoes que fizemos no backend em Python).
class _SensorComUltimaLeitura {
  final Sensor sensor;
  final Medicao? ultimaMedicao;
  _SensorComUltimaLeitura(this.sensor, this.ultimaMedicao);
}

class SensorScreen extends StatefulWidget {
  final ApiClient api;
  final Talhao talhao;

  const SensorScreen({super.key, required this.api, required this.talhao});

  @override
  State<SensorScreen> createState() => _SensorScreenState();
}

class _SensorScreenState extends State<SensorScreen> {
  late final SensorRepositorio _sensorRepo;
  late final MedicaoRepositorio _medicaoRepo;
  late Future<List<_SensorComUltimaLeitura>> _futuroDados;

  @override
  void initState() {
    super.initState();
    _sensorRepo = SensorRepositorio(widget.api);
    _medicaoRepo = MedicaoRepositorio(widget.api);
    _carregar();
  }

  void _carregar() {
    setState(() {
      _futuroDados = _buscarSensoresComUltimaLeitura();
    });
  }

  Future<List<_SensorComUltimaLeitura>>
  _buscarSensoresComUltimaLeitura() async {
    final sensores = await _sensorRepo.listarPorTalhao(widget.talhao.id);

    // Busca a última leitura de cada sensor em paralelo, em vez de uma
    // requisição de cada vez — bem mais rápido quando tem vários sensores.
    final medicoes = await Future.wait(
      sensores.map((s) => _medicaoRepo.buscarUltima(s.id)),
    );

    return [
      for (var i = 0; i < sensores.length; i++)
        _SensorComUltimaLeitura(sensores[i], medicoes[i]),
    ];
  }

  IconData _iconePara(String tipo) {
    final tipoMinusculo = tipo.toLowerCase();
    if (tipoMinusculo.contains('temp')) return Icons.thermostat;
    if (tipoMinusculo.contains('umid')) return Icons.water_drop;
    if (tipoMinusculo.contains('luz') || tipoMinusculo.contains('lumin')) {
      return Icons.wb_sunny;
    }
    if (tipoMinusculo.contains('ph')) return Icons.science;
    return Icons.sensors;
  }

  Color _corPara(String tipo) {
    final tipoMinusculo = tipo.toLowerCase();
    if (tipoMinusculo.contains('temp')) return Colors.orange;
    if (tipoMinusculo.contains('umid')) return Colors.blue;
    if (tipoMinusculo.contains('luz') || tipoMinusculo.contains('lumin')) {
      return Colors.amber;
    }
    return Colors.indigo;
  }

  String _tempoRelativo(DateTime data) {
    final diferenca = DateTime.now().difference(data);
    if (diferenca.inMinutes < 1) return 'Agora mesmo';
    if (diferenca.inMinutes < 60) return 'Há ${diferenca.inMinutes} minuto(s)';
    if (diferenca.inHours < 24) return 'Há ${diferenca.inHours} hora(s)';
    return 'Há ${diferenca.inDays} dia(s)';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          widget.talhao.nome,
          style: const TextStyle(
            fontSize: 22,
            fontWeight: FontWeight.bold,
            color: Colors.white,
            letterSpacing: 1.2,
          ),
        ),
        backgroundColor: Colors.indigo,
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.sensors, color: Colors.white),
            tooltip: 'Gerenciar sensores e ver histórico',
            onPressed: () {
              Navigator.of(context)
                  .push(
                    MaterialPageRoute(
                      builder: (_) => SensoresScreen(
                        api: widget.api,
                        talhao: widget.talhao,
                      ),
                    ),
                  )
                  .then((_) => _carregar()); // atualiza os cards ao voltar
            },
          ),
        ],
      ),
      body: FutureBuilder<List<_SensorComUltimaLeitura>>(
        future: _futuroDados,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Erro ao carregar: ${snapshot.error}'));
          }

          final dados = snapshot.data ?? [];
          if (dados.isEmpty) {
            return const Center(
              child: Text('Nenhum sensor cadastrado neste talhão.'),
            );
          }

          return RefreshIndicator(
            onRefresh: () async => _carregar(),
            child: ListView(
              padding: const EdgeInsets.all(16.0),
              children: [
                for (final item in dados) ...[
                  _buildInfoCard(
                    item.sensor.tipo.rotulo,
                    item.ultimaMedicao != null 
                        ? '${item.ultimaMedicao!.valor}'
                        : 'Sem leitura ainda',
                    item.sensor.tipo.icone,
                    item.sensor.tipo.cor,
                    subtitulo: item.ultimaMedicao != null
                        ? _tempoRelativo(item.ultimaMedicao!.dataHora)
                        : null,
                  ),
                  const SizedBox(height: 16),
                ],
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _buildInfoCard(
    String label,
    String valor,
    IconData icone,
    Color cor, {
    String? subtitulo,
  }) {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Row(
          children: [
            CircleAvatar(
              backgroundColor: cor.withValues(alpha: 0.1),
              child: Icon(icone, color: cor),
            ),
            const SizedBox(width: 20),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    label,
                    style: TextStyle(fontSize: 14, color: Colors.grey.shade600),
                  ),
                  Text(
                    valor,
                    style: const TextStyle(
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  if (subtitulo != null)
                    Text(
                      subtitulo,
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.grey.shade500,
                      ),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
