from pydantic import BaseModel

class Talhao(BaseModel):
    id_: int
    propriedade_id: int
    nome: str


class TalhaoCriar(BaseModel):
    propriedade_id: int
    nome: str


class TalhaoAtualizar(BaseModel):
    nome: str | None = None
 