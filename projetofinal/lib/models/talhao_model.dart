class Talhao {
  final int id;
  final int propriedadeId;
  final String nome;

  Talhao({required this.id, required this.propriedadeId, required this.nome});

  factory Talhao.fromJson(Map<String, dynamic> json) {
    return Talhao(
      id: json['id_'] ?? json['id'],
      propriedadeId: json['propriedade_id'],
      nome: json['nome'],
    );
  }

  Map<String, dynamic> paraCriar() {
    return {
      'propriedade_id': propriedadeId,
      'nome': nome,
    };
  }
}
