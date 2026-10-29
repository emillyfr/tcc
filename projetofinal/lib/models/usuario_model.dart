class Usuario {
  final int id;
  final String nome;
  final String email;
  final String? senha;

  Usuario({required this.id, required this.nome, required this.email,  this.senha});

  factory Usuario.fromJson(Map<String, dynamic> json) {
    return Usuario(
      // seu backend serializa o campo Python "id_" como "id_" no JSON,
      // a não ser que você tenha configurado um alias — ajuste aqui se for o caso.
      id: json['id_'] ?? json['id'],
      nome: json['nome'],
      email: json['email'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'nome': nome,
      'email': email,
      if (senha != null) 'senha': senha,
    };
  }
}
