#!/usr/bin/env python3
"""万象台静态自检：构建可复现、素材齐全、安全关键点不回退。

用法：python3 tests/selfcheck.py（任意目录均可）
纯函数逻辑自检见 tests/selfcheck.mjs（需要 Node）。
"""
import base64
import hashlib
import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
passed = 0


def check(name: str, cond: bool) -> None:
    global passed
    if not cond:
        print(f"FAIL {name}")
        sys.exit(1)
    passed += 1
    print(f"ok   {name}")


# 构建可复现：重建与成品逐字节一致
spec = importlib.util.spec_from_file_location("build", ROOT / "src" / "build.py")
build_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_mod)
built = build_mod.build()
current = (ROOT / "万象台.html").read_text(encoding="utf-8")
check("构建可复现（重建 == 万象台.html）", built == current)
check("成品无残留占位符", "__LIB_" not in built and "__ALLUNPACK_B64__" not in built
      and "__PDF_WORKER_B64__" not in built)

# 素材齐全
for fn in list(build_mod.LIBS.values()) + ["pdf.worker.min.js"]:
    p = ROOT / "libs" / fn
    check(f"libs/{fn} 存在且非空", p.exists() and p.stat().st_size > 0)
    check(f"libs/{fn} 不含 </script", "</script" not in p.read_text(
        encoding="utf-8", errors="replace").lower())

exe = base64.b64decode(
    (ROOT / "assets" / "AllUnpack.exe.b64").read_text(encoding="utf-8").strip(),
    validate=True,
)
check("AllUnpack 素材是有效 PE 文件（MZ 头）", exe[:2] == b"MZ" and len(exe) > 10000)

# 文档与许可证
for fn in ["README.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md"]:
    check(f"{fn} 存在", (ROOT / fn).exists())
notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
for lib in ["marked", "DOMPurify", "mammoth", "SheetJS", "JSZip",
            "PDF.js", "pdf-lib", "qrcode-generator"]:
    check(f"第三方声明包含 {lib}", lib in notices)
check("LICENSE 是 MIT", "MIT License" in (ROOT / "LICENSE").read_text(encoding="utf-8"))

# 安全关键点不回退
tpl = (ROOT / "src" / "app-template.html").read_text(encoding="utf-8")
check("HTML 预览 iframe 带 sandbox 且无 allow-same-origin",
      'setAttribute("sandbox","allow-scripts allow-modals")' in tpl
      and "allow-same-origin" not in tpl)
check("渲染走 DOMPurify 消毒（>=3 处）", tpl.count("DOMPurify.sanitize") >= 3)
check("无 eval / new Function", "eval(" not in tpl and "new Function" not in tpl)
check("PDF.js 关闭 isEvalSupported（CVE-2024-4367 缓解）", "isEvalSupported:false" in tpl)
check("API 接口强制 https", 'u.protocol!=="https:"' in tpl)
check("SheetJS 版本 >= 0.20.3（CVE-2023-30533 / CVE-2024-22363）", "SheetJS (xlsx) | 0.20.3" in notices)
check("第三方声明版本齐全（无未标注）", "未标注" not in notices)
check("AllUnpack 哈希已公布且与素材一致", hashlib.sha256(exe).hexdigest() in notices)
check("文案口径：默认离线", "默认离线" in tpl and "不联网、不上传" not in tpl)

print(f"\n全部通过（{passed} 项）")
