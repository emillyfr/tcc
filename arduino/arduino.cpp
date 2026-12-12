#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClientSecure.h>


const char *WIFI_SSID = "";
const char *WIFI_SENHA = "";
const char* URL_API = "";
const char* API_KEY = "";  
const char* ID_LUMINOSIDADE = "LDR10-LUM-01";

WiFiClientSecure cliente;
HTTPClient http;

void conectarWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.begin(WIFI_SSID, WIFI_SENHA);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(F("."));
  }
  Serial.println(F("\nWiFi conectado!"));
}

bool enviarMedicao(const char* identificador, float valor) {
  cliente.setInsecure();   // só para testar
  http.setTimeout(10000);
  http.setReuse(false);
  if (!http.begin(cliente, URL_API)) {
    Serial.println(F("Falha ao iniciar a conexão HTTP"));
    return false;
  }
  http.addHeader(F("Content-Type"), F("application/json"));
  http.addHeader(F("x-api-key"), API_KEY);
  IPAddress ip;
  unsigned long t1 = millis();
  WiFi.hostByName("SEU-HOST-DO-TUNEL", ip);  
  Serial.printf("DNS: %lu ms\n", millis() - t1);
  char corpo[96];
  snprintf(corpo, sizeof(corpo),
           "{\"identificador\":\"%s\",\"valor\":%.2f}", identificador, valor);

  unsigned long t0 = millis();
  int codigo = http.POST(corpo);
  Serial.printf("%s -> HTTP %d (%lu ms)\n", identificador, codigo, millis() - t0);
  http.end();
  return codigo == 201;
}

void setup() {
  Serial.begin(115200);
  WiFi.setSleepMode(WIFI_NONE_SLEEP);
  delay(1000);
  conectarWifi();
}

void loop() {
  conectarWifi();

  int luz = analogRead(A0);   
  Serial.printf("Luminosidade: %d\n", luz);
  enviarMedicao(ID_LUMINOSIDADE, luz);
  Serial.printf("Heap livre: %u bytes\n", ESP.getFreeHeap());
  delay(15000);
}