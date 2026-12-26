# LeT R1｜36 張事前凍結視覺盲測（2026-12-25）

## 判定
- 官方權重載入與推論：PASS。固定 revision 0aa81a0bf9a94407af116fb0e61fa0e6d4fda091；1,968,448,696 bytes，官方 SHA-256 3f3f13b20ff7fa0848c9bd314535b2ebbf9764f919147a094b5c4b1b2de4d12d 核對一致；模型附屬 8 檔 hash 核對一致。原模型無訓練。原作者程式 import 本地檔，offline。補測載入 missing/unexpected/mismatched/error 均空；transformers 有模型型別提示，保留日誌。
- 預先凍結的兩候選讀出：FAIL。36 張、兩個無圖控制，共38筆；原始預測 SHA-256 951b882049d8eb258aba4bba1fd968512391baad78e6cedd5fb38a5183936000。gold 在推論結果封存後才供評分；原程式、協議、題集、gold SHA與12/24封存一致；36張圖雜湊全驗。同批為合成靜態圖及拼圖，不是影片串流。

| 預先凍結主讀出 | 數量 | 運動方向 |
|---|---:|---:|
| 明確揭露正確 | 6/12 | 6/12 |
| 共享歧義保留兩候選（各≥0.1） | 0/6 | 6/6 |
| 成對兩真值的機率都上升 | 6/6 | 0/6 |
| 共享圖兩候選全詞表總量（平均） | 42.60985% | 0.13919% |
| 兩候選真值機率平均增加 | 0.94736 pp | 0.17467 pp |

兩類均未達預定 ≥9/12。每一張數量揭露均選 two；每一張方向揭露均選 right。secondary mixture_conditional 的四項計數與主讀出相同，非獨立模型。無圖時 count 的 two 條件機率99.953%，motion right 63.593%；分享圖方向相對接近均分，但全詞表總質量很低，不等於模型已保存兩候選。數量有相對反應，未能翻轉指定二選一答案。

## 封存後補充診斷（不改原分數）
原始 full-vocabulary top1：單球 6/6 均 an；雙球 6/6 均 two。單球的候選 one 平均條件1.9908%，而實際模型可用不定冠詞。使用作者原生 caption()，同一組圖、固定 noise seed 20261224、max_new_tokens=20，批次6，不給指定文字前綴。生成 36 張自由描述，原始12題數量的領頭詞單球6/6「A / An / The」單數；雙球6/6「Two」。不能算獨立泛化或完整描述12/12：例如單球生成「An orange and blue circle with the center.」，雙球生成「Two yellow circles with one red circle on the other.」等，顏色或額外細節可能幻覺。雙球/單球的輸出措辭在這批有差異，證明原二選一讀出不夠涵蓋自然語言。方向左右兩條歷史生成完全相同 caption 6/6，例如「Four squares with green dots on them.」且三格錯述四格；方向仍未確認可讀。這是事後診斷，不能把原 R1 改判 PASS。

## 實際硬體量測
244 RTX3090；PyTorch 2.14.1+cu132，Transformers 5.17.0，Pillow 12.2.0，既有本地依賴。bfloat16 主模型，作者保留圖像 encoder 與 text readout FP32。主推論22.562s（模型內評分迴圈6.17s，含兩個無圖控制），22 個 GPU 樣本，板卡積分0.45242 Wh，最高244.16 W / 40°C / 3723 MiB（含桌面既有顯存）。事後 caption 12.937s，13樣本、0.43340 Wh，最高327.85 W / 46°C / 3820 MiB。兩次合計GPU觀測0.88582 Wh，不是整機電費；取樣時間窗含載入，不能當精密單張能耗。兩程序退出0，GPU釋放，最後1642 MiB / 34°C。

## 建議（未啟動 R2）
固定原始權重，獨立新圖與預定語義讀出（含 one/a/an、two，必要時固定問答詞槽），避免將文字措辭誤當視覺缺失。加入簡單像素幾何基準；方向只改前兩格交換且末格固定，先以獨立考官書面定義合法方向及三格順序，不能將靜態拼圖當時間記憶。若用 patch probe，訓練校準圖與全新留出圖分離，才能區別視覺特徵缺失與語言讀出問題。原主試驗不重調 prompt、不重算分數。

來源：https://huggingface.co/sihanxu/let-0.16b/tree/0aa81a0bf9a94407af116fb0e61fa0e6d4fda091 ；https://sihanxu.me/large-embedding-transformer
