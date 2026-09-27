class UsuarioModel {
  int? id;
  String? nome;
  String? email;
  String? senha;

  UsuarioModel({
    this.id,
    this.nome,
    this.email,
    this.senha,
  });
  UsuarioModel.fromJson(Map<String, dynamic> json) {
    id = json['id'];
    nome = json['nome'];
    email = json['email'];
    senha = json['senha'];
  }

  Map<String, dynamic> toJson() {
    final Map<String, dynamic> data = <String, dynamic>{};
    data['id'] = id;
    data['nome'] = nome;
    data['email'] = email;
    data['senha'] = senha;
    return data;
  }

  // Método para criar um produto (para POST)
  Map<String, dynamic> toCreateJson() {
    final Map<String, dynamic> data = <String, dynamic>{};
    data['nome'] = nome;
    data['email'] = email;
    data['senha'] = senha;
    return data;
  }

  // Método para atualizar um produto (para PUT)
  Map<String, dynamic> toUpdateJson() {
    final Map<String, dynamic> data = <String, dynamic>{};
    if (nome != null) data['nome'] = nome;
    if (email != null) data['email'] = email;
    if (senha != null) data['senha'] = senha;
    return data;
  }
}
