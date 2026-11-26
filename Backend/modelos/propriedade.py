
from pydantic import BaseModel, ConfigDict, Field
from Backend.modelos.talhao import Talhao
class Propriedade(BaseModel):

    id_ : int
    usuario_id : int
    nome : str
    localizacao : str | None
    
class PropriedadeCriar(BaseModel):
    nome: str
    localizacao: str | None = None


class PropriedadeAtualizar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    localizacao: str | None = None


class PropriedadeComTalhoes(BaseModel):
    id_: int
    usuario_id: int
    nome: str
    localizacao: str | None = None
    talhoes: list[Talhao] = []

