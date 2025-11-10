#include <Arduino.h>
#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClientSecure.h>
#include <NTPClient.h>
#include <WiFiUdp.h>

// กำหนด WiFi SSID และ Password
// ssid คือชื่อเครือข่าย WiFi ที่ต้องการเชื่อมต่อ (เช่น ชื่อที่เห็นในมือถือ/คอมเวลาเลือก WiFi)
const char* ssid = "Wanida";
const char* password = "11111111";

WiFiUDP ntpUDP;
NTPClient timeClient(ntpUDP, "pool.ntp.org", 7 * 3600, 60000); // GMT+7, อัปเดตทุก 60 วินาที

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);

  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected");
  timeClient.begin();
}

void loop() {
  timeClient.update();
  int currentHour = timeClient.getHours();
  int currentMinute = timeClient.getMinutes();

  // เช็คเวลา 18:35
  if (currentHour == 18 && currentMinute == 42) {
    WiFiClientSecure client;
    client.setInsecure();

    HTTPClient http;
    http.begin(client, "https://jaiya-sta.onrender.com/number/one");
    int httpCode = http.GET();

    if (httpCode == HTTP_CODE_OK) {
      String payload = http.getString();
      Serial.print("Time: ");
      Serial.print(currentHour);
      Serial.print(":");
      Serial.print(currentMinute);
      Serial.print(" | Payload: ");
      Serial.println(payload);

      int number = payload.indexOf("\"number\":") != -1 ? payload.substring(payload.indexOf(":") + 1, payload.indexOf("}")).toInt() : 0;

      if (number == 1) {
        digitalWrite(LED_BUILTIN, LOW);  // เปิดไฟค้าง
        Serial.println("LED ON (hold)");
      } else if (number == 2) {
        // เปิด/ปิดไฟกระพริบ
        digitalWrite(LED_BUILTIN, LOW);
        delay(500);
        digitalWrite(LED_BUILTIN, HIGH);
        delay(500);
        Serial.println("LED BLINK");
      } else {
        digitalWrite(LED_BUILTIN, HIGH); // ปิดไฟ
        Serial.println("LED OFF");
      }
    } else {
      digitalWrite(LED_BUILTIN, HIGH);
      Serial.print("HTTP Error: ");
      Serial.println(httpCode);
    }
    http.end();
    delay(60000); // รอ 1 นาที ไม่ต้องดึงซ้ำในนาทีเดียวกัน
  } else {
    digitalWrite(LED_BUILTIN, HIGH); // ปิดไฟถ้าไม่ตรงเวลา
    delay(1000);
  }
}