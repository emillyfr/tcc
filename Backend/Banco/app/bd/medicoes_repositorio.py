
from Backend.Banco.app.bd.local import BancoDeDados
from Backend.Banco.app.modelos.medicao import Medicao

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