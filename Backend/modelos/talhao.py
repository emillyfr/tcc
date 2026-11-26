from pydantic import BaseModel, ConfigDict, Field

class Talhao(BaseModel):
    id_: int
    propriedade_id: int
    nome: str


class TalhaoCriar(BaseModel):
    propriedade_id: int
    nome: str


class TalhaoAtualizar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    nome: str | None = Field(default=None, min_length=1, max_length=100)
 