# JEPA | Independent evidence and world-model experiments

**獨立研究：Joint-Embedding Predictive Architecture（JEPA）與世界模型驗收**

這個專案記錄我們實際做過的實驗、失敗案例、判分及其適用範圍。它不是任何上游模型的官方專案，不宣稱提出新的通用智能架構。核心問題：**觀測到訊號，不等於已正確辨識、定位或理解原因；分數更高亦不等於世界模型知道更多。**

## 首批公開資料（R0，2026-12-26）

| 實驗 | 數據 | 判斷 |
| --- | --- | --- |
| V-JEPA 2 P0 | 8 留出場景×4 條件；凍結 encoder 15/32，亮度標準化差分 32/32 | 指定讀出器失敗；不能說 encoder 無相關訊息 |
| P1 相機轉動／背景反轉 | 128 對×4 條件；三種條件完整影片逐像素相同；固定外部地標 256/256 | 無可辨識錨點時不應硬猜。合成實驗，非實體感測 |
| 360°-JEPA R5-D 幾何 | 31 對不同影像、1 合成場景；幾何合法集合 31/31，RGB 硬選 16/31 | 對稱下多解；最高分並不保證唯一真值 |
| R5-D A2 三模型 | 原始全圖 Top-1 各 2/48；無光點參照增量 JEPA-C 33/48、JEPA-P 33/48、DINOv3-L 9/48 | 方向訊號可能存在但未被原讀法取出；非盲新場景 |
| R5-E 三折場景隔離讀出 | C 47/48、P 48/48、DINO 48/48 Top-1；2° 正解光線殘差驗收分別 5/48、5/48、4/48 | 排名與精度分開；HOLD precision |
| R5-D A3 | 三模型局部補全增量各 48/48；純位置 C 48/48、P 47/48、DINO 42/48 | 外加讀出器有效於六個既有場景；不等於模型本身已泛化。Linux 原驗證器末位浮點不一致 |
| INTACT R24–R29 | 合成付費觀測、感測器矛盾、共源投票及可干預性 | 不是原生 INTACT-JEPA 訓練或真機驗證；R29 尚無有效主動查證改善證據 |
| Mirror-JEPA R3 | 5 個合成房間；主房間 288 局，候選政策模型對照 | 可辨識性依允許干預、觀察與模型集合而變 |
| Sphere-WM R1 | 144 個雙壺合成時間配對；非空平均 0/144，槽、固定分母平均與開環皆 45→134/144 | 槽並非唯一解；不是原模型的 LIBERO 機器人結果 |
| LeT R1（相關對照） | 36 張合成圖；指定答案與自由描述分開 | 讀出失敗不等於表徵資訊不存在；LeT 非原生影片模型 |

詳閱各子目錄的原始報告、結果 CSV/JSON 和可公開的實驗程式。R0 是首批經過內容審查的選集，並非所有歷史封存，亦非完整可重跑模型環境。有些報告引用原封存中尚未公開的檔案，本版未宣稱已完整重現。未提供模型權重、私人通訊、私人路徑或第三方模型程式。上游獨立授權適用於各自資產；此公開庫不代表授予未指定的再散布授權。

## Evidence gates
- PASS：通過明確指定測試及負對照，僅限該模型、資料、讀出器和驗收條件。
- FAIL：指定驗收未通過，不自動否定所有可能讀出方式。
- HOLD：證據不足、精度待核、模型實跑未完成或程序不一致。
- UNKNOWN：給定資訊不足以作唯一判斷，不以猜測補足。

## Provenance and reproduction
`PROVENANCE.json` 為每個選入檔案保存來源封存名稱、原成員、來源 SHA-256 與資料 SHA-256。 `SHA256SUMS.txt` 可用 `sha256sum -c SHA256SUMS.txt` 核對本版。不把數據檔存在等同於已獨立驗證全部底層模型推論。合成研究和模型實測資料分開；繼續擴充時用新版本、新場景與預先凍結判準。

## Upstream references
- [Meta V-JEPA 2](https://github.com/facebookresearch/vjepa2)
- [360°-JEPA](https://github.com/DeepCybo-PhysAI/360-JEPA) · [paper v2](https://arxiv.org/html/2612.22573v2)
- [INTACT-JEPA](https://github.com/zju3dv/INTACT-JEPA) — associated research questions, not a claim of reproducing its benchmark
- [Sphere-WM](https://github.com/William-muskus/sphere-wm)
- [LeT](https://github.com/SihanXU/let)

**English summary.** This is an independent, evidence-gated collection of measured and synthetic experiments. We distinguish latent representations from readout, relative ranking from angular accuracy, and observational equivalence from causal identifiability. Negative and unknown results are retained. No model weights are redistributed. Results do not establish real-world generalization or autonomous understanding.
