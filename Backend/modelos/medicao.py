from pydantic import BaseModel, Field

class Medicao(BaseModel):
    id_: int
    sensor_id: int
    valor: float
    data_hora: str


class MedicaoCriar(BaseModel):
    identificador: str = Field(min_length=1, max_length=100) 
    valor: float = Field(allow_inf_nan=False)