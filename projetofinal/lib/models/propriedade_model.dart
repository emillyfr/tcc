class Propriedade {
  final int id;
  final int usuarioId;
  final String nome;
  final String? localizacao;

  Propriedade({
    required this.id,
    required this.usuarioId,
    required this.nome,
    this.localizacao,
  });

  factory Propriedade.fromJson(Map<String, dynamic> json) {
    return Propriedade(
      id: json['id_'] ?? json['id'],
      usuarioId: json['usuario_id'],
      nome: json['nome'],
      localizacao: json['localizacao'],
    );
  }

  
  Map<String, dynamic> paraCriar() {
    return {
      'nome': nome,
      if (localizacao != null) 'localizacao': localizacao,
    };
  }
}