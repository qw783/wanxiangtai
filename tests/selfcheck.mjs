// 万象台纯函数自检：从源码模板抽取无 DOM 依赖的函数逐个断言。
// 用法：node tests/selfcheck.mjs（任意目录均可，需要 Node >= 18）
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const tpl = readFileSync(join(root, "src/app-template.html"), "utf-8");

// 主脚本是模板里含 function esc 的那个 script 块
const main = [...tpl.matchAll(/<script>([\s\S]*?)<\/script>/g)]
  .map((m) => m[1])
  .find((s) => s.includes("function esc("));
if (!main) { console.error("FAIL 找不到主脚本"); process.exit(1); }

// 按花括号配对抽取函数定义（跳过字符串与正则字面量内容）
function extract(name) {
  const start = main.indexOf(`function ${name}(`);
  if (start < 0) throw new Error(`找不到函数 ${name}`);
  let i = main.indexOf("{", start), depth = 0, quote = null, prev = "";
  for (; i < main.length; i++) {
    const c = main[i];
    if (quote) {
      if (c === "\\") i++;
      else if (c === quote) { quote = null; prev = c; }
      continue;
    }
    if (c === '"' || c === "'" || c === "`") { quote = c; continue; }
    if (c === "/" && "(=,:;!&|?{}[".includes(prev)) {
      // 正则字面量：跳到未转义且不在字符类内的结束斜杠
      let inClass = false;
      for (i++; i < main.length; i++) {
        if (main[i] === "\\") i++;
        else if (main[i] === "[") inClass = true;
        else if (main[i] === "]") inClass = false;
        else if (main[i] === "/" && !inClass) break;
      }
      prev = "/";
      continue;
    }
    if (c === "{") depth++;
    else if (c === "}" && --depth === 0) return main.slice(start, i + 1);
    if (!/\s/.test(c)) prev = c;
  }
  throw new Error(`函数 ${name} 花括号不配对`);
}

const NAMES = ["esc", "fmtSize", "extOf", "baseOf", "isProbablyText",
  "parseCsv", "toCsv", "formatXml", "xmlEsc", "detectPlatform",
  "nvWords", "nvBookWords", "kindLabel"];
// 同一作用域里求值，nvBookWords 才能引用 nvWords
const fns = eval(
  NAMES.map(extract).join("\n") + `\n({${NAMES.join(",")}})`);


let passed = 0;
function eq(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want);
  if (g !== w) { console.error(`FAIL ${name}: 得到 ${g}，期望 ${w}`); process.exit(1); }
  passed++; console.log(`ok   ${name}`);
}

// esc / xmlEsc：防注入转义
eq("esc 转义尖括号与引号", fns.esc(`<a href="x">'&'</a>`),
  "&lt;a href=&quot;x&quot;&gt;&#39;&amp;&#39;&lt;/a&gt;");
eq("esc 处理 null", fns.esc(null), "");
eq("xmlEsc 转义", fns.xmlEsc(`a<b>&"c"`), "a&lt;b&gt;&amp;&quot;c&quot;");

// fmtSize
eq("fmtSize 字节", fns.fmtSize(512), "512 B");
eq("fmtSize KB", fns.fmtSize(2048), "2.0 KB");
eq("fmtSize MB", fns.fmtSize(5 * 1048576), "5.00 MB");
eq("fmtSize null", fns.fmtSize(null), "");

// extOf / baseOf
eq("extOf 小写化", fns.extOf("报告.PDF"), "pdf");
eq("extOf 无扩展名", fns.extOf("README"), "");
eq("baseOf 去扩展名", fns.baseOf("a.b.md"), "a.b");
eq("baseOf 空名兜底", fns.baseOf(""), "未命名");

// isProbablyText
eq("纯文本判定为文本", fns.isProbablyText(new TextEncoder().encode("你好 hello\n").buffer), true);
eq("含 NUL 判定为二进制", fns.isProbablyText(new Uint8Array([65, 0, 66]).buffer), false);

// CSV 解析与回写往返
const rows = fns.parseCsv('a,"b,c","d""e"\n1,2,3', ",");
eq("parseCsv 引号与转义", rows, [["a", "b,c", 'd"e'], ["1", "2", "3"]]);
eq("toCsv 往返一致", fns.parseCsv(fns.toCsv(rows, ","), ","), rows);
eq("parseCsv 制表符", fns.parseCsv("a\tb\n1\t2", "\t"), [["a", "b"], ["1", "2"]]);

// formatXml
eq("formatXml 缩进", fns.formatXml("<a><b>x</b></a>"), "<a>\n  <b>\n    x\n  </b>\n</a>");

// detectPlatform
eq("识别 Bilibili", fns.detectPlatform("https://www.bilibili.com/video/BV1"), "哔哩哔哩 Bilibili");
eq("识别直链 mp4", fns.detectPlatform("https://example.com/a.mp4?t=1"), "直链视频文件");
eq("识别 m3u8", fns.detectPlatform("https://example.com/live.m3u8"), "m3u8 流媒体");

// 小说字数
eq("nvWords 不计空白", fns.nvWords("你 好\n世界"), 4);
eq("nvBookWords 汇总章节",
  fns.nvBookWords({ chapters: [{ content: "一二三" }, { content: "四 五" }] }), 5);

// kindLabel
eq("kindLabel 已知类型", fns.kindLabel({ kind: "pdf" }), "PDF");
eq("kindLabel 未知类型回退", fns.kindLabel({ kind: "xyz" }), "xyz");

console.log(`\n全部通过（${passed} 项）`);
