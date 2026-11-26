import sqlite3
from contextlib import contextmanager

class BancoDeDados():
    def __init__(self, nome_arquivo="Sistema.db"):
        self.nome_arquivo = nome_arquivo
        self.inicializar_banco()
    
    @contextmanager
    def conectar(self):
        conexao = sqlite3.connect(self.nome_arquivo)
        try:
            yield conexao
            conexao.commit()
        except Exception as e:
            conexao.rollback()
            raise e
        finally:
            conexao.close()
            
    def _garantir_coluna(self, cursor, tabela: str, coluna: str, definicao: str):
        colunas = [linha[1] for linha in cursor.execute(f"PRAGMA table_info({tabela})")]
        if coluna not in colunas:
            cursor.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {definicao}")        
            
    def inicializar_banco(self):
        with self.conectar( ) as conexao:
            cursor = conexao.cursor()
            cursor.execute('''
                        CREATE TABLE IF NOT EXISTS  usuario (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            nome VARCHAR(100) NOT NULL,
                            email VARCHAR(150) NOT NULL UNIQUE,
                            senha VARCHAR(255) NOT NULL,
                            criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                        );   ''')
            cursor.execute(''' 
                        
                        CREATE TABLE IF NOT EXISTS propriedade (
                            id INTEGER PRIMARY KEY,
                            usuario_id INTEGER NOT NULL,
                            nome VARCHAR(100) NOT NULL,
                            localizacao VARCHAR(200),

                            FOREIGN KEY (usuario_id)
                                REFERENCES usuario(id)
                        );
                        ''');
            cursor.execute('''


                        CREATE TABLE IF NOT EXISTS talhao (
                            id INTEGER PRIMARY KEY,
                            propriedade_id INTEGER NOT NULL,
                            nome VARCHAR(100) NOT NULL,

                            FOREIGN KEY (propriedade_id)
                                REFERENCES propriedade(id)
                        );
                        ''');

            cursor.execute('''
                        CREATE TABLE IF NOT EXISTS sensor (
                            id INTEGER PRIMARY KEY,
                            talhao_id INTEGER NOT NULL,
                            tipo VARCHAR(50) NOT NULL,
                            identificador VARCHAR(100) UNIQUE NOT NULL,

                            FOREIGN KEY (talhao_id)
                                REFERENCES talhao(id)
                        );
                        ''');
            cursor.execute('''


                        CREATE TABLE IF NOT EXISTS medicao (
                            id INTEGER PRIMARY KEY,
                            sensor_id INTEGER NOT NULL,
                            valor NUMERIC NOT NULL,
                            data_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

                            FOREIGN KEY (sensor_id)
                                REFERENCES sensor(id)
                        );
                '''
            )
            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS refresh_token (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            usuario_id INTEGER NOT NULL,
                            token_hash TEXT NOT NULL UNIQUE,
                            expira_em TEXT NOT NULL,
                            revogado INTEGER NOT NULL DEFAULT 0,
                            FOREIGN KEY (usuario_id) REFERENCES usuario(id) ON DELETE CASCADE   
                            );
                           '''     
            )
            
           
           
            self._garantir_coluna(cursor, "talhao", "excluido", "INTEGER NOT NULL DEFAULT 0")
            self._garantir_coluna(cursor, "sensor", "excluido", "INTEGER NOT NULL DEFAULT 0")
            self._garantir_coluna(cursor, "propriedade", "excluido", "INTEGER NOT NULL DEFAULT 0")
                        
            print("Banco de dados inicializado")
            conexao.commit()
