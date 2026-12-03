#include <WiFi.h>
#include <ESPAsyncWebServer.h>

const char* ssid     = "globalnet";
const char* password = "changeme";

AsyncWebServer server(80);

const int thumbLedPin  = 27;
const int indexLedPin  = 26;
const int middleLedPin = 25;
const int ringLedPin   = 33;
const int pinkyLedPin  = 32;

void setLed(int pin, bool on) {
    digitalWrite(pin, on ? HIGH : LOW);
}

void setup() {
    Serial.begin(115200);

    pinMode(thumbLedPin,  OUTPUT);
    pinMode(indexLedPin,  OUTPUT);
    pinMode(middleLedPin, OUTPUT);
    pinMode(ringLedPin,   OUTPUT);
    pinMode(pinkyLedPin,  OUTPUT);

    setLed(thumbLedPin,  false);
    setLed(indexLedPin,  false);
    setLed(middleLedPin, false);
    setLed(ringLedPin,   false);
    setLed(pinkyLedPin,  false);

    Serial.println("Connecting to WiFi...");
    WiFi.begin(ssid, password);

    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
        delay(1000);
        Serial.print(".");
        attempts++;
    }

    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("\nFailed to connect to WiFi");
        return;
    }

    Serial.println("\nConnected to WiFi");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());


    server.on("/led/thumb/on", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(thumbLedPin, true);
        r->send(200, "text/plain", "thumb ON");
    });
    server.on("/led/thumb/off", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(thumbLedPin, false);
        r->send(200, "text/plain", "thumb OFF");
    });


    server.on("/led/index/on", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(indexLedPin, true);
        r->send(200, "text/plain", "index ON");
    });
    server.on("/led/index/off", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(indexLedPin, false);
        r->send(200, "text/plain", "index OFF");
    });

    server.on("/led/middle/on", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(middleLedPin, true);
        r->send(200, "text/plain", "middle ON");
    });
    server.on("/led/middle/off", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(middleLedPin, false);
        r->send(200, "text/plain", "middle OFF");
    });

    server.on("/led/ring/on", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(ringLedPin, true);
        r->send(200, "text/plain", "ring ON");
    });
    server.on("/led/ring/off", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(ringLedPin, false);
        r->send(200, "text/plain", "ring OFF");
    });

    server.on("/led/pinky/on", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(pinkyLedPin, true);
        r->send(200, "text/plain", "pinky ON");
    });
    server.on("/led/pinky/off", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(pinkyLedPin, false);
        r->send(200, "text/plain", "pinky OFF");
    });

    server.on("/led/all/off", HTTP_GET, [](AsyncWebServerRequest *r){
        setLed(thumbLedPin,  false);
        setLed(indexLedPin,  false);
        setLed(middleLedPin, false);
        setLed(ringLedPin,   false);
        setLed(pinkyLedPin,  false);
        r->send(200, "text/plain", "all OFF");
    });

    server.on("/", HTTP_GET, [](AsyncWebServerRequest *r){
        r->send(200, "text/plain", "ESP32 LED server running");
    });

    server.onNotFound([](AsyncWebServerRequest *r){
        Serial.print("404: ");
        Serial.println(r->url());
        r->send(404, "text/plain", "Not found");
    });

    server.begin();
    Serial.println("Server started");
}

void loop() {

}