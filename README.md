# RFID 互動粒子裝置（TouchDesigner + Arduino）

把物件放到 RFID 讀卡器上，畫面中的粒子會先散開，再聚合成該物件的形狀。

| 標籤 | 物件 | 畫面上的模型 |
|---|---|---|
| ID:1 | 玩偶 | bunny |
| ID:2 | 相機 | camera |
| ID:3 | 礦石 | stone |
| ID:4 | 小卡 | card |

## 需要準備

- macOS
- **TouchDesigner 2025.33230**（非商業授權即可；非商業版最大解析度 1280）
- Arduino IDE，並安裝函式庫 **MFRC522**（Arduino IDE →「程式庫管理員」搜尋 `MFRC522`）
- Arduino Uno（或腳位相同的板子）＋ RC522 RFID 讀卡模組
- 已登記的 4 個 RFID 標籤（見下方「登記新標籤」）

## 接線（RC522 → Arduino Uno）

| RC522 | Arduino Uno |
|---|---|
| SDA | 10 |
| SCK | 13 |
| MOSI | 11 |
| MISO | 12 |
| IRQ | 不接 |
| GND | GND |
| RST | 9 |
| 3.3V | 3.3V（**不要接 5V**） |

## 第一次使用

1. 用 Arduino IDE 打開 `rfid_to_td/rfid_to_td.ino`，燒錄到 Arduino。
2. **關掉 Arduino IDE 的序列埠監控視窗**（同一個序列埠一次只能給一個程式用）。
3. 插上 Arduino，用 TouchDesigner 打開 **`interactive.toe`**。
   - 永遠打開 `interactive.toe`。TD 存檔時產生的 `interactive.7.toe` 這類編號檔是備份，不用理它。
4. 序列埠會自動偵測，不用手動選。把物件放上讀卡器，畫面就會切換。

> 第一次開啟時，如果跳出 Embody 詢問是否啟用 Envoy（AI 連線功能）的視窗，選略過即可；本專案執行不需要它。

## 感應沒反應時

依序試：

1. 確認 Arduino IDE 的序列埠監控視窗已關閉。
2. 在 TD 裡找到 `serial_rfid`，把參數 **Active 關掉再打開**：會重新掃描序列埠並重連（Arduino 也會跟著重啟）。晚插 Arduino、換 USB 孔之後也要這樣做一次。
3. 還是不行就拔插 USB，再做一次第 2 步。
4. 想手動指定序列埠：把 `serial_rfid` 的 Port 參數切成 Constant 模式，從選單選 `/dev/cu.usbmodem…`。

## 登記新標籤

標籤的 UID 寫在 `rfid_to_td/rfid_to_td.ino` 的 `KNOWN_UIDS` 裡。換新標籤時：

1. 燒錄程式後，打開 Arduino IDE 的序列埠監控視窗（9600 baud）。
2. 把標籤靠近讀卡器，會看到 `ID:0` 和一行 `UID: xx xx xx xx`。
3. 把 UID 照格式填進 `KNOWN_UIDS` 對應的位置（第 1 行 = ID:1，依此類推），重新燒錄。
4. 關掉序列埠監控視窗，再回到 TD。

## 調整效果

- **散開／聚合的速度**：`lag1`（Lag CHOP）的 Lag 參數，第一個是聚合、第二個是散開，單位秒。
- **散開多久後才換模型**：`serial_rfid_callbacks.py` 最上面的 `_SCATTER_MS`（毫秒）。
- **ID 對應哪個模型**：`serial_rfid_callbacks.py` 的 `_MODEL_INDEX_BY_ID`。
- `rfid_id` 的 `active` 通道：0 = 完全散開，1 = 完全聚合。

## 檔案說明

| 檔案 | 用途 |
|---|---|
| `interactive.toe` | 主專案（永遠是最新版） |
| `serial_rfid_callbacks.py` | 收到 RFID 後切換模型、控制散開／聚合 |
| `glsl_colorize_compute.glsl` | 粒子顏色 shader（GPU） |
| `geo_points.tdxn`、`cam_main.tdxn` | 點雲算圖與攝影機的網路設定 |
| `*.obj` | 4 個物件模型 |
| `rfid_to_td/rfid_to_td.ino` | Arduino 程式 |

`.py`、`.glsl`、`.tdxn` 由專案裡的 Embody 管理，TD 開啟時會自動讀入，請和 `interactive.toe` 放在同一個資料夾，不要改名或移動。
