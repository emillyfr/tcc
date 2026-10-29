
from pydantic import BaseModel
from Backend.Banco.app.modelos.talhao import Talhao
class Propriedade(BaseModel):

    id_ : int
    usuario_id : int
    nome : str
    localizacao : str | None
    
class PropriedadeCriar(BaseModel):
    nome: str
    localizacao: str | None = None


class PropriedadeAtualizar(BaseModel):
    nome: str | None = None
    localizacao: str | None = None


class PropriedadeComTalhoes(BaseModel):
    id_: int
    usuario_id: int
    nome: str
    localizacao: str | None = None
    talhoes: list[Talhao] = []

