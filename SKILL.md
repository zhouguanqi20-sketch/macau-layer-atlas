---
name: macau-layer-atlas
description: Render paired orthographic diagrams from the Macao V7 Rhino site model to compare built massing with water and planting layers. Use for same-frame site reading and reproducible PNG export.
---

# 澳門場地圖層圖譜

當任務是從 V7 場地模型讀取建築、水域與綠化關係時使用。接收一個 .3dm、模式 context 或 open，以及新 PNG 路徑。路徑缺失時說明缺項。只讀模型，並採用單獨輸出目錄。

1. 確認模型支持米制及「场地、建筑、绿化、water」四層。固定俯視窗口為 X −315 至 315 m，Y −1525 至 −895 m，選取同時包含四層的南側模型組，排除側邊日照分析圖和圖例。
2. 調用同目錄 `scripts/render.py MODEL MODE OUTPUT`。context 顯示建築、水域、場地、綠化，open 隱去建築以輔助閱讀開敞要素。圖色為表達編碼。場地和水域先繪制，再繪制綠化與建築。僅使用來源模型中的實體及緩存網格。
3. 收集 stdout、stderr 及退出碼。成功時確認 PNG 可打開、圖幅為 1400 × 1400，記錄模型 SHA-256、輸出 SHA-256、模式和圖元數。把兩圖對齊檢查，隱藏層造成的可見範圍變化可以保留。
4. 缺項、越界模式、同名輸出或無可繪製圖元時報告原因。腳本基於平行俯視和面排序，適合圖層與形態閱讀。模型圖面不提供步行行為、日照變化或工程驗算依據。

模型原始圖層名稱沿用原檔字形，執行紀錄依來源保留。

## AI 質感延伸

使用者要求材質、光線或人物的 AI 對照時，讀取 [AI 質感延伸流程](references/ai-visualization.md)，按該流程呼叫可處理參考圖的影像工具並保存比較結果。
