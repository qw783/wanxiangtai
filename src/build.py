import base64, pathlib
root = pathlib.Path.home()/"workspace/universal-viewer"
tpl = (root/"app-template.html").read_text(encoding="utf-8")
libs = {
 "/*__LIB_MARKED__*/": "marked.min.js",
 "/*__LIB_PURIFY__*/": "purify.min.js",
 "/*__LIB_MAMMOTH__*/": "mammoth.browser.min.js",
 "/*__LIB_XLSX__*/": "xlsx.full.min.js",
 "/*__LIB_JSZIP__*/": "jszip.min.js",
 "/*__LIB_PDF__*/": "pdf.min.js",
 "/*__LIB_PDFLIB__*/": "pdf-lib.min.js",
 "/*__LIB_QR__*/": "qrcode.min.js",
}
for marker, fn in libs.items():
    code = (root/"libs"/fn).read_text(encoding="utf-8", errors="replace")
    assert "</script" not in code.lower(), fn
    assert marker in tpl, marker
    tpl = tpl.replace(marker, code)
worker_b64 = base64.b64encode((root/"libs"/"pdf.worker.min.js").read_bytes()).decode()
tpl = tpl.replace("__PDF_WORKER_B64__", worker_b64)
exe = pathlib.Path.home()/"workspace/user/files/AllUnpack.exe"
if exe.exists():
    tpl = tpl.replace("__ALLUNPACK_B64__", base64.b64encode(exe.read_bytes()).decode())
out = pathlib.Path.home()/"workspace/your_files/万象台.html"
out.write_text(tpl, encoding="utf-8")
(pathlib.Path.home()/"workspace/your_files/随开-万能文件台.html").write_text(tpl, encoding="utf-8")
print(out, len(tpl.encode()))
