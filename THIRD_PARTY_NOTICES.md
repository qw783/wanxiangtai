# 第三方库声明

单文件版 `万象台.html` 内嵌了下列开源库（未修改，仅打包）。它们各自的许可证不因本项目的 MIT 许可证而改变；各库文件头部的版权与许可声明均保留在成品中。

| 库 | 版本 | 用途 | 许可证 | 来源 |
|---|---|---|---|---|
| marked | 12.0.2 | Markdown 解析 | MIT（Copyright (c) 2011-2024, Christopher Jeffrey） | https://github.com/markedjs/marked |
| DOMPurify | 3.1.6 | HTML 消毒 | Apache-2.0 或 MPL-2.0（© Cure53 及贡献者） | https://github.com/cure53/DOMPurify |
| mammoth.js | 未标注（浏览器打包版） | docx 转 HTML | BSD-2-Clause（Copyright (c) 2013, Michael Williamson） | https://github.com/mwilliamson/mammoth.js |
| SheetJS (xlsx) | 0.20.3（社区版，官方 CDN） | 表格读写 | Apache-2.0（© SheetJS LLC） | https://git.sheetjs.com/sheetjs/sheetjs |
| JSZip | 3.10.1 | ZIP 读写（含 pako，MIT） | MIT 或 GPLv3 双许可，本项目按 MIT 使用 | https://github.com/Stuk/jszip |
| PDF.js | 3.11.174（含 worker） | PDF 渲染与提字 | Apache-2.0（Copyright 2023 Mozilla Foundation） | https://github.com/mozilla/pdf.js |
| pdf-lib | 未标注 | PDF 合并/拆分/水印 | MIT（Copyright (c) 2019 Andrew Dillon） | https://github.com/Hopding/pdf-lib |
| qrcode-generator | 1.4.4 | 二维码生成 | MIT（Copyright (c) 2009 Kazuhiko Arase） | https://github.com/kazuhikoarase/qrcode-generator |

另：成品内嵌的 `AllUnpack.exe` 为作者自制的桌面解包工具，随本项目一同发布。

说明：库文件收在仓库 `libs/` 目录，与成品内嵌内容逐字节一致。标注「未标注」的库在打包文件中没有可确认的版本号。
