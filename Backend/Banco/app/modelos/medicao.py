from pydantic import BaseModel

class Medicao(BaseModel):
    id_: int
    sensor_id: int
    valor: float
    data_hora: str


class MedicaoCriar(BaseModel):
    identificador: str  
    valor: float