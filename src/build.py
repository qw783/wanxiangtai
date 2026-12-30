#!/usr/bin/env python3
"""把解析库与 AllUnpack 内嵌进模板，生成单文件版 万象台.html。

用法（在仓库根目录或任意目录均可，路径按本文件位置解析）：
    python3 src/build.py           # 生成/覆盖根目录 万象台.html
    python3 src/build.py --check   # 只校验：重建结果与现有 万象台.html 是否逐字节一致

素材都在仓库里：libs/ 是内嵌的第三方库（见 THIRD_PARTY_NOTICES.md），
assets/AllUnpack.exe.b64 是作者自制 AllUnpack 桌面版的 base64 文本。
"""
import base64
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

LIBS = {
    "/*__LIB_MARKED__*/": "marked.min.js",
    "/*__LIB_PURIFY__*/": "purify.min.js",
    "/*__LIB_MAMMOTH__*/": "mammoth.browser.min.js",
    "/*__LIB_XLSX__*/": "xlsx.full.min.js",
    "/*__LIB_JSZIP__*/": "jszip.min.js",
    "/*__LIB_PDF__*/": "pdf.min.js",
    "/*__LIB_PDFLIB__*/": "pdf-lib.min.js",
    "/*__LIB_QR__*/": "qrcode.min.js",
}


def build() -> str:
    tpl = (ROOT / "src" / "app-template.html").read_text(encoding="utf-8")
    for marker, fn in LIBS.items():
        code = (ROOT / "libs" / fn).read_text(encoding="utf-8", errors="replace")
        assert "</script" not in code.lower(), fn
        assert marker in tpl, marker
        tpl = tpl.replace(marker, code)
    worker_b64 = base64.b64encode(
        (ROOT / "libs" / "pdf.worker.min.js").read_bytes()
    ).decode()
    assert "__PDF_WORKER_B64__" in tpl
    tpl = tpl.replace("__PDF_WORKER_B64__", worker_b64)
    exe_b64 = (ROOT / "assets" / "AllUnpack.exe.b64").read_text(
        encoding="utf-8"
    ).strip()
    # 校验 base64 本身有效，避免把损坏的素材打进成品
    base64.b64decode(exe_b64, validate=True)
    assert "__ALLUNPACK_B64__" in tpl
    tpl = tpl.replace("__ALLUNPACK_B64__", exe_b64)
    return tpl


def main() -> int:
    out = ROOT / "万象台.html"
    built = build()
    digest = hashlib.sha256(built.encode("utf-8")).hexdigest()
    if "--check" in sys.argv[1:]:
        current = out.read_text(encoding="utf-8") if out.exists() else None
        if current == built:
            print(f"OK 可复现：重建与现有 {out.name} 逐字节一致 sha256={digest}")
            return 0
        print(f"不一致：重建 sha256={digest}，现有文件不同，请重新运行 build.py")
        return 1
    out.write_text(built, encoding="utf-8")
    print(out, len(built.encode("utf-8")), f"sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
