import 'package:flutter/material.dart';

class SensorModel {
  final String id;
  final String nome;
  final double valor;
  final String unidadeMedida;
  final IconData icone;
  final Color cor;

  SensorModel({
    required this.id,
    required this.nome,
    required this.valor,
    required this.unidadeMedida,
    required this.icone,
    required this.cor,
  });
}
