import 'package:flutter/material.dart';
import "package:projetofinal/models/medicao_model.dart";
import "package:projetofinal/models/sensor_model.dart";

import '../repositories/medicao_repositorio.dart';
import "package:projetofinal/core/services/api.dart";

class MedicoesScreen extends StatefulWidget {
  final ApiClient api;
  final Sensor sensor;
  const MedicoesScreen({super.key, required this.api, required this.sensor});

  @override
  State<MedicoesScreen> createState() => _MedicoesScreenState();
}

class _MedicoesScreenState extends State<MedicoesScreen> {
  late final MedicaoRepositorio _repo;
  late Future<List<Medicao>> _futuroMedicoes;

  @override
  void initState() {
    super.initState();
    _repo = MedicaoRepositorio(widget.api);
    _carregar();
  }

  void _carregar() {
    setState(() {
      _futuroMedicoes = _repo.listarPorSensor(widget.sensor.id);
    });
  }

  String _formatarData(DateTime data) {
  final local = data.toLocal(); 
  final dia = local.day.toString().padLeft(2, '0');
  final mes = local.month.toString().padLeft(2, '0');
  final hora = local.hour.toString().padLeft(2, '0');
  final minuto = local.minute.toString().padLeft(2, '0');
  return '$dia/$mes $hora:${minuto}h';
}

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Medições — ${widget.sensor.identificador}')),
      body: FutureBuilder<List<Medicao>>(
        future: _futuroMedicoes,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Erro ao carregar: ${snapshot.error}'));
          }

          final medicoes = snapshot.data ?? [];
          if (medicoes.isEmpty) {
            return const Center(
              child: Text(
                'Nenhuma medição registrada ainda.\nO Arduino ainda não enviou dados.',
              ),
            );
          }

          return RefreshIndicator(
            onRefresh: () async => _carregar(),
            child: ListView.builder(
              itemCount: medicoes.length,
              itemBuilder: (context, indice) {
                final medicao = medicoes[indice];
                return ListTile(
                  leading: Icon(widget.sensor.tipo.icone, color: widget.sensor.tipo.cor),
                  title: Text('${medicao.valor} (${widget.sensor.tipo.rotulo})'),
                  subtitle: Text(_formatarData(medicao.dataHora)),
                );
              },
            ),
          );
        },
      ),
    );
  }
}
