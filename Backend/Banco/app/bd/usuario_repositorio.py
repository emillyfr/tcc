from Backend.Banco.app.bd.local import BancoDeDados
from Backend.Banco.app.modelos.usuario import Usuario, UsuarioCriarAtualizar

class UsuarioRepositorio:
    def __init__(self,bd:BancoDeDados):
        self.bd =bd 
        
    async def buscar_usuario_por_email_senha(self,email: str, senha: str) -> Usuario | None:
          with self.bd.conectar() as conexao:     
                cursor = conexao.cursor()
                cursor.execute("SELECT id, nome, email FROM usuario WHERE email = ? AND senha = ?",(email, senha))
                linha = cursor.fetchone()
                if linha:
                    return Usuario(id_=linha[0],nome=linha[1],email=linha[2])
                return None
            
    async def buscar_usuario_email(self,email: str) -> Usuario | None:
        with self.bd.conectar() as conexao:     
                        cursor = conexao.cursor()
                        cursor.execute("SELECT id, nome, email FROM usuario WHERE email = ? AND senha = ?",(email, senha))
                        linha = cursor.fetchone()
                        if linha:
                            return Usuario(id_=linha[0],nome=linha[1],email=linha[2])
                        return None
     
        
    """
        async def listar_usuarios(self) -> list[Usuario]:
        with self.bd.conectar() as conexao:
                cursor = conexao.cursor()
                cursor.execute("SELECT id, nome, email, senha FROM usuario")
                linhas = cursor.fetchall()
                usuarios = [Usuario(id_=linha[0],nome=linha[1],email=linha[2],senha=linha[3])
                            for linha in linhas
                            ]
                return usuarios
    """

    async def obter_usuario(self,usuario_id:int) -> Usuario | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT id, nome, email, senha FROM usuario WHERE id = ?", (usuario_id,)
            )
            linha = cursor.fetchone()
            if linha: 
                return Usuario(id_=linha[0],nome=linha[1], email=linha[2], senha=linha[3])
            return None
        
    async def criar_usuario(self, usuario: UsuarioCriarAtualizar) -> Usuario:
        with self.bd.conectar() as conexao:
                    cursor = conexao.cursor()
                    cursor.execute(
                        "INSERT INTO usuario (nome, email, senha) VALUES (? ,? , ?)", (usuario.nome,usuario.email,usuario.senha,)
                    )
                    usuario_id = cursor.lastrowid
                    return Usuario(id_=usuario_id, nome=usuario.nome, email=usuario.email, senha=usuario.senha)
    
    async def atualizar_usuario(self,usuario_id:int, usuario:UsuarioCriarAtualizar) -> Usuario | None:
        with self.bd.conectar() as conexao:
                            cursor = conexao.cursor()
                            cursor.execute(
                                "UPDATE usuario SET nome = ?, email = ?, senha= ? WHERE id = ?", 
                                (usuario.nome,usuario.email,usuario.senha,usuario_id)
                            )
                            if cursor.rowcount == 0:
                                return None
                            
                            return Usuario(id_=usuario_id, nome=usuario.nome, email=usuario.email, senha=usuario.senha)
    async def deletar_usuario(self, usuario_id: int) -> bool:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "DELETE FROM usuario WHERE id = ?", (usuario_id,)
            )
            return cursor.rowcount > 0