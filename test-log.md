# 2026-12-10 測試記錄

版本 v1.0，Skill `macau-layer-atlas`。當前 Codex 會話按 SKILL.md 的規則，通過 shell 調用同目錄工具。Python 3.9.6 / rhino3dm 8.35.0 / Pillow 11.3.0。下列輸出檔案及命令結果均可核查。

| 測試 | 輸入 / 模式 | 預期 | 實際與判斷 |
|---|---|---|---|
| T1 完整輸入 | site-v7.3dm / context | 四層成圖，PNG 可打開 | 通過。1400 × 1400，繪制面數 41 / 14 / 85 / 212。[工具輸出](evidence/t1-context.json) |
| T2 合理變化 | 同一模型 / open | 同一研究窗，隱藏建築 | 通過。尺寸、範圍、模型哈希一致。其餘三層面數一致，建築從 212 降為 0。[工具輸出](evidence/t2-open.json) |
| T4 缺檔案（舊編號 T3） | absent.3dm / context | 報告缺項並停止 | 通過。退出碼 2，報告需要現存 .3dm，未創建 PNG。[工具輸出](evidence/t3.txt) |

初版使用原點附近研究窗。合法模型首次調用返回缺少可繪製圖層，進一步定位為 water。檢查模型發現同時具備四層的副本位於南側，將窗口修改為 X ±315 m、Y −1525 至 −895 m。隨後按同一窗口復測。

原始 CLI 證據沿用當時編號：舊 T3 是本版 T4 缺檔測試。現行 T3 是 AI 透視，詳見下方。

## 獨立 CLI 顯式復測

在原測試提交 a68230055bab 的獨立克隆中，通過 Codex CLI 0.155.0 顯式使用 `$macau-layer-atlas`。CLI 讀取所提交的 SKILL.md，執行腳本並寫入 `cli-check/context.png`。成功退出，圖像與隨倉庫提供的 T1 逐位元組相同。復測僅驗證顯式調用。

[環境與調用記錄](evidence/codex-cli-status.txt) · [原始事件摘錄](evidence/codex-explicit.jsonl)

## 繁體版獨立 CLI 復測

在繁體版提交 `c784f9155035` 的乾淨克隆中顯式呼叫 `$macau-layer-atlas`。CLI 讀取 Skill 後重跑 T1、T2、T3。前兩張圖與隨附示例逐位元組一致；T3 退出碼為 2，而且沒有 PNG。後續提交只加入這組證據與測試紀錄。

[驗證摘要](evidence/final-cli/verification.json) · [CLI 事件摘錄](evidence/final-cli/events.jsonl) · [T1](evidence/final-cli/T1.json) · [T2](evidence/final-cli/T2.json) · [T3](evidence/final-cli/T3.json)

## T3｜AI 質感延伸

本次 Codex 會話依 Skill 的延伸流程，使用 V7 透視截圖呼叫 ImageGen。已輸出含石材與玻璃、夕陽暖光及遊客的示意圖，目視可辨中央圍合及兩處水域；局部幾何、立面和人物位置有生成差異。依現有路線 A 三項測試檢驗模型圖層輸出。見 [AI 生成證據](evidence/ai-visualization.json)。
