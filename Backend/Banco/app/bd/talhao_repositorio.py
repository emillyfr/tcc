from Backend.Banco.app.bd.local import BancoDeDados
from Backend.Banco.app.modelos.talhao import Talhao, TalhaoAtualizar, TalhaoCriar



_DONO_DO_TALHAO = "propriedade_id IN (SELECT id FROM propriedade WHERE usuario_id = ?)"


class TalhaoRepositorio:
    def __init__(self, bd: BancoDeDados):
        self.bd = bd

    async def propriedade_pertence_ao_usuario(self, propriedade_id: int, usuario_id: int) -> bool:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT id FROM propriedade WHERE id = ? AND usuario_id = ?",
                (propriedade_id, usuario_id),
            )
            return cursor.fetchone() is not None

    async def criar(self, dados: TalhaoCriar) -> Talhao:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "INSERT INTO talhao (propriedade_id, nome) VALUES (?, ?)",
                (dados.propriedade_id, dados.nome),
            )
            conexao.commit()
            talhao_id = cursor.lastrowid
        return Talhao(id_=talhao_id, propriedade_id=dados.propriedade_id, nome=dados.nome)

    async def listar_por_usuario(
        self, usuario_id: int, propriedade_id: int | None = None
    ) -> list[Talhao]:
        sql = """
            SELECT t.id, t.propriedade_id, t.nome
            FROM talhao t
            JOIN propriedade p ON p.id = t.propriedade_id
            WHERE p.usuario_id = ? AND t.excluido = 0
        """
        parametros = [usuario_id]
        if propriedade_id:
            sql += " AND t.propriedade_id = ?"
            parametros.append(propriedade_id)

        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(sql, parametros)
            linhas = cursor.fetchall()
        return [Talhao(id_=l[0], propriedade_id=l[1], nome=l[2]) for l in linhas]

    async def buscar_por_id(self, talhao_id: int, usuario_id: int) -> Talhao | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                """
                SELECT t.id, t.propriedade_id, t.nome
                FROM talhao t
                JOIN propriedade p ON p.id = t.propriedade_id
                WHERE t.id = ? AND p.usuario_id = ? AND t.excluido = 0
                """,
                (talhao_id, usuario_id),
            )
            linha = cursor.fetchone()
        if linha:
            return Talhao(id_=linha[0], propriedade_id=linha[1], nome=linha[2])
        return None

    async def atualizar(
        self, talhao_id: int, usuario_id: int, dados: TalhaoAtualizar
    ) -> Talhao | None:
        campos = dados.model_dump(exclude_none=True)
        if not campos:
            return await self.buscar_por_id(talhao_id, usuario_id)

        set_sql = ", ".join(f"{coluna} = ?" for coluna in campos)
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                f"""
                UPDATE talhao SET {set_sql}
                WHERE id = ? AND excluido = 0 AND {_DONO_DO_TALHAO}
                """,
                [*campos.values(), talhao_id, usuario_id],
            )
            conexao.commit()
            if cursor.rowcount == 0:  # não existe, é de outro dono ou já foi excluído
                return None
        return await self.buscar_por_id(talhao_id, usuario_id)

    async def remover(self, talhao_id: int, usuario_id: int) -> bool:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                f"""
                UPDATE talhao SET excluido = 1
                WHERE id = ? AND excluido = 0 AND {_DONO_DO_TALHAO}
                """,
                (talhao_id, usuario_id),
            )
            if cursor.rowcount == 0:
                return False

          
            cursor.execute(
                "UPDATE sensor SET excluido = 1 WHERE talhao_id = ? AND excluido = 0",
                (talhao_id,),
            )
            conexao.commit()
            return True