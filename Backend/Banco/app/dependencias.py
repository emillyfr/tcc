from fastapi import Depends
from typing  import Annotated

from Backend.Banco.app.bd.local import BancoDeDados
from Backend.Banco.app.bd.usuario_repositorio import UsuarioRepositorio

banco_de_dados = BancoDeDados()

def obter_banco_de_dados() -> BancoDeDados:
    return banco_de_dados

def obter_usuario_repositorio(banco_de_dados_local: Annotated[BancoDeDados, Depends(obter_banco_de_dados)]) -> 'UsuarioRepositorio':
    return UsuarioRepositorio(banco_de_dados)
