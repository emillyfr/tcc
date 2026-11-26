import 'package:flutter/material.dart';

Future<String?> pedirNovoNome(
  BuildContext context, {
  required String titulo,
  required String atual,
}) {
  final controller = TextEditingController(text: atual);
  return showDialog<String>(
    context: context,
    builder: (dialogContext) => AlertDialog(
      title: Text(titulo),
      content: TextField(
        controller: controller,
        autofocus: true,
        maxLength: 100,
        decoration: const InputDecoration(labelText: 'Nome'),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.of(dialogContext).pop(),
          child: const Text('Cancelar'),
        ),
        ElevatedButton(
          onPressed: () {
            final nome = controller.text.trim();
            if (nome.isNotEmpty) Navigator.of(dialogContext).pop(nome);
          },
          child: const Text('Salvar'),
        ),
      ],
    ),
  );
}