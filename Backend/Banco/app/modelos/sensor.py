from pydantic import BaseModel

class Sensor(BaseModel):
    id_: int
    talhao_id: int
    tipo: str
    identificador: str


class SensorCriar(BaseModel):
    talhao_id: int
    tipo: str
    identificador: str


class SensorAtualizar(BaseModel):
    tipo: str | None = None