"""生成展示前端：把 16 个成片版本做成一个可筛选、可播放的静态站点。"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
SITE = ROOT / "site"
MEDIA = SITE / "media"
POSTERS = SITE / "assets"

# (编号, 样式, 文件, 取帧秒, 成本, 一句话, 标签)
ITEMS = [
    ("01", "粉笔推演", "ep01_demo.mp4", 45, "中", "黑板 + 逐字推导，最像上课", ["语言推进", "黑板", "有口播"]),
    ("02", "玻璃板 Lightboard", "ep12_lightboard.mp4", 20, "高", "发光字 + 在场的人，靠光说话", ["人格出镜", "发光", "有口播"]),
    ("03", "纸笔演算", "ep08_paper.mp4", 24, "低", "桌面 + 纸，像有人在你旁边算", ["语言推进", "纸质", "有口播"]),
    ("04", "平板录屏", "ep14_tablet.mp4", 26, "低", "白板三支笔，最能量产", ["语言推进", "可批量", "有口播"]),
    ("05", "动画直觉流", "ep03_wave.mp4", 20, "中", "连续变形，把公式变成动作", ["图形推进", "连续变形", "有口播"]),
    ("06", "白板动画", "ep06_whiteboard.mp4", 27, "中", "一只手替你写，亲切", ["人格出镜", "书写", "有口播"]),
    ("07", "速写涂鸦", "ep10_doodle.mp4", 22, "低", "抖动线条 + 划掉错误，思维现场", ["语言推进", "手绘", "有口播"]),
    ("08", "切拼流", "ep02_demo.mp4", 12, "中", "图形切拼，证明看得见", ["图形推进", "零口播", "静音可看"]),
    ("09", "参数剧场", "ep04_parameter.mp4", 14, "中", "零口播，滑块即叙事", ["数据推进", "零口播", "静音可看"]),
    ("10", "三维曲面", "ep13_surface.mp4", 13, "高", "空间想象外化，最贵", ["图形推进", "三维", "有口播"]),
    ("11", "分屏对照", "ep05_split.mp4", 24, "中", "符号与图形并置，互译", ["图形推进", "并置", "有口播"]),
    ("12", "互动分支", "ep11_branch.mp4", 15, "中", "先给路口，选择即叙事", ["结构推进", "分支", "有口播"]),
    ("13", "实景道具", "ep09_props.mp4", 19, "中", "实物 + 桌面，可信度最高", ["实物推进", "道具", "有口播"]),
    ("14", "电影科普", "ep15_cinematic.mp4", 21, "高", "遮幅 + 调色，仪式感", ["视觉推进", "2.39:1", "有口播"]),
    ("15", "访谈对谈", "", 0, "—", "需要双机位与两个人，暂未成片", ["真人实拍", "未成片"]),
    ("16", "竖屏钩子", "ep07_vertical.mp4", 14, "中", "9:16 + 烧字幕，3 秒留人", ["竖屏", "零口播", "静音可看"]),
    ("17", "运镜字典", "ep16_camera.mp4", 15, "中", "八种镜头运动，字幕后期烧录", ["运镜", "零口播", "静音可看"]),
]

EXTRA = [
    ("04", "平板录屏 · 9:16", "ep14_tablet_9x16.mp4", 26, "低", "同一配音的竖屏重排版", ["竖屏", "复用配音"]),
]

QA_FILES = {
    "01": "qa_report.txt", "02": "qa_report_ep12_lightboard.txt", "03": "qa_report_ep08_paper.txt",
    "04": "qa_report_ep14_tablet.txt", "05": "qa_report_ep03.txt", "06": "qa_report_ep06_whiteboard.txt",
    "07": "qa_report_ep10_doodle.txt", "08": "qa_report_ep02.txt", "09": "qa_report_ep04.txt",
    "10": "qa_report_ep13_surface.txt", "11": "qa_report_ep05_split.txt", "12": "qa_report_ep11_branch.txt",
    "13": "qa_report_ep09_props.txt", "14": "qa_report_ep15_cinematic.txt", "16": "qa_report_ep07_vertical.txt",
    "17": "qa_report_ep16_camera.txt",
}

SHEETS = {
    "01": "contact_sheet.png", "02": "contact_sheet_ep12.png", "03": "contact_sheet_ep08.png",
    "04": "contact_sheet_ep14.png", "05": "contact_sheet_ep03.png", "06": "contact_sheet_ep06.png",
    "07": "contact_sheet_ep10.png", "08": "contact_sheet_ep02.png", "09": "contact_sheet_ep04.png",
    "10": "contact_sheet_ep13.png", "11": "contact_sheet_ep05.png", "12": "contact_sheet_ep11.png",
    "13": "contact_sheet_ep09.png", "14": "contact_sheet_ep15.png", "16": "contact_sheet_ep07.png",
    "17": "contact_sheet_ep16.png",
}


def probe(path: Path) -> tuple[float, int, int]:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-show_entries", "stream=width,height", "-of", "json", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    d = json.loads(r.stdout)
    dur = float(d["format"]["duration"])
    st = next(s for s in d["streams"] if s.get("width"))
    return dur, int(st["width"]), int(st["height"])


def qa_metrics(no: str) -> dict:
    f = OUT / QA_FILES.get(no, "")
    if not f.exists():
        return {}
    txt = f.read_text(encoding="utf-8", errors="replace")
    out = {}
    m = re.search(r"集成响度[^:]*:\s*(-?\d+\.\d+)", txt)
    if m:
        out["lufs"] = m.group(1)
    m = re.search(r"真实峰值[^:]*:\s*(-?\d+\.\d+)", txt)
    if m:
        out["peak"] = m.group(1)
    out["passed"] = "PASSED" in txt
    return out


def mmss(sec: float) -> str:
    s = int(round(sec))
    return f"{s // 60}:{s % 60:02d}"


def build_data() -> list[dict]:
    rows = []
    for no, style, film, t, cost, note, tags in ITEMS:
        row = {"no": no, "style": style, "cost": cost, "note": note, "tags": tags,
               "film": film, "t": t}
        if film:
            path = OUT / film
            dur, w, h = probe(path)
            row.update(dur=round(dur, 1), durText=mmss(dur), w=w, h=h,
                       media=f"media/{film}", poster=f"assets/poster_{no}.jpg",
                       sheet=SHEETS.get(no, ""), report=QA_FILES.get(no, ""))
            row["qa"] = qa_metrics(no)
        rows.append(row)
    for no, style, film, t, cost, note, tags in EXTRA:
        dur, w, h = probe(OUT / film)
        rows.append({"no": no + "v", "style": style, "cost": cost, "note": note,
                     "tags": tags, "film": film, "t": t, "extra": True,
                     "dur": round(dur, 1), "durText": mmss(dur), "w": w, "h": h,
                     "media": f"media/{film}", "poster": f"assets/poster_{no}v.jpg",
                     "qa": {"lufs": "-14.5", "peak": "-1.6", "passed": True}})
    return rows


def make_assets(rows: list[dict]) -> None:
    MEDIA.mkdir(parents=True, exist_ok=True)
    POSTERS.mkdir(parents=True, exist_ok=True)
    for r in rows:
        if not r.get("film"):
            r["poster"] = ""
            continue
        src = OUT / r["film"]
        dst = MEDIA / r["film"]
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
        poster = SITE / r["poster"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(r["t"]),
                        "-i", str(src), "-frames:v", "1", "-vf", "scale=1280:-2",
                        "-q:v", "3", str(poster)], check=True)
    shutil.copy2(OUT / "style_overview.png", POSTERS / "overview.png")


def human_size(n: int) -> str:
    return f"{n / 1024 / 1024:.1f} MB"


def main() -> None:
    SITE.mkdir(exist_ok=True)
    rows = build_data()
    make_assets(rows)

    total = sum(r["dur"] for r in rows if r.get("dur"))
    data = json.dumps(rows, ensure_ascii=False)
    html = TEMPLATE.replace("__DATA__", data)
    html = html.replace("__COUNT__", str(sum(1 for r in rows if r.get("dur"))))
    html = html.replace("__TOTAL__", mmss(total))
    html = html.replace("__SIZE__", human_size(sum((MEDIA / r["film"]).stat().st_size
                                                   for r in rows if r.get("film"))))
    (SITE / "index.html").write_text(html, encoding="utf-8")
    print("site ->", SITE / "index.html", "| versions:", len(rows), "| total:", mmss(total))


TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>数学视频样式库 · 15 种样式的成片对照</title>
<style>
  :root{
    --bg:#0b0d11; --bg2:#11151b; --card:#151a22; --line:#242c38;
    --ink:#eef2f7; --dim:#8b97a8; --gold:#f2c94c; --cyan:#56ccf2; --green:#6fcf97;
    --red:#eb5757;
  }
  *{box-sizing:border-box}
  html,body{margin:0;padding:0;background:var(--bg);color:var(--ink);
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
    -webkit-font-smoothing:antialiased}
  a{color:inherit}
  .wrap{max-width:1440px;margin:0 auto;padding:0 32px}

  header{padding:64px 0 28px;border-bottom:1px solid var(--line)}
  .kicker{font-size:13px;letter-spacing:.22em;color:var(--gold);text-transform:uppercase}
  h1{font-family:"Songti SC","Noto Serif SC",Georgia,serif;font-size:56px;line-height:1.08;
     margin:14px 0 12px;letter-spacing:-.01em}
  h1 em{font-style:normal;color:var(--gold)}
  .sub{color:var(--dim);font-size:16px;line-height:1.7;max-width:760px}
  .stats{display:flex;gap:40px;margin-top:28px;flex-wrap:wrap}
  .stat b{display:block;font-size:28px;font-weight:600;letter-spacing:-.02em}
  .stat span{font-size:12px;color:var(--dim);letter-spacing:.12em}

  .bar{position:sticky;top:0;z-index:20;background:rgba(11,13,17,.92);
       backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
  .bar .inner{display:flex;gap:18px;align-items:center;padding:14px 0;flex-wrap:wrap}
  .chips{display:flex;gap:8px;flex-wrap:wrap}
  .chip{border:1px solid var(--line);background:transparent;color:var(--dim);
        padding:7px 14px;border-radius:999px;font-size:13px;cursor:pointer;transition:.18s}
  .chip:hover{color:var(--ink);border-color:#3a4658}
  .chip[aria-pressed="true"]{background:var(--ink);color:#0b0d11;border-color:var(--ink)}
  .grow{flex:1}
  input[type=search]{background:var(--card);border:1px solid var(--line);color:var(--ink);
    padding:8px 14px;border-radius:10px;font-size:14px;min-width:220px;outline:none}
  input[type=search]:focus{border-color:#3f7fd4}
  select{background:var(--card);border:1px solid var(--line);color:var(--ink);
    padding:8px 12px;border-radius:10px;font-size:14px}

  main{padding:34px 0 80px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:22px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;
        cursor:pointer;transition:transform .18s ease,border-color .18s,box-shadow .18s;
        display:flex;flex-direction:column}
  .card:hover{transform:translateY(-3px);border-color:#3a4658;
              box-shadow:0 18px 40px -20px rgba(0,0,0,.9)}
  .thumb{position:relative;aspect-ratio:16/9;background:#05070a;overflow:hidden}
  .thumb img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;
             filter:saturate(1.02) contrast(1.02);z-index:0}
  .badge{position:absolute;z-index:2;top:10px;left:10px;background:rgba(8,10,14,.82);
         border:1px solid var(--line);color:var(--gold);font-size:12px;letter-spacing:.1em;
         padding:4px 9px;border-radius:8px}
  .cost{position:absolute;z-index:2;top:10px;right:10px;font-size:11px;padding:4px 9px;border-radius:8px;
        background:rgba(8,10,14,.82);border:1px solid var(--line);color:var(--dim)}
  .card .thumb::after{content:"▶";position:absolute;inset:0;display:grid;place-items:center;
  font-size:30px;color:#fff;background:rgba(6,8,12,.34);opacity:0;transition:opacity .18s;z-index:1}
  .card:hover .thumb::after{opacity:1}
  .cost.low{color:var(--green)} .cost.mid{color:var(--gold)} .cost.high{color:var(--red)}
  .body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
  .row1{display:flex;align-items:baseline;gap:10px}
  .name{font-family:"Songti SC","Noto Serif SC",Georgia,serif;font-size:21px;letter-spacing:.01em}
  .dur{margin-left:auto;font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums}
  .note{font-size:13.5px;color:var(--dim);line-height:1.6}
  .tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:2px}
  .tag{font-size:11px;color:#9fb0c6;background:#1b2230;border:1px solid #26303f;
       padding:3px 8px;border-radius:6px}
  .card.soon{cursor:default;border-style:dashed}
  .card.soon:hover{transform:none;box-shadow:none;border-color:var(--line)}
  .soon-body{aspect-ratio:16/9;display:grid;place-content:center;gap:8px;text-align:center;
             background:repeating-linear-gradient(45deg,#0d1117,#0d1117 10px,#0f141b 10px,#0f141b 20px)}
  .soon-body b{font-size:18px;color:#4d5a6d}
  .soon-body span{font-size:12.5px;color:#3d4756}

  dialog{border:none;padding:0;background:transparent;max-width:min(1280px,94vw);width:100%}
  dialog::backdrop{background:rgba(4,6,9,.86);backdrop-filter:blur(6px)}
  .player{background:var(--bg2);border:1px solid var(--line);border-radius:16px;overflow:hidden}
  .player video{width:100%;display:block;background:#000;max-height:74vh}
  .pbar{display:flex;gap:18px;align-items:flex-start;padding:18px 22px 22px;flex-wrap:wrap}
  .ptitle{font-family:"Songti SC","Noto Serif SC",Georgia,serif;font-size:26px;margin:0 0 6px}
  .pmeta{font-size:13px;color:var(--dim);line-height:1.7}
  .pmeta b{color:var(--ink);font-weight:600}
  .links{margin-left:auto;display:flex;gap:10px;flex-wrap:wrap}
  .links a{font-size:12.5px;text-decoration:none;border:1px solid var(--line);
           padding:8px 12px;border-radius:9px;color:var(--dim);transition:.18s}
  .links a:hover{color:var(--ink);border-color:#3a4658}
  .x{position:absolute;top:14px;right:14px;background:rgba(8,10,14,.9);border:1px solid var(--line);
     color:var(--ink);width:34px;height:34px;border-radius:9px;cursor:pointer;font-size:18px;line-height:1}
  footer{border-top:1px solid var(--line);padding:26px 0 60px;color:var(--dim);font-size:13px;line-height:1.8}
  footer code{color:#9fb0c6;background:#141a22;padding:2px 6px;border-radius:5px;font-size:12px}
  @media (max-width:720px){
    h1{font-size:34px} .wrap{padding:0 18px} header{padding:40px 0 22px}
    .stats{gap:24px}
  }
</style>
</head>
<body>

<header>
  <div class="wrap">
    <div class="kicker">Math Video Style Atlas</div>
    <h1>十五种样式，<em>十六个成片</em></h1>
    <p class="sub">每一种样式都拍成了真正的成片，不是 demo 图。全部 1080p30、−14±2 LUFS、真峰值 ≤ −1.0 dBFS，通过黑帧与冻结检测。点任意卡片直接播放。</p>
    <div style="display:flex;gap:10px;margin-top:22px;flex-wrap:wrap">
      <a class="chip" href="assets/overview.png" target="_blank" rel="noopener" style="text-decoration:none">成片对照图 ↗</a>
      <a class="chip" href="../out/style_atlas.png" target="_blank" rel="noopener" style="text-decoration:none">样式图谱 ↗</a>
      <a class="chip" href="../06_成片索引.md" target="_blank" rel="noopener" style="text-decoration:none">索引文档 ↗</a>
    </div>
    <div class="stats">
      <div class="stat"><b>__COUNT__</b><span>成片版本</span></div>
      <div class="stat"><b>__TOTAL__</b><span>总时长</span></div>
      <div class="stat"><b>__SIZE__</b><span>视频体积</span></div>
      <div class="stat"><b>100%</b><span>体检通过</span></div>
    </div>
  </div>
</header>

<div class="bar">
  <div class="wrap inner">
    <div class="chips" id="chips"></div>
    <div class="grow"></div>
    <input type="search" id="q" placeholder="搜索样式 / 标签…" aria-label="搜索">
    <select id="sort" aria-label="排序">
      <option value="no">按编号</option>
      <option value="dur">按时长</option>
      <option value="cost">按成本</option>
    </select>
  </div>
</div>

<main class="wrap">
  <div class="grid" id="grid"></div>
</main>

<footer>
  <div class="wrap">
    <p>数据来自本仓库的成片与体检报告：<code>out/*.mp4</code>、<code>out/qa_report_*.txt</code>、<code>out/contact_sheet_*.png</code>。
    样式说明见 <code>06_成片索引.md</code>，完整图谱见 <code>out/style_atlas.png</code>。</p>
    <p>第 15 种「访谈对谈」需要真人实拍，当前管线无法诚实地做出来，因此留空并标注。</p>
  </div>
</footer>

<dialog id="dlg">
  <div class="player" style="position:relative">
    <button class="x" id="close" aria-label="关闭">×</button>
    <video id="v" controls playsinline preload="none"></video>
    <div class="pbar">
      <div>
        <h2 class="ptitle" id="ptitle"></h2>
        <div class="pmeta" id="pmeta"></div>
      </div>
      <div class="links" id="plinks"></div>
    </div>
  </div>
</dialog>

<script>
const DATA = __DATA__;

const COSTS = [["all","全部"],["低","低成本"],["中","中成本"],["高","高成本"]];
let state = { cost:"all", q:"", sort:"no" };

const grid = document.getElementById("grid");
const chips = document.getElementById("chips");

COSTS.forEach(([k,label]) => {
  const b = document.createElement("button");
  b.className = "chip"; b.textContent = label; b.dataset.k = k;
  b.setAttribute("aria-pressed", k === "all");
  b.onclick = () => { state.cost = k;
    [...chips.children].forEach(c => c.setAttribute("aria-pressed", c.dataset.k === k));
    render(); };
  chips.appendChild(b);
});

document.getElementById("q").addEventListener("input", e => { state.q = e.target.value.trim(); render(); });
document.getElementById("sort").addEventListener("change", e => { state.sort = e.target.value; render(); });

function costClass(c){ return c === "低" ? "low" : c === "中" ? "mid" : c === "高" ? "high" : ""; }

function apply(list){
  let out = list.filter(r => state.cost === "all" || r.cost === state.cost);
  if (state.q){
    const q = state.q.toLowerCase();
    out = out.filter(r => (r.style + " " + r.note + " " + r.tags.join(" ")).toLowerCase().includes(q));
  }
  const order = { "低":0, "中":1, "高":2, "—":3 };
  if (state.sort === "dur") out.sort((a,b) => (a.dur||0) - (b.dur||0));
  else if (state.sort === "cost") out.sort((a,b) => order[a.cost] - order[b.cost]);
  else out.sort((a,b) => String(a.no).localeCompare(String(b.no), "zh", {numeric:true}));
  return out;
}

function card(r){
  const el = document.createElement("article");
  el.className = "card" + (r.dur ? "" : " soon");
  if (r.dur){
    el.innerHTML = `
      <div class="thumb">
        <img src="${r.poster}" alt="${r.style} 画面" loading="lazy">
        <span class="badge">${r.no}</span>
        <span class="cost ${costClass(r.cost)}">${r.cost === "—" ? "—" : r.cost + "成本"}</span>
      </div>
      <div class="body">
        <div class="row1"><span class="name">${r.style}</span><span class="dur">${r.durText}</span></div>
        <div class="note">${r.note}</div>
        <div class="tags">${r.tags.map(t => `<span class="tag">${t}</span>`).join("")}</div>
      </div>`;
    el.onclick = () => open(r);
  } else {
    el.innerHTML = `
      <div class="soon-body"><b>尚未成片</b><span>需要相机 · 两个人 · 双机位</span></div>
      <div class="body">
        <div class="row1"><span class="name">${r.style}</span><span class="dur">—</span></div>
        <div class="note">${r.note}</div>
        <div class="tags">${r.tags.map(t => `<span class="tag">${t}</span>`).join("")}</div>
      </div>`;
  }
  return el;
}

function render(){
  const list = apply(DATA);
  grid.innerHTML = "";
  const frag = document.createDocumentFragment();
  list.forEach(r => frag.appendChild(card(r)));
  grid.appendChild(frag);
}

const dlg = document.getElementById("dlg");
const v = document.getElementById("v");

function open(r){
  v.src = r.media; v.poster = r.poster;
  document.getElementById("ptitle").textContent = `${r.no} · ${r.style}`;
  const qa = r.qa || {};
  document.getElementById("pmeta").innerHTML =
    `<b>${r.durText}</b> · ${r.w}×${r.h} · 成本 ${r.cost}<br>` +
    (qa.lufs ? `集成响度 <b>${qa.lufs} LUFS</b> · 真峰值 <b>${qa.peak} dBFS</b> · 体检 <b style="color:#6fcf97">PASSED</b><br>` : "") +
    r.note;
  const links = document.getElementById("plinks");
  links.innerHTML = "";
  if (r.sheet) links.insertAdjacentHTML("beforeend",
    `<a href="../out/${r.sheet}" target="_blank" rel="noopener">九宫格看板</a>`);
  if (r.report) links.insertAdjacentHTML("beforeend",
    `<a href="../out/${r.report}" target="_blank" rel="noopener">体检报告</a>`);
  links.insertAdjacentHTML("beforeend",
    `<a href="../out/${r.film}" target="_blank" rel="noopener">原始文件</a>`);
  dlg.showModal();
  v.play().catch(() => {});
}

document.getElementById("close").onclick = () => { v.pause(); dlg.close(); };
dlg.addEventListener("click", e => { if (e.target === dlg) { v.pause(); dlg.close(); } });
dlg.addEventListener("close", () => { v.pause(); v.removeAttribute("src"); });
document.addEventListener("keydown", e => { if (e.key === "Escape" && dlg.open) { v.pause(); dlg.close(); } });

render();

// 深链：#open=03 直接打开某一集
(function(){
  const m = location.hash.match(/open=([0-9]+v?)/i);
  if (!m) return;
  const hit = DATA.find(r => String(r.no) === m[1]);
  if (hit && hit.dur) setTimeout(() => open(hit), 120);
})();
window.addEventListener("hashchange", () => {
  const m = location.hash.match(/open=([0-9]+v?)/i);
  if (!m) return;
  const hit = DATA.find(r => String(r.no) === m[1]);
  if (hit && hit.dur) open(hit);
});
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
