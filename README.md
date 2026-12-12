# Sistema de monitoramento para agricultura familiar

 um microcontrolador ESP8266 lê um sensor
de luminosidade (LDR) e envia as medições a uma API REST, e um aplicativo Flutter exibe os
dados por propriedade, talhão e sensor.

## Como executar

### API
```bash
cd api
python -m venv venv
source venv/bin/activate      
pip install -r requirements.txt
cp .env.example .env           
uvicorn main:app --reload
```
Documentação interativa em `endereco_local/docs`.

### Aplicativo
```bash
cd app
flutter pub get
flutter run
```
Ajuste o endereço da API em `lib/...` conforme onde o app roda.

### Firmware
1. Abra `firmware/` na Arduino IDE e instale o pacote ESP8266.
2. Copie `config.example.h` para `config.h` e preencha Wi-Fi, URL da API e chave.
3. Grave na placa e acompanhe o monitor serial (115200 baud).

## Configuração

| Variável | Descrição |
|---|---|
| `API_KEY` | Chave aceita no cabeçalho `x-api-key` |
| `SECRET_KEY` | Segredo de assinatura dos tokens JWT |

## Acesso externo (opcional)

Para que o ESP8266 acesse a API fora da rede local, foi usado um túnel rápido da Cloudflare:

```bash
cloudflared tunnel --url http://localhost:8000
```

O comando imprime uma URL `https://*.trycloudflare.com`. Ela **muda a cada execução**:
copie-a para `config.h` do firmware e regrave a placa.

