#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>

const char* WIFI_SSID = "...";
const char* WIFI_SENHA = "...";
const char* URL_API = "https://xxxx.trycloudflare.com/medicoes/";
const char* API_KEY = "...";                      // a mesma configurada na API
const char* IDENTIFICADOR = "sensor-umidade-01";  // o mesmo cadastrado no app

void conectarWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.begin(WIFI_SSID, WIFI_SENHA);
  while (WiFi.status() != WL_CONNECTED) delay(500);
}

void enviarMedicao(float valor) {
  WiFiClientSecure cliente;
  cliente.setInsecure();  // só para testar; veja a observação abaixo

  HTTPClient http;
  http.begin(cliente, URL_API);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("x-api-key", API_KEY);

  String corpo = String("{\"identificador\":\"") + IDENTIFICADOR +
                 "\",\"valor\":" + String(valor, 2) + "}";
  int codigo = http.POST(corpo);
  Serial.printf("HTTP %d\n", codigo);  // 201 = gravou
  http.end();
}

void setup() {
  Serial.begin(115200);
  conectarWifi();
}

void loop() {
  conectarWifi();
  float valor = analogRead(34) * 100.0 / 4095.0;  // troque pela leitura real
  enviarMedicao(valor);
  delay(10000);  // uma leitura a cada 10 s
}