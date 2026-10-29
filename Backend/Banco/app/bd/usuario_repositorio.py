import sqlite3

from Backend.Banco.app.bd.local import BancoDeDados
from Backend.Banco.app.modelos.usuario import Usuario, UsuarioCriarAtualizar


def _tratar_integridade(erro: sqlite3.IntegrityError) -> None:
    # UNIQUE só dispara no e-mail; o router transforma o ValueError em 409
    if "UNIQUE" in str(erro):
        raise ValueError("E-mail já cadastrado") from erro
    raise erro


class UsuarioRepositorio:
    def __init__(self, bd: BancoDeDados):
        self.bd = bd

    async def buscar_usuario_email(self, email: str) -> Usuario | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("SELECT id, nome, email FROM usuario WHERE email = ?", (email,))
            linha = cursor.fetchone()
            if linha:
                return Usuario(id_=linha[0], nome=linha[1], email=linha[2])
            return None

    # Usado só pelo login: é o único lugar que lê o hash da senha.
    async def buscar_credenciais_por_email(self, email: str) -> tuple[Usuario, str] | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT id, nome, email, senha FROM usuario WHERE email = ?", (email,)
            )
            linha = cursor.fetchone()
            if linha:
                return Usuario(id_=linha[0], nome=linha[1], email=linha[2]), linha[3]
            return None

    async def obter_usuario(self, usuario_id: int) -> Usuario | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("SELECT id, nome, email FROM usuario WHERE id = ?", (usuario_id,))
            linha = cursor.fetchone()
            if linha:
                return Usuario(id_=linha[0], nome=linha[1], email=linha[2])
            return None

    async def criar_usuario(self, usuario: UsuarioCriarAtualizar) -> Usuario:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    "INSERT INTO usuario (nome, email, senha) VALUES (?, ?, ?)",
                    (usuario.nome, usuario.email, usuario.senha),
                )
                conexao.commit()
            except sqlite3.IntegrityError as erro:
                _tratar_integridade(erro)
            usuario_id = cursor.lastrowid

        # sem senha no retorno: o hash não precisa sair do repositório
        return Usuario(id_=usuario_id, nome=usuario.nome, email=usuario.email)

    async def atualizar_usuario(
        self, usuario_id: int, usuario: UsuarioCriarAtualizar
    ) -> Usuario | None:
        # senha é opcional: só entra no UPDATE se veio preenchida,
        # senão editar o nome apagaria a senha do usuário
        campos = {"nome": usuario.nome, "email": usuario.email}
        if usuario.senha:
            campos["senha"] = usuario.senha

        set_sql = ", ".join(f"{coluna} = ?" for coluna in campos)

        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    f"UPDATE usuario SET {set_sql} WHERE id = ?",
                    [*campos.values(), usuario_id],
                )
                conexao.commit()
            except sqlite3.IntegrityError as erro:
                _tratar_integridade(erro)
            if cursor.rowcount == 0:
                return None

        return Usuario(id_=usuario_id, nome=usuario.nome, email=usuario.email)

    async def deletar_usuario(self, usuario_id: int) -> bool:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("DELETE FROM usuario WHERE id = ?", (usuario_id,))
            conexao.commit()
            return cursor.rowcount > 0