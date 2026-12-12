title: 免寫程式基礎也能做：用 Google Apps Script 自動把 Gmail 附件存到雲端硬碟
slug: gmail-attachments-to-drive
date: 2026-12-03
category: 工作自動化
description: 每天手動下載發票、報價單附件再上傳到雲端？用一段 Apps Script，就能讓 Gmail 自動把符合條件的附件存進指定資料夾，並每小時執行一次。
---
如果你的工作每天都要收報價單、發票或請款文件，大概很熟悉這個流程：打開信、下載附件、改檔名、上傳到雲端硬碟。一天十封，就是半小時。

Google 帳號內建的 **Apps Script** 可以把這件事完全自動化，而且免費、不用架伺服器。這篇附上可以直接貼上使用的程式碼。

## 準備工作

1. 在 Gmail 建立一個標籤，例如「待存附件」，並設定篩選器讓相關信件自動加上這個標籤（例如寄件者是特定廠商，或主旨包含「報價」）。
2. 在 Google 雲端硬碟建立一個資料夾，打開後看網址列，`folders/` 後面那串英數字就是**資料夾 ID**，先複製起來。

## 步驟一：建立 Apps Script 專案

到 script.google.com，點「新專案」，把預設內容全部刪掉，貼上下面這段：

```javascript
const LABEL_NAME = '待存附件';           // Gmail 標籤名稱
const DONE_LABEL = '附件已存';           // 處理完要加上的標籤
const FOLDER_ID  = '貼上你的資料夾ID';

function saveAttachments() {
  const folder = DriveApp.getFolderById(FOLDER_ID);
  const done = GmailApp.getUserLabelByName(DONE_LABEL)
            || GmailApp.createLabel(DONE_LABEL);

  const query = 'label:' + LABEL_NAME + ' -label:' + DONE_LABEL + ' has:attachment';
  const threads = GmailApp.search(query, 0, 50);

  threads.forEach(thread => {
    thread.getMessages().forEach(msg => {
      const date = Utilities.formatDate(msg.getDate(), 'Asia/Taipei', 'yyyy-MM-dd');
      msg.getAttachments({ includeInlineImages: false }).forEach(file => {
        const name = date + '_' + file.getName();
        folder.createFile(file.copyBlob()).setName(name);
      });
    });
    thread.addLabel(done);
  });
}
```

把 `FOLDER_ID` 換成你剛剛複製的資料夾 ID，按儲存。

## 步驟二：第一次手動執行並授權

上方函式選單選 `saveAttachments`，按「執行」。第一次會跳出授權視窗，因為程式需要讀取 Gmail 和寫入雲端硬碟。選擇你的帳號，看到「Google 尚未驗證這個應用程式」時，點「進階」→「前往（不安全）」即可，這是因為程式是你自己寫的，沒有送 Google 審核。

執行完後去資料夾看看，附件應該已經以「日期_原檔名」的格式存好了。

## 步驟三：設定每小時自動執行

左側選單點時鐘圖示「觸發條件」→「新增觸發條件」：

- 要執行的函式：`saveAttachments`
- 活動來源：時間驅動
- 類型：小時計時器，每小時

儲存後就完成了。之後只要信件被篩選器加上「待存附件」標籤，一小時內附件就會自動進到資料夾。

## 程式在做什麼？

- 搜尋有「待存附件」標籤、還沒有「附件已存」標籤、而且有附件的信。
- 每個附件以「信件日期＋原檔名」存檔，之後依日期排序很方便。
- 處理完的信加上「附件已存」標籤，下次就不會重複存。
- `includeInlineImages: false` 會略過信件簽名檔裡的小圖片，避免資料夾塞滿 logo。

## 常見問題

**一次最多處理幾封？** 程式每次抓 50 個對話串。Apps Script 單次執行時間有上限，如果積了很多舊信，第一次可以多手動執行幾次。

**可以依廠商分資料夾嗎？** 可以。用 `msg.getFrom()` 取得寄件者，再依寄件者決定要存到哪個資料夾 ID。這也是很適合請 AI 幫你改寫的部分，把這段程式貼給 ChatGPT 或 Claude，說明你要的分類規則即可。

設定一次大概十五分鐘，之後每天省下的時間會一直累積。
