title: 一百個檔案一秒改好檔名：請 AI 寫 Python 批次重新命名的完整示範
slug: python-batch-rename
date: 2026-12-06
category: 工作自動化
description: 掃描檔、照片、報表檔名亂七八糟？這篇示範如何請 AI 寫出安全的批次改名程式，先預覽再執行，並附上可直接使用的程式碼。
---
資料夾裡有一百個「掃描 001.pdf」「IMG_3381.jpg」這種檔名，要一個一個改成「2026-11-03_報價單_廠商名稱.pdf」，手動做大概要一個下午。

這種重複性高、規則明確的工作，最適合請 AI 寫一段小程式處理。就算你沒學過程式也沒關係，這篇從安裝到執行一步一步帶你做。

## 準備：安裝 Python

- **Mac：** 打開「終端機」，輸入 `python3 --version`，有出現版本號就代表已經有了。沒有的話，到 python.org 下載安裝。
- **Windows：** 到 python.org 下載安裝程式，安裝時記得勾選「Add Python to PATH」。

## 步驟一：把規則講清楚給 AI

```
請寫一個 Python 程式，批次重新命名資料夾裡的 PDF 檔案。
規則：新檔名 = 檔案最後修改日期（yyyy-mm-dd）＋ "_" ＋ 原檔名。
要求：
1. 預設只「預覽」，印出「舊檔名 → 新檔名」，不實際改名。
2. 加上 --run 參數時才真的改名。
3. 如果新檔名已經存在，跳過並提示，不可覆蓋。
4. 只處理 .pdf，其他檔案不動。
```

第 1 到第 3 點是**安全機制**。批次改名一旦出錯很難復原，一定要求先預覽、不可覆蓋。

## 步驟二：程式碼

下面是依照上面需求寫成的版本，可以直接使用：

```python
import sys
from datetime import datetime
from pathlib import Path

folder = Path(sys.argv[1])
run = "--run" in sys.argv

for f in sorted(folder.glob("*.pdf")):
    day = datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d")
    if f.name.startswith(day + "_"):
        continue  # 已經改過，跳過
    new = f.with_name(f"{day}_{f.name}")
    if new.exists():
        print(f"略過（目標已存在）：{new.name}")
        continue
    print(f"{f.name}  →  {new.name}")
    if run:
        f.rename(new)

print("已完成改名" if run else "以上為預覽，確認無誤後加上 --run 執行")
```

把它存成 `rename.py`。

## 步驟三：先預覽，再執行

在終端機輸入（把路徑換成你的資料夾）：

```
python3 rename.py "/Users/你的名字/Downloads/掃描檔"
```

畫面會列出每個檔案會被改成什麼名字，但還沒有真的改。確認沒問題後，再執行：

```
python3 rename.py "/Users/你的名字/Downloads/掃描檔" --run
```

Windows 使用者把 `python3` 換成 `python` 即可。

## 想改成其他規則？

這段程式最大的好處是可以請 AI 修改。例如：

- 「改成依照 Excel 對照表改名，A 欄是舊檔名、B 欄是新檔名」
- 「把檔名裡的空白換成底線，英文全部改小寫」
- 「照片改用拍攝日期，而不是修改日期」

每次修改後，**一樣先跑預覽**，確認結果再加 `--run`。

## 小結

批次改名是學習「請 AI 寫程式」最好的入門題目：規則簡單、結果一眼就能驗證，而且馬上省下時間。做過一次之後，你會開始發現工作裡還有很多類似的重複工作可以交給程式處理。
