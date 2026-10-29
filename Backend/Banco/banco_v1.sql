CREATE TABLE usuario (
    id INTEGER PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha VARCHAR(255) NOT NULL,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE propriedade (
    id INTEGER PRIMARY KEY,
    usuario_id INTEGER NOT NULL,
    nome VARCHAR(100) NOT NULL,
    localizacao VARCHAR(200),

    FOREIGN KEY (usuario_id)
        REFERENCES usuario(id)
);


CREATE TABLE talhao (
    id INTEGER PRIMARY KEY,
    propriedade_id INTEGER NOT NULL,
    nome VARCHAR(100) NOT NULL,

    FOREIGN KEY (propriedade_id)
        REFERENCES propriedade(id)
);


CREATE TABLE sensor (
    id SERIAL PRIMARY KEY,
    talhao_id INTEGER NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    identificador VARCHAR(100) UNIQUE NOT NULL,

    FOREIGN KEY (talhao_id)
        REFERENCES talhao(id)
);


CREATE TABLE medicao (
    id INTEGER PRIMARY KEY,
    sensor_id INTEGER NOT NULL,
    valor NUMERIC NOT NULL,
    data_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (sensor_id)
        REFERENCES sensor(id)
);