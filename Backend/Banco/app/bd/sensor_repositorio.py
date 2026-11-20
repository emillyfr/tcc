import sqlite3

from Backend.Banco.app.bd.local import BancoDeDados
from Backend.Banco.app.modelos.sensor import Sensor, SensorAtualizar, SensorCriar

_DONO_DO_SENSOR = """
    talhao_id IN (
        SELECT t.id FROM talhao t
        JOIN propriedade p ON p.id = t.propriedade_id
        WHERE p.usuario_id = ?
    )
"""


class SensorRepositorio:
    def __init__(self, bd: BancoDeDados):
        self.bd = bd

    async def talhao_pertence_ao_usuario(self, talhao_id: int, usuario_id: int) -> bool:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                """
                SELECT t.id FROM talhao t
                JOIN propriedade p ON p.id = t.propriedade_id
                WHERE t.id = ? AND p.usuario_id = ?
                AND t.excluido = 0 AND p.excluido = 0
                """,
                (talhao_id, usuario_id),
            )
            return cursor.fetchone() is not None

    async def criar(self, dados: SensorCriar) -> Sensor:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    "INSERT INTO sensor (talhao_id, tipo, identificador) VALUES (?, ?, ?)",
                    (dados.talhao_id, dados.tipo, dados.identificador),
                )
            except sqlite3.IntegrityError as erro:
                if "UNIQUE" in str(erro):
                    raise ValueError("Identificador de sensor já em uso") from erro
                raise
            sensor_id = cursor.lastrowid
        return Sensor(
            id_=sensor_id,
            talhao_id=dados.talhao_id,
            tipo=dados.tipo,
            identificador=dados.identificador,
        )
        

    async def listar_por_usuario(
        self, usuario_id: int, talhao_id: int | None = None
    ) -> list[Sensor]:
        sql = """
            SELECT s.id, s.talhao_id, s.tipo, s.identificador
            FROM sensor s
            JOIN talhao t ON t.id = s.talhao_id
            JOIN propriedade p ON p.id = t.propriedade_id
            WHERE p.usuario_id = ? AND s.excluido = 0
        """
        parametros = [usuario_id]
        if talhao_id:
            sql += " AND s.talhao_id = ?"
            parametros.append(talhao_id)

        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(sql, parametros)
            linhas = cursor.fetchall()
        return [
            Sensor(id_=l[0], talhao_id=l[1], tipo=l[2], identificador=l[3])
            for l in linhas
        ]

    async def buscar_por_id(self, sensor_id: int, usuario_id: int) -> Sensor | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                """
                SELECT s.id, s.talhao_id, s.tipo, s.identificador
                FROM sensor s
                JOIN talhao t ON t.id = s.talhao_id
                JOIN propriedade p ON p.id = t.propriedade_id
                WHERE s.id = ? AND p.usuario_id = ? AND s.excluido = 0
                """,
                (sensor_id, usuario_id),
            )
            linha = cursor.fetchone()
        if linha:
            return Sensor(id_=linha[0], talhao_id=linha[1], tipo=linha[2], identificador=linha[3])
        return None

    async def atualizar(
        self, sensor_id: int, usuario_id: int, dados: SensorAtualizar
    ) -> Sensor | None:
        campos = dados.model_dump(mode="json", exclude_none=True)
        if not campos:
            return await self.buscar_por_id(sensor_id, usuario_id)

        set_sql = ", ".join(f"{coluna} = ?" for coluna in campos)
        sql = f"""
            UPDATE sensor SET {set_sql}
            WHERE id = ? AND excluido = 0 AND {_DONO_DO_SENSOR}
        """
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(sql, [*campos.values(), sensor_id, usuario_id])
            conexao.commit()
            if cursor.rowcount == 0:  
                return None
        return await self.buscar_por_id(sensor_id, usuario_id)

    async def remover(self, sensor_id: int, usuario_id: int) -> bool:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                """
                UPDATE sensor SET excluido = 1
                WHERE id = ? AND excluido = 0
                AND talhao_id IN (
                    SELECT t.id FROM talhao t
                    JOIN propriedade p ON p.id = t.propriedade_id
                    WHERE p.usuario_id = ?
                )
                """,
                (sensor_id, usuario_id),
            )
            return cursor.rowcount > 0