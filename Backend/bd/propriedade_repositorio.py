from Backend.bd.local import BancoDeDados
from Backend.modelos.propriedade import Propriedade,PropriedadeAtualizar,PropriedadeCriar


class PropriedadeRepositorio:
    def __init__(self,bd:BancoDeDados):
            self.bd =bd 
            
    async def criar(self, usuario_id: int, dados: PropriedadeCriar) -> Propriedade:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "INSERT INTO propriedade (usuario_id, nome, localizacao) VALUES (?, ?, ?)",
                (usuario_id, dados.nome, dados.localizacao),
            )
            propriedade_id = cursor.lastrowid
        return Propriedade(
            id_=propriedade_id, usuario_id=usuario_id,
            nome=dados.nome, localizacao=dados.localizacao,
        )

    async def listar_por_usuario(self, usuario_id: int) -> list[Propriedade]:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT id, usuario_id, nome, localizacao FROM propriedade "
                "WHERE usuario_id = ? AND excluido = 0",
                (usuario_id,),
            )
            linhas = cursor.fetchall()
        return [Propriedade(id_=l[0], usuario_id=l[1], nome=l[2], localizacao=l[3]) for l in linhas]

    async def buscar_por_id(self, propriedade_id: int, usuario_id: int) -> Propriedade | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT id, usuario_id, nome, localizacao FROM propriedade "
                "WHERE id = ? AND usuario_id = ? AND excluido = 0",
                (propriedade_id, usuario_id),
            )
            linha = cursor.fetchone()
        if linha:
            return Propriedade(id_=linha[0], usuario_id=linha[1], nome=linha[2], localizacao=linha[3])
        return None


    async def atualizar(
    self, propriedade_id: int, usuario_id: int, dados: PropriedadeAtualizar
    ) -> Propriedade | None:
        campos = dados.model_dump(exclude_none=True)
        if not campos:
            return await self.buscar_por_id(propriedade_id, usuario_id)

        set_sql = ", ".join(f"{coluna} = ?" for coluna in campos)
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                f"UPDATE propriedade SET {set_sql} "
                "WHERE id = ? AND usuario_id = ? AND excluido = 0",
                [*campos.values(), propriedade_id, usuario_id],
            )
            if cursor.rowcount == 0:  # não existe, é de outro usuário ou já foi excluída
                return None
        # fora do with: a alteração já foi gravada
        return await self.buscar_por_id(propriedade_id, usuario_id)

    async def remover(self, propriedade_id: int, usuario_id: int) -> bool:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "UPDATE propriedade SET excluido = 1 "
                "WHERE id = ? AND usuario_id = ? AND excluido = 0",
                (propriedade_id, usuario_id),
            )
            if cursor.rowcount == 0:
                return False

           
            cursor.execute(
                """
                UPDATE sensor SET excluido = 1
                WHERE excluido = 0
                AND talhao_id IN (SELECT id FROM talhao WHERE propriedade_id = ?)
                """,
                (propriedade_id,),
            )
            cursor.execute(
                "UPDATE talhao SET excluido = 1 WHERE propriedade_id = ? AND excluido = 0",
                (propriedade_id,),
            )
            return True