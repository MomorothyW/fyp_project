// RFID 讀取物件，透過 USB 序列埠傳出「ID:編號」給 TouchDesigner
//
// 傳出的格式（每行一筆）：
//   ID:1   玩偶
//   ID:2   相機
//   ID:3   礦石
//   ID:4   小卡
//   ID:0   認不得的標籤（後面會多一行 UID:xx xx xx xx，方便登記新標籤）
//
// 要新增物件：把標籤靠近讀卡器，在序列監控視窗看到 UID，
// 然後照格式加一行到 KNOWN_UIDS，並把 NUM_OBJECTS 改成新的數量。

#include <SPI.h>
#include <MFRC522.h>

#define RST_PIN 9
#define SS_PIN 10  // 就是模組上的SDA接腳

MFRC522 mfrc522;   // 建立MFRC522實體

// 已登記的物件：編號 = 在清單裡的順序（從 1 開始）
const byte NUM_OBJECTS = 4;
const byte KNOWN_UIDS[NUM_OBJECTS][4] = {
  {0xC9, 0x1C, 0x57, 0xD3},  // 1 玩偶
  {0x82, 0xEE, 0x90, 0x5B},  // 2 相機
  {0x52, 0x2A, 0x8A, 0xD4},  // 3 礦石
  {0x05, 0x87, 0x25, 0x6C}   // 4 小卡
};

void setup() {
  Serial.begin(9600);  // TD 的 Serial DAT 也要設成 9600
  SPI.begin();
  mfrc522.PCD_Init(SS_PIN, RST_PIN);
  // 這裡刻意不印開機訊息，讓 TD 收到的每一行都是資料
}

// 比對剛讀到的 UID，回傳物件編號（1 到 NUM_OBJECTS），認不得就回傳 0
byte identify() {
  if (mfrc522.uid.size != 4) return 0;
  for (byte i = 0; i < NUM_OBJECTS; i++) {
    if (memcmp(mfrc522.uid.uidByte, KNOWN_UIDS[i], 4) == 0) {
      return i + 1;
    }
  }
  return 0;
}

void loop() {
  if (mfrc522.PICC_IsNewCardPresent() && mfrc522.PICC_ReadCardSerial()) {
    byte id = identify();

    Serial.print("ID:");
    Serial.println(id);

    // 認不得的標籤：多印出 UID，方便你登記
    if (id == 0) {
      Serial.print("UID:");
      dump_byte_array(mfrc522.uid.uidByte, mfrc522.uid.size);
      Serial.println();
    }

    // 卡片進入停止模式
    mfrc522.PICC_HaltA();
    mfrc522.PCD_StopCrypto1();
  }
}

// 把UID用16進位印出來
void dump_byte_array(byte *buffer, byte bufferSize) {
  for (byte i = 0; i < bufferSize; i++) {
    Serial.print(buffer[i] < 0x10 ? " 0" : " ");
    Serial.print(buffer[i], HEX);
  }
}
