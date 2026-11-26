import sqlite3
from Backend.bd.local import BancoDeDados
from Backend.modelos.usuario import Usuario, UsuarioCriarAtualizar
from dataclasses import dataclass
from datetime import datetime


@dataclass
class RefreshRegistro:
    usuario_id: int
    expira_em: str
    revogado: bool

def _tratar_integridade(erro: sqlite3.IntegrityError) -> None:
    if "UNIQUE" in str(erro):
        raise ValueError("E-mail já cadastrado") from erro
    raise erro


class UsuarioRepositorio:
    def __init__(self, bd: BancoDeDados):
        self.bd = bd
    async def salvar_refresh(
        self, usuario_id: int, token_hash: str, expira_em: datetime
    ) -> None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "INSERT INTO refresh_token (usuario_id, token_hash, expira_em) VALUES (?, ?, ?)",
                (usuario_id, token_hash, expira_em.isoformat()),
            )
            conexao.commit()

    async def buscar_refresh(self, token_hash: str) -> RefreshRegistro | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT usuario_id, expira_em, revogado FROM refresh_token WHERE token_hash = ?",
                (token_hash,),
            )
            linha = cursor.fetchone()
            if linha:
                return RefreshRegistro(
                    usuario_id=linha[0], expira_em=linha[1], revogado=bool(linha[2])
                )
            return None

    async def revogar_refresh(self, token_hash: str) -> bool:
        """Revoga o token. Devolve False se ele já estava revogado ou não existe."""
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "UPDATE refresh_token SET revogado = 1 WHERE token_hash = ? AND revogado = 0",
                (token_hash,),
            )
            conexao.commit()
            return cursor.rowcount > 0

    async def revogar_todos_refresh(self, usuario_id: int) -> None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "UPDATE refresh_token SET revogado = 1 WHERE usuario_id = ?",
                (usuario_id,),
            )
            conexao.commit()
    async def buscar_usuario_email(self, email: str) -> Usuario | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("SELECT id, nome, email FROM usuario WHERE email = ?", (email,))
            linha = cursor.fetchone()
            if linha:
                return Usuario(id_=linha[0], nome=linha[1], email=linha[2])
            return None

    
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
        return Usuario(id_=usuario_id, nome=usuario.nome, email=usuario.email)

    async def atualizar_usuario(
        self, usuario_id: int, usuario: UsuarioCriarAtualizar
    ) -> Usuario | None:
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
            cursor.execute("DELETE FROM refresh_token WHERE usuario_id = ?", (usuario_id,))
            cursor.execute("DELETE FROM usuario WHERE id = ?", (usuario_id,))
            conexao.commit()
            return cursor.rowcount > 0