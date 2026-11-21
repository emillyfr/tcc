from enum import Enum
from pydantic import BaseModel

class TipoSensor(str, Enum):
    UMIDADE = "umidade"        
    TEMPERATURA = "temperatura"
    LUMINOSIDADE = "luminosidade"
    PH = "ph"

class Sensor(BaseModel):
    id_: int
    talhao_id: int
    tipo: str
    identificador: str


class SensorCriar(BaseModel):
    talhao_id: int
    tipo: TipoSensor
    identificador: str


class SensorAtualizar(BaseModel):
    tipo: TipoSensor | None = None