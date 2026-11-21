
from Backend.bd.local import BancoDeDados
from Backend.modelos.medicao import Medicao, MedicaoCriar
from datetime import datetime
from zoneinfo import ZoneInfo

from Backend.servicos.validacao_medicao import validar_valor

FUSO_MT = ZoneInfo("America/Cuiaba")

def agora() -> str:
    return datetime.now(FUSO_MT).isoformat(timespec="seconds")


class MedicoesRepositorio:
    def __init__(self,bd:BancoDeDados):
        self.bd =bd 
        
    async def buscar_medicoes_por_usuario(
            self,
            usuario_id: int,
            sensor_id: int | None = None,
            limite: int = 100,
        ) -> list[Medicao]:
            sql = """
                SELECT m.id, m.sensor_id, m.valor, m.data_hora
                FROM medicao m
                JOIN sensor s ON s.id = m.sensor_id
                JOIN talhao t ON t.id = s.talhao_id
                JOIN propriedade p ON p.id = t.propriedade_id
                WHERE p.usuario_id = ?
            """
            parametros = [usuario_id]

            if sensor_id:
                sql += " AND m.sensor_id = ?"
                parametros.append(sensor_id)

            sql += " ORDER BY m.data_hora DESC LIMIT ?"
            parametros.append(limite)

            with self.bd.conectar() as conexao:
                cursor = conexao.cursor()
                cursor.execute(sql, parametros)
                linhas = cursor.fetchall()

            return [
                Medicao(id_=linha[0], sensor_id=linha[1], valor=linha[2], data_hora=linha[3])
                for linha in linhas
            ]
    async def registrar(self, dados: MedicaoCriar) -> Medicao | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()

            cursor.execute(
                "SELECT id, tipo FROM sensor WHERE identificador = ? AND excluido = 0",
                (dados.identificador,),
            )
            sensor = cursor.fetchone()
            print("DEBUG sensor:", sensor)  # tem que mostrar algo como (7, 'umidade')
            if sensor is None:
                return None

            sensor_id, tipo = sensor[0], sensor[1]
            valor = validar_valor(tipo, dados.valor)  # levanta ValueError se for absurdo

            cursor.execute(
                "INSERT INTO medicao (sensor_id, valor, data_hora) VALUES (?, ?, ?)",
                (sensor_id, valor, agora()),
            )
            medicao_id = cursor.lastrowid

            cursor.execute(
                "SELECT id, sensor_id, valor, data_hora FROM medicao WHERE id = ?",
                (medicao_id,),
            )
            linha = cursor.fetchone()

        return Medicao(id_=linha[0], sensor_id=linha[1], valor=linha[2], data_hora=linha[3])