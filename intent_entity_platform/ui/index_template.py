"""Single-page UI template. Placeholders are filled per request for CSP nonce."""
INDEX_HTML=r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>__CITE_LONG_NAME__</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;700&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{--bg:#0a0e1a;--s1:#121a2e;--s2:#1a2440;--s3:#233055;--bd:#2b3a61;--bd2:#3c4f7f;--pri:#7c5cfc;--pri2:#b7a6ff;--acc:#22d3ee;--acc2:#7ae8fa;--grn:#34d399;--yel:#fbbf24;--red:#f87171;--pink:#f472b6;--txt:#eef2ff;--txt2:#a9b6d8;--txt3:#6b7a9e;--issue-fill:#ef4444;--issue-ink:#ffffff;--issue-row:rgba(239,68,68,.14);--csh:0 2px 10px rgba(0,0,0,.35)}
body{font-family:'Google Sans','Roboto',-apple-system,'Segoe UI','Helvetica Neue',Arial,sans-serif;font-size:15px;background:var(--bg);color:var(--txt);overflow:hidden;height:100vh;line-height:1.65;transition:background .3s,color .3s}
body.light{--bg:#f5f7ff;--s1:#ffffff;--s2:#eef2ff;--s3:#e3e9fb;--bd:#d6def2;--bd2:#b4c0e4;--pri:#6d4ff0;--pri2:#7c5cfc;--acc:#0891b2;--acc2:#0ea5c5;--grn:#059669;--yel:#d97706;--red:#dc2626;--pink:#db2777;--txt:#0f172a;--txt2:#415070;--txt3:#68779b;--issue-fill:#dc2626;--issue-ink:#ffffff;--issue-row:rgba(220,38,38,.10);--csh:0 1px 4px rgba(30,41,80,.10)}
.app{display:flex;flex-direction:column;height:100vh}
.topnav{display:flex;gap:4px;align-items:center;justify-content:center;flex-wrap:wrap;background:var(--s1);border-bottom:1px solid var(--bd);padding:8px 16px}
.navbtn{padding:8px 18px;border:1px solid transparent;background:transparent;color:var(--txt2);border-radius:8px;cursor:pointer;font-size:.88rem;font-weight:700;font-family:inherit;transition:all .15s}
.navbtn:hover{background:var(--s2);color:var(--txt)}
.navbtn.on{background:linear-gradient(135deg,var(--pri),#6d28d9);color:#fff;box-shadow:0 2px 10px rgba(124,92,252,.35)}
.page{display:none;animation:fadeIn .3s ease}
.page.on{display:block}
.input-wrap{max-width:780px;margin:0 auto}
.input-hero{text-align:center;margin:4px 0 18px}
.topbar{grid-column:1/-1;background:var(--s1);border-bottom:1px solid var(--bd);display:flex;align-items:center;padding:0 24px;gap:16px;z-index:10;transition:background .3s}
.topbar .brand{display:flex;flex-direction:column;gap:2px}
.topbar h1{font-size:1.05rem;font-weight:700;background:linear-gradient(120deg,#a78bfa,#22d3ee);-webkit-background-clip:text;-webkit-text-fill-color:transparent;white-space:nowrap}
.topbar .subtitle{font-size:.82rem;color:var(--txt3);letter-spacing:.3px}
.topbar .sep{width:1px;height:28px;background:var(--bd)}
.topbar .status{font-size:.82rem;color:var(--txt3)}
.topbar .right{margin-left:auto;display:flex;align-items:center;gap:12px}
.theme-toggle{position:relative;width:46px;height:26px;background:var(--s3);border-radius:13px;cursor:pointer;border:1px solid var(--bd2);transition:all .3s;padding:0}
.theme-toggle .knob{position:absolute;top:3px;left:3px;width:18px;height:18px;background:linear-gradient(135deg,var(--pri),var(--acc));border-radius:50%;transition:all .3s}
body.light .theme-toggle .knob{left:23px}
.sidebar{background:var(--s1);border-right:1px solid var(--bd);overflow-y:auto;padding:14px;transition:background .3s}
.sidebar::-webkit-scrollbar{width:5px}
.sidebar::-webkit-scrollbar-thumb{background:var(--bd);border-radius:2px}
.main{overflow-y:auto;padding:22px 26px}
.main::-webkit-scrollbar{width:7px}
.main::-webkit-scrollbar-thumb{background:var(--bd);border-radius:3px}
.form-section{margin-bottom:12px}
.form-section summary{font-size:.8rem;font-weight:700;color:var(--txt2);text-transform:uppercase;letter-spacing:.8px;padding:8px 0;cursor:pointer;list-style:none;display:flex;align-items:center;gap:6px}
.form-section summary::before{content:'\25B6';font-size:.55rem;transition:transform .2s;color:var(--pri)}
.form-section[open] summary::before{transform:rotate(90deg)}
.fg{margin-bottom:12px}
.fg label{display:block;font-size:.8rem;font-weight:600;color:var(--txt2);margin-bottom:4px;text-transform:uppercase;letter-spacing:.5px}
.fg input,.fg select,.fg textarea{width:100%;padding:10px 12px;background:var(--s2);border:1px solid var(--bd);border-radius:7px;color:var(--txt);font-size:.92rem;font-family:inherit;transition:all .2s}
.fg input:focus,.fg select:focus,.fg textarea:focus{outline:none;border-color:var(--pri);box-shadow:0 0 0 3px rgba(124,92,252,.18)}
.fg textarea{resize:vertical;min-height:60px}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.mode-divider{display:flex;align-items:center;gap:10px;margin:16px 0;color:var(--txt3);font-size:.78rem;text-transform:uppercase;letter-spacing:1px}
.mode-divider::before,.mode-divider::after{content:'';flex:1;height:1px;background:var(--bd)}
.url-section{background:linear-gradient(180deg,var(--s2),var(--s1));border:1px solid var(--bd2);border-radius:8px;padding:14px;margin-bottom:14px}
.url-section summary{font-size:.82rem;font-weight:700;color:var(--acc2);text-transform:uppercase;letter-spacing:.8px;padding:0 0 8px 0;cursor:pointer;list-style:none;display:flex;align-items:center;gap:6px}
.url-section summary::before{content:'\25B6';font-size:.55rem;transition:transform .2s;color:var(--acc)}
.url-section[open] summary::before{transform:rotate(90deg)}
.url-section .fg label{color:var(--acc2)}
.url-section .fg input:focus{border-color:var(--acc);box-shadow:0 0 0 3px rgba(34,211,238,.18)}
.btn-url{background:linear-gradient(135deg,var(--acc),#0891b2);border:none;color:#fff}
.btn-url:hover{box-shadow:0 4px 18px rgba(34,211,238,.35);transform:translateY(-1px)}
.mode-badge{display:inline-block;padding:3px 10px;border-radius:12px;font-size:.76rem;font-weight:700;margin-left:8px;border:1px solid var(--bd2);color:var(--pri2);background:rgba(124,92,252,.12)}
.btn{width:100%;padding:11px;border:none;border-radius:8px;font-size:.92rem;font-weight:700;cursor:pointer;font-family:inherit;transition:all .2s}
.btn-go{background:linear-gradient(135deg,var(--pri),#6d28d9);color:#fff}
.btn-go:hover{box-shadow:0 4px 18px rgba(124,92,252,.4);transform:translateY(-1px)}
.btn-go:active{transform:translateY(0)}
.btn-go:disabled{opacity:.4;cursor:not-allowed;transform:none}
.tabs{display:flex;gap:3px;background:var(--s1);border:1px solid var(--bd);border-radius:9px;padding:4px;margin-bottom:16px;flex-wrap:wrap}
.tab{padding:7px 13px;border:none;background:transparent;color:var(--txt3);border-radius:6px;cursor:pointer;font-size:.82rem;font-weight:600;white-space:nowrap;font-family:inherit;transition:all .15s}
.tab.on{background:linear-gradient(135deg,var(--pri),#6d28d9);color:#fff;box-shadow:0 2px 10px rgba(124,92,252,.35)}
.tab:hover:not(.on){background:var(--s2);color:var(--txt2)}
.panel{display:none;animation:fadeIn .3s ease}
.panel.on{display:block}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.card{background:var(--s1);border:1px solid var(--bd);border-radius:14px;padding:22px;margin-bottom:18px;box-shadow:var(--csh);transition:all .3s}
.card:hover{border-color:var(--bd2)}
.card h3{font-size:1.05rem;font-weight:700;margin-bottom:16px;color:var(--acc2);display:flex;align-items:center;gap:8px}
.card h4{font-size:.9rem;font-weight:700;margin:18px 0 12px;color:var(--pri2);padding-bottom:6px;border-bottom:1px solid var(--bd)}
.card p,.card li{font-size:.92rem;color:var(--txt2);line-height:1.7}
.card ul{padding-left:20px}
.card li{margin-bottom:6px}
.sg{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px;margin-bottom:18px}
.sb{background:var(--s2);border:1px solid var(--bd);border-radius:12px;padding:15px;text-align:center;transition:all .2s}
.sb:hover{border-color:var(--bd2);transform:translateY(-2px)}
.sb .v{font-size:1.45rem;font-weight:700;color:var(--txt)}
.sb .l{font-size:.78rem;color:var(--txt3);margin-top:4px;text-transform:uppercase;letter-spacing:.5px}
.sb.g .v{color:var(--grn)}.sb.y .v{color:var(--yel)}.sb.r .v{color:var(--red)}.sb.b .v{color:var(--acc2)}.sb.p .v{color:var(--pri2)}
.sb.g{border-color:rgba(52,211,153,.4)}.sb.y{border-color:rgba(251,191,36,.4)}.sb.r{border-color:rgba(248,113,113,.5)}.sb.b{border-color:rgba(34,211,238,.4)}.sb.p{border-color:rgba(183,166,255,.4)}
.tag{display:inline-block;padding:4px 9px;border-radius:6px;font-size:.76rem;font-weight:700;margin:1px}
.tag.cr{background:rgba(239,68,68,.16);color:#fca5a5;border:1px solid rgba(239,68,68,.35)}
.tag.hi{background:rgba(251,191,36,.14);color:#fcd34d;border:1px solid rgba(251,191,36,.35)}
.tag.md{background:rgba(124,92,252,.15);color:#c4b5fd;border:1px solid rgba(124,92,252,.35)}
.tag.lo{background:rgba(52,211,153,.14);color:#6ee7b7;border:1px solid rgba(52,211,153,.35)}
.issue{display:inline-block;background:var(--issue-fill);color:var(--issue-ink);font-weight:700;padding:2px 9px;border-radius:6px;font-size:.78rem}
tr.issue td{background:var(--issue-row);border-left:3px solid var(--issue-fill);color:var(--txt)}
tr.issue td .tag{background:var(--issue-fill);color:var(--issue-ink);border-color:var(--issue-fill)}
pre{background:var(--s2);border:1px solid var(--bd);border-radius:8px;padding:15px;overflow-x:auto;font-size:.8rem;color:var(--txt2);max-height:500px;overflow-y:auto;font-family:'Cascadia Code','Consolas',monospace;position:relative}
pre code{font-family:inherit}
.jk{color:#7dd3fc}.js{color:#86efac}.jn{color:#fbbf24}.jb{color:#c084fc}
table{width:100%;border-collapse:separate;border-spacing:0;font-size:.88rem;margin:12px 0;border-radius:8px;overflow:hidden;border:1px solid var(--bd)}
th{text-align:left;padding:11px 13px;background:var(--s2);color:var(--acc2);font-weight:700;font-size:.78rem;text-transform:uppercase;letter-spacing:.3px;border-bottom:1px solid var(--bd)}
td{padding:10px 13px;border-bottom:1px solid var(--bd);color:var(--txt2);vertical-align:top}
tr:last-child td{border-bottom:none}
tr:hover td{background:var(--s2);transition:background .15s}
.progress{width:100%;height:7px;background:var(--s2);border-radius:3px;overflow:hidden;margin:8px 0}
.progress .fill{height:100%;background:linear-gradient(90deg,var(--pri),var(--acc));transition:width .3s;border-radius:3px}
.mod-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(145px,1fr));gap:6px;margin:10px 0}
.mod-i{display:flex;align-items:center;gap:6px;padding:7px 11px;background:var(--s2);border-radius:8px;font-size:.8rem;transition:all .2s;border:1px solid transparent}
.mod-i:hover{border-color:var(--bd2)}
.mod-i .d{width:8px;height:8px;border-radius:50%;flex-shrink:0}
.d.ok{background:var(--grn)}.d.er{background:var(--red)}.d.w{background:var(--txt3)}.d.r{background:var(--yel);animation:pu 1s infinite}
@keyframes pu{0%,100%{opacity:1}50%{opacity:.3}}
.hidden{display:none}
.info-page{max-width:880px;margin:0 auto;padding:20px 0}
.info-page h2{font-size:1.45rem;font-weight:700;margin-bottom:16px;background:linear-gradient(120deg,#a78bfa,#22d3ee);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.info-page h3{font-size:1.15rem;font-weight:700;margin:24px 0 10px;color:var(--pri2);padding-bottom:6px;border-bottom:1px solid var(--bd)}
.info-page p{font-size:.94rem;line-height:1.75;margin-bottom:12px;color:var(--txt2)}
.info-page ul{padding-left:20px;margin-bottom:12px}
.info-page li{font-size:.9rem;line-height:1.7;margin-bottom:6px;color:var(--txt2)}
.feature-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(235px,1fr));gap:12px;margin:16px 0}
.feature-card{background:var(--s1);border:1px solid var(--bd);border-radius:12px;padding:17px;transition:all .2s;cursor:default}
.feature-card:hover{border-color:var(--pri);transform:translateY(-2px);box-shadow:0 4px 16px rgba(124,92,252,.18)}
.feature-card h4{font-size:.92rem;font-weight:700;margin-bottom:6px;color:var(--acc2)}
.feature-card p{font-size:.86rem;margin:0;line-height:1.6}
.json-toggle{background:var(--s2);border:1px solid var(--bd);border-radius:8px;padding:11px 15px;cursor:pointer;font-size:.88rem;color:var(--txt2);margin:8px 0;display:flex;align-items:center;gap:8px;transition:all .2s;width:100%;text-align:left;font-family:inherit}
.json-toggle:hover{border-color:var(--pri);color:var(--txt)}
.json-content{display:none;margin-top:8px}
.json-content.open{display:block}
.copy-toast{position:fixed;bottom:20px;right:20px;background:var(--grn);color:#04231a;padding:11px 18px;border-radius:8px;font-size:.86rem;font-weight:600;z-index:1000;animation:slideUp .3s ease;pointer-events:none}
@keyframes slideUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
.mblock{background:var(--s2);border:1px solid var(--bd);border-radius:12px;padding:15px;margin-bottom:14px;overflow:hidden}
.mblock.green{border-color:rgba(52,211,153,.4)}
.mblock.cyan{border-color:rgba(34,211,238,.4)}
.mblock .mh{font-size:.84rem;font-weight:700;color:var(--acc2);text-transform:uppercase;letter-spacing:.6px;margin-bottom:10px;display:flex;align-items:center;gap:6px}
.mblock.green .mh{color:var(--grn)}
.mblock.cyan .mh{color:var(--acc2)}
table.kv2{width:100%;border-collapse:separate;border-spacing:0;border:1px solid var(--bd);border-radius:8px;overflow:hidden;margin:0}
table.kv2 th{width:34%;text-align:left;padding:9px 13px;background:var(--s3);color:var(--txt3);font-size:.78rem;text-transform:uppercase;letter-spacing:.3px;border-bottom:1px solid var(--bd);vertical-align:top}
table.kv2 td{padding:9px 13px;border-bottom:1px solid var(--bd);color:var(--txt2);font-size:.88rem;vertical-align:top;word-break:break-word}
table.kv2 tr:last-child th,table.kv2 tr:last-child td{border-bottom:none}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{background:var(--s3);border:1px solid var(--bd2);color:var(--txt2);padding:5px 11px;border-radius:20px;font-size:.8rem;word-break:break-word}
.dash{color:var(--txt3)}
.ok{color:var(--grn);font-weight:700}
.no{color:#fff;font-weight:800;background:var(--issue-fill);padding:1px 7px;border-radius:5px}
.num{color:var(--acc2);font-weight:700}
.str{color:var(--txt2)}
.more{text-align:center;color:var(--txt3);font-size:.8rem}
ol.steps{margin:0;padding-left:20px}
ol.steps li{font-size:.88rem;color:var(--txt2);line-height:1.75;margin-bottom:6px}
ul.where{margin:0;padding-left:20px}
ul.where li{font-size:.88rem;color:var(--txt2);line-height:1.7;margin-bottom:6px}
.acc{margin-bottom:8px;border:1px solid var(--bd);border-radius:8px;overflow:hidden}
.accb{width:100%;text-align:left;background:var(--s3);border:none;padding:11px 15px;color:var(--txt);font-size:.84rem;font-weight:600;cursor:pointer;font-family:inherit;display:flex;justify-content:space-between;align-items:center}
.accb .accarrow{transition:transform .2s;font-size:.7rem;color:var(--txt3)}
.accb.open .accarrow{transform:rotate(180deg)}
.accp{display:none;padding:14px 15px}
.accp.open{display:block}
.subs{display:flex;flex-direction:column;gap:10px}
.sub{border:1px solid var(--bd);border-radius:8px;overflow:hidden}
.subh{background:var(--s3);padding:9px 13px;font-size:.8rem;font-weight:700;color:var(--acc2);text-transform:uppercase;letter-spacing:.4px}
.subb{padding:13px}
.card .toggle-h{display:flex;justify-content:space-between;align-items:center;cursor:pointer;user-select:none}
.card .toggle-h .caret{transition:transform .2s;font-size:.8rem;color:var(--txt3)}
.card.closed .toggle-h .caret{transform:rotate(-90deg)}
.card .toggle-body{transition:max-height .3s ease,opacity .3s ease;overflow:hidden}
.card.closed .toggle-body{max-height:0!important;opacity:0;padding-top:0;padding-bottom:0}
.clickable-block{cursor:pointer;transition:border-color .2s}
.clickable-block:hover{border-color:var(--pri)!important}
.clickable-block .cb-hint{display:none;font-size:.72rem;color:var(--txt3);font-style:italic}
.clickable-block:hover .cb-hint{display:inline}
.mod-head{display:flex;align-items:center;gap:8px;cursor:pointer;user-select:none;padding:14px 16px;border-radius:14px 14px 0 0;margin:-22px -22px 14px;background:linear-gradient(135deg,rgba(124,92,252,.14),rgba(34,211,238,.08));border-bottom:1px solid var(--bd);transition:background .2s}
.mod-head:hover{background:linear-gradient(135deg,rgba(124,92,252,.24),rgba(34,211,238,.12))}
.mod-head .mnum{font-size:.72rem;font-weight:800;color:var(--pri);letter-spacing:1px}
.mod-head .mname{font-weight:700;color:var(--txt)}
.mod-head .mcaret{margin-left:auto;font-size:.8rem;color:var(--txt3);transition:transform .2s}
.mod-card.closed .mod-head .mcaret{transform:rotate(-90deg)}
.mod-card .mod-body{transition:max-height .35s ease,opacity .3s ease;overflow:hidden}
.mod-card.closed .mod-body{max-height:0!important;opacity:0;padding:0}
.detail-modal{position:fixed;inset:0;background:rgba(2,6,23,.72);z-index:2000;display:flex;align-items:center;justify-content:center;padding:30px;animation:fadeIn .2s ease}
.detail-modal .dm-box{background:var(--s1);border:1px solid var(--bd2);border-radius:14px;max-width:860px;width:100%;max-height:86vh;overflow:auto;box-shadow:0 20px 60px rgba(0,0,0,.5);padding:22px}
.detail-modal .dm-close{float:right;background:var(--s3);border:1px solid var(--bd2);color:var(--txt);border-radius:8px;padding:6px 14px;cursor:pointer;font-weight:700}
.detail-modal .dm-title{font-size:1.1rem;font-weight:700;color:var(--acc2);margin-bottom:12px;padding-right:40px}
.kv-click{cursor:pointer;position:relative}
.kv-click:hover{background:var(--s3)!important}
.tbl-click td{cursor:pointer}
.tbl-click tr:hover td{background:var(--s3)!important}
.dm-click{cursor:pointer}
.dm-click:hover{outline:1px dashed var(--pri);outline-offset:1px;border-radius:3px}
tr.dm-click:hover td{background:var(--s3)!important}
.sub.dm-click:hover{border-color:var(--pri)}
.chip.dm-click:hover{border-color:var(--pri);background:var(--s2)}
.section-click{cursor:pointer}
.section-click:hover{color:var(--pri)!important}
.section-click .cb-hint{display:none;font-size:.7rem;color:var(--txt3);font-weight:400;font-style:italic}
.section-click:hover .cb-hint{display:inline}
.bench-excellent{color:var(--grn);font-weight:700}
.bench-good{color:var(--acc2);font-weight:700}
.bench-needs{color:var(--yel);font-weight:700}
.bench-fail{color:var(--red);font-weight:700}
.bench-target{font-size:.72rem;color:var(--txt3)}
.pop{position:absolute;background:var(--s3);border:1px solid var(--bd2);border-radius:8px;padding:10px 12px;font-size:.78rem;color:var(--txt2);box-shadow:0 8px 24px rgba(0,0,0,.4);z-index:3000;max-width:320px;pointer-events:none;white-space:pre-wrap;word-break:break-word}
</style>
</head>
<body>
<div class="app">
<div class="topbar">
<div class="brand">
<h1>__CITE_LONG_NAME__</h1>
<div class="subtitle">22-Module Analysis for Search & Generative AI Optimization</div>
</div>
<div class="sep"></div>
<div class="status" id="topStatus">Ready - 22 modules loaded</div>
<div class="right">
<button class="theme-toggle" onclick="toggleTheme()" title="Toggle Dark/Light Mode"><div class="knob"></div></button>
</div>
</div>
<nav class="topnav" id="topnav">
<button class="navbtn on" id="navAnalyzer" onclick="navAnalyzer(this)">&#129517; Analyzer</button>
<button class="navbtn" onclick="showPage('about',this)">About the Tool</button>
<button class="navbtn" onclick="showPage('inputs',this)">Required Inputs</button>
<button class="navbtn" onclick="showPage('features',this)">Features &amp; Functions</button>
<button class="navbtn" onclick="showPage('outputs',this)">Outputs</button>
<button class="navbtn" onclick="showPage('impact',this)">Business Impact</button>
</nav>
<div class="main" id="mainArea">
<div id="sitePages">
<div class="page on" id="pg-analyzer">
<div class="input-wrap">
<div class="input-hero">
<h2 style="font-size:1.5rem;font-weight:700;background:linear-gradient(120deg,#a78bfa,#22d3ee);-webkit-background-clip:text;-webkit-text-fill-color:transparent">Content Analyzer</h2>
<p style="font-size:.9rem;color:var(--txt2);margin-top:6px">Fill in either a published URL or the manual inputs below, then run the full 22-module analysis. Everything the tool needs — nothing else on this page.</p>
</div>
<div class="mode-divider">&#9679; Analysis Mode</div>
<details class="url-section" open>
<summary>&#128279; Analyze Published URL</summary>
<p style="font-size:.82rem;color:var(--txt3);margin-bottom:10px">Paste a published blog/article URL. The tool will fetch and analyze its content across all 22 modules.</p>
<div class="fg"><label>Published Blog / Article URL</label><input id="iUrl" type="url" placeholder="https://example.com/blog/your-article"></div>
<div class="fg"><label>Brand Name (for URL mode)</label><input id="iUrlBrand" placeholder="Your Brand"></div>
<button type="button" class="btn btn-url" id="urlBtn" onclick="runUrlAnalysis()">&#9654; Analyze This URL</button>
</details>
<div class="mode-divider">&#9679; Or Manual Input</div>
<form id="fForm">
<details class="form-section" open>
<summary>Seed &amp; Entity</summary>
<div class="fg"><label>Seed Keyword *</label><input id="iSeed" required placeholder="best enterprise B2B SaaS accounting software"></div>
<div class="fg"><label>Primary Entity *</label><input id="iEntity" required placeholder="multi-currency accounting software"></div>
<div class="fg"><label>Brand Website URL</label><input id="iWebsite" placeholder="https://example.com"></div>
</details>
<details class="form-section" open>
<summary>Brand &amp; Audience</summary>
<div class="fg"><label>Brand Name</label><input id="iBrand" value="FinTech Pro"></div>
<div class="row2">
<div class="fg"><label>Locale</label><select id="iLocale"><option value="en-US">en-US</option><option value="en-GB">en-GB</option><option value="de-DE">de-DE</option><option value="fr-FR">fr-FR</option><option value="ja-JP">ja-JP</option><option value="en-AU">en-AU</option><option value="en-IN">en-IN</option><option value="es-ES">es-ES</option></select></div>
<div class="fg"><label>Device</label><select id="iDevice"><option value="desktop">Desktop</option><option value="mobile">Mobile</option></select></div>
</div>
<div class="row2">
<div class="fg"><label>Funnel</label><select id="iFunnel"><option value="top">Top</option><option value="middle" selected>Middle</option><option value="bottom">Bottom</option></select></div>
<div class="fg"><label>Knowledge</label><select id="iKnow"><option value="beginner">Beginner</option><option value="intermediate" selected>Intermediate</option><option value="advanced">Advanced</option><option value="expert">Expert</option><option value="c-suite">C-Suite</option></select></div>
</div>
<div class="fg"><label>Voice</label><select id="iVoice"><option value="authoritative" selected>Authoritative</option><option value="conversational">Conversational</option><option value="academic">Academic</option><option value="technical">Technical</option></select></div>
</details>
<details class="form-section">
<summary>Keywords &amp; SME</summary>
<div class="fg"><label>Secondary Keywords</label><input id="iSec" placeholder="cloud accounting,financial reporting"></div>
<div class="fg"><label>Blacklisted Terms</label><input id="iBlack" placeholder="game-changer,delve"></div>
<div class="fg"><label>SME Notes (pipe sep)</label><textarea id="iSME" placeholder="Note 1|Note 2|Note 3"></textarea></div>
</details>
<button type="submit" class="btn btn-go" id="runBtn">Run 22-Module Analysis</button>
</form>
<div id="statusBox" style="margin-top:12px"></div>
</div>
</div>
<div class="page" id="pg-about">
<div class="info-page">
<h2>Welcome to __CITE_LONG_NAME__</h2>
<p>A comprehensive 22-module analysis engine that evaluates your content for both traditional search engines and generative AI engines (ChatGPT, Gemini, Perplexity, Claude). Every module runs on <strong>real, live, verified data</strong> - live SERP results, Wikidata entities, Wayback Machine archives, live competitor page analysis, HTTP/header inspection, structured-data validation, live LLM citation testing (M22 share-of-voice), and verified statistics pulled from the web. Every finding is tied to an actual source. No fabricated numbers.</p>
<h3>Why This Tool Exists</h3>
<p>Modern SEO requires optimizing for two audiences: traditional search engines (Google, Bing) and generative AI engines (ChatGPT, Gemini, Perplexity). Most tools only address one. This platform analyzes your content across 22 specialized dimensions to ensure maximum visibility in both ecosystems - and tells you exactly what score to hit to win rankings, AI Overview extraction, and AI citations.</p>
</div>
</div>
<div class="page" id="pg-inputs">
<div class="info-page">
<h2>Required Inputs</h2>
<p>Two analysis modes. URL mode needs just a link; manual mode needs a seed keyword and a primary entity — everything else is optional and has working defaults.</p>
<h3>Mode A — Published URL (fastest)</h3>
<table><tr><th>Field</th><th>Required</th><th>What to enter</th><th>How the engine uses it</th></tr>
<tr><td><strong>Published Blog / Article URL</strong></td><td>Yes (URL mode)</td><td>Full public <span class="str">https://</span> article URL</td><td>Fetched live (SSRF-guarded) and parsed: title, meta, H1/H2s, body text, word/link/image counts, schema presence</td></tr>
<tr><td><strong>Brand Name</strong></td><td>No</td><td>Your brand</td><td>Brand-compliance and authority checks for the page</td></tr>
</table>
<h3>Mode B — Manual Input</h3>
<table><tr><th>Field</th><th>Required</th><th>What to enter</th><th>How the engine uses it</th></tr>
<tr><td><strong>Seed Keyword *</strong></td><td>Yes</td><td>Primary target query, e.g. <span class="str">best enterprise B2B SaaS accounting software</span></td><td>Anchors SERP research, briefs, GSC mapping, and intent detection</td></tr>
<tr><td><strong>Primary Entity *</strong></td><td>Yes</td><td>Main topic/entity, e.g. <span class="str">multi-currency accounting software</span></td><td>Knowledge-graph lookup, schema generation, PR angles, M22 citation prompts</td></tr>
<tr><td><strong>Brand Website URL</strong></td><td>No</td><td>Brand domain</td><td>Entity and link context for the analysis</td></tr>
<tr><td><strong>Brand Name</strong></td><td>No (default set)</td><td>Your brand</td><td>Voice, terminology, and regulated-claim compliance</td></tr>
<tr><td><strong>Locale / Device</strong></td><td>No (en-US / Desktop)</td><td>Target market &amp; device</td><td>Localized SERP, hreflang plan, mobile vs desktop checks</td></tr>
<tr><td><strong>Funnel / Knowledge / Voice</strong></td><td>No (defaults set)</td><td>Audience profile</td><td>Branches blueprints, prompt sets, and reading-level targets</td></tr>
<tr><td><strong>Secondary Keywords</strong></td><td>No</td><td>Comma-separated extras</td><td>Tracker queries, brief coverage, content-gap mapping</td></tr>
<tr><td><strong>Blacklist / SME notes</strong></td><td>No</td><td>Banned terms | expert quotes</td><td>Compliance enforcement + E-E-A-T quote placement</td></tr>
</table>
</div>
</div>
<div class="page" id="pg-features">
<div class="info-page">
<h3>What This Tool Does</h3>
<p>Runs 22 specialized analysis modules covering SERP analysis, GEO/AEO simulation, semantic structuring, E-E-A-T profiling, content decay detection, CDN edge preview, live LLM citation testing, and more. Each module outputs three layers:</p>
<ol class="steps">
<li><strong>Full Analysis</strong> - every score, finding, live statistic, and competitor benchmark, color-coded (green/amber/red) against its target.</li>
<li><strong>Score Benchmarks</strong> - the exact target/good/excellent thresholds for each score, with what each level means for rankings, AI Overviews, and AI citations.</li>
<li><strong>Recommendations & Action Plan</strong> - what to do, when to do it, which tools to use, and a ready-made A/B test plan to prove the change works.</li>
</ol>
<h3>Platform Functions &amp; Sub-Functions</h3>
<div class="feature-grid">
<div class="feature-card"><h4>Dual Content Score</h4><p>SEO + GEO score for any draft with must-include terms and competitor comparison (<span class="str">/api/score</span>).</p></div>
<div class="feature-card"><h4>SERP Brief Generator</h4><p>Outline, word targets, and questions derived from live SERP results (<span class="str">/api/brief</span>).</p></div>
<div class="feature-card"><h4>GSC Quick-Wins</h4><p>CSV upload → striking distance, decay, cannibalization; OAuth live mode when configured.</p></div>
<div class="feature-card"><h4>LLM Citation Testing</h4><p>M22 prompts ChatGPT, Gemini, Perplexity &amp; Claude; nightly SOV history per entity.</p></div>
<div class="feature-card"><h4>Action Center</h4><p>Every recommendation as an assignable task with CSV, Jira, and Linear export.</p></div>
<div class="feature-card"><h4>Share, PDF &amp; Agents</h4><p>OTP-verified email, versioned share links, slim PDF, JSON artifact, OpenAPI + MCP endpoint.</p></div>
</div>
<h3>Modules Overview</h3>
<div class="feature-grid">
<div class="feature-card" onclick="showModuleInfo('M01')"><h4>M01: SERP & Knowledge Graph</h4><p>Analyze SERP features, entity graphs, and Knowledge Panel opportunities. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M02')"><h4>M02: GEO & AEO Simulator</h4><p>Simulate Generative Engine and Answer Engine optimization strategies. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M03')"><h4>M03: Semantic Structure</h4><p>Validate schema markup, heading hierarchy, semantic HTML, plus 40–60-word answer-block extractability. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M04')"><h4>M04: E-E-A-T Gap Profiler</h4><p>Profile Experience, Expertise, Authoritativeness, and Trustworthiness gaps. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M05')"><h4>M05: Internal Link & Cannibalization</h4><p>Detect keyword cannibalization and optimize internal link architecture. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M06')"><h4>M06: Fluff & Cliche Decoder</h4><p>Identify filler content, cliches, and non-original phrases. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M07')"><h4>M07: Citation & Source Verifier</h4><p>Verify citation accuracy and source credibility for E-E-A-T signals. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M08')"><h4>M08: Multimodal Asset Blueprint</h4><p>Plan images, videos, infographics, and interactive assets — with video/transcript and WebP/AVIF audit. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M09')"><h4>M09: GEO Tracker</h4><p>Track GEO performance with live snapshots, longitudinal history, and M22 citation share-of-voice. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M10')"><h4>M10: CSR Simulator</h4><p>Simulate Client-Side Rendering impact on search engine indexing. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M11')"><h4>M11: RAG Tester</h4><p>Test content for Retrieval-Augmented Generation compatibility. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M12')"><h4>M12: Brand Compliance Engine</h4><p>Enforce brand voice, terminology, and style guidelines. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M13')"><h4>M13: Schema Payload Generator</h4><p>Generate complete JSON-LD schema payloads for rich results. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M14')"><h4>M14: Intent & Bounce Predictor</h4><p>Predict bounce risk and align content with user intent signals. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M15')"><h4>M15: Content Decay Engine</h4><p>Detect content freshness decay and generate refresh briefs. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M16')"><h4>M16: CDN Edge Previewer</h4><p>Preview edge-injected schema, headers, and pre-rendered HTML. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M17')"><h4>M17: A/B Testing Engine</h4><p>Design statistical A/B tests for content experiments. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M18')"><h4>M18: Indexing Sentinel</h4><p>Monitor indexing status, AI-crawler access (llms.txt + 9-bot audit), and crawl budget health. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M19')"><h4>M19: Localization Sync</h4><p>Manage hreflang, localized schema, and entity mapping. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M20')"><h4>M20: Digital PR Engine</h4><p>Plan PR outreach plus off-site authority: Wikipedia gap, Reddit/YouTube mentions, tier-1 likelihood. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M21')"><h4>M21: DOM Inspector</h4><p>Analyze DOM structure, layout shifts, and performance impact. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
<div class="feature-card" onclick="showModuleInfo('M22')"><h4>M22: Live LLM Citation Tester</h4><p>Prompt ChatGPT, Gemini, Perplexity &amp; Claude live — transcripts, citations, sentiment, share-of-voice. <b style="color:var(--acc2)">Click for details &rarr;</b></p></div>
</div>
</div>
</div>
<div class="page" id="pg-outputs">
<div class="info-page">
<h2>Outputs You Can Expect</h2>
<p>One run produces five compiled blueprints plus the executive summary and all 22 module reports. Each blueprint is a different cut of the same verified findings:</p>
<table><tr><th>Blueprint</th><th>What it contains</th></tr>
<tr><td><strong>Editorial &amp; Writing</strong></td><td>H1, H2/H3 outline with word targets, 40–60-word answer blocks, SME quote placements, information-gain checklist</td></tr>
<tr><td><strong>GEO &amp; AEO Optimization</strong></td><td>Readiness score, RAG chunk plan, per-engine strategies, citation triggers, required sources</td></tr>
<tr><td><strong>Technical Payload</strong></td><td>Copy-ready JSON-LD schemas, validation results, internal-link blueprint, cannibalization status</td></tr>
<tr><td><strong>CDN &amp; Edge Deployment</strong></td><td>Edge-worker snippet, live header inspection, pre-render simulation, deployment guide</td></tr>
<tr><td><strong>Post-Publish Sentinel</strong></td><td>Monitoring targets, alert rules, refresh brief, A/B designs, rollback guardrails</td></tr>
</table>
<h3>What You Get</h3>
<ul>
<li><strong>Executive Summary</strong> - High-level overview with critical issues and priorities</li>
<li><strong>Editorial Blueprint</strong> - Content outline, H1/H2/H3 structure, SME placements, answer blocks</li>
<li><strong>GEO Optimization</strong> - AI engine strategies, citation triggers, RAG chunking</li>
<li><strong>Technical Payload</strong> - JSON-LD schemas, validation, internal linking, DOM analysis</li>
<li><strong>CDN Deployment</strong> - Edge workers, headers, pre-render simulation</li>
<li><strong>Sentinel Brief</strong> - Monitoring config, alerts, A/B test design, rollback guards</li>
<li><strong>22 Module Results</strong> - Analysis first, then color-coded score benchmarks with targets, then a full action plan (what / when / tools / A/B test) for every module</li>
<li><strong>Live Verified Statistics</strong> - Real, sourced statistics extracted from live search, attached to every module</li>
<li><strong>Competitive Benchmarking</strong> - Your content measured against real, live competitors from actual SERP results</li>
<li><strong>Professional PDF Report</strong> - A polished, aligned report with cover page, table of contents, and all 22 modules — or a slim narrative-only PDF without the raw-JSON appendix</li>
<li><strong>Raw JSON</strong> - Complete data export for programmatic use, plus downloadable JSON artifact and versioned share links</li>
<li><strong>Action Center</strong> - Every recommendation as an assignable task (priority / effort / owner) with CSV, Jira, and Linear export</li>
</ul>
</div>
</div>
<div class="page" id="pg-impact">
<div class="info-page">
<h2>Business Impact</h2>
<p>What changes when content ships with this analysis behind it. Stated as mechanisms, not miracles — every claim below maps to a module output, and nothing here promises a ranking.</p>
<div class="feature-grid">
<div class="feature-card"><h4>Win Classic Search</h4><p>Briefs built from live SERP gaps, validated schema, decay refreshes, and internal-link repair feed the inputs rankings are decided on.</p></div>
<div class="feature-card"><h4>Get Cited by AI Answers</h4><p>40–60-word answer blocks, FAQ schema, and sourced statistics raise extractability; M22 measures citation share-of-voice over time.</p></div>
<div class="feature-card"><h4>Recover Zero-Click Losses</h4><p>GSC quick-wins separate AI-Overview impressions from classic clicks so you can see — and respond to — zero-click erosion.</p></div>
<div class="feature-card"><h4>Ship Faster as a Team</h4><p>One run replaces a stack of checkers; the Action Center turns findings into owned Jira/Linear tasks with effort estimates.</p></div>
<div class="feature-card"><h4>Protect the Brand</h4><p>Regulated-claim scans, trademark enforcement, and OTP-gated sharing keep compliance and distribution under control.</p></div>
<div class="feature-card"><h4>Compound the Moat</h4><p>Nightly tracker snapshots, off-site authority building, and refresh briefs turn one audit into a durable visibility program.</p></div>
</div>
<p style="margin-top:24px;color:var(--pri2);font-weight:600;font-size:.95rem">Start on the <strong>Analyzer</strong> page — enter your seed keyword and entity, then click <strong>Run 22-Module Analysis</strong>. Every result is generated from real-time research.</p>
</div>
</div>
</div>
<div id="resultsView" class="hidden"></div>
</div>
</div>

<script nonce="__CITE_NONCE__">
const MN={M01:"SERP & Knowledge Graph",M02:"GEO & AEO Simulator",M03:"Semantic Structure & Schema",M04:"E-E-A-T Gap Profiler",M05:"Internal Link & Cannibalization",M06:"Fluff & Cliche Decoder",M07:"Citation & Source Verifier",M08:"Multimodal Asset Blueprint",M09:"GEO Tracker",M10:"CSR Simulator",M11:"RAG Tester",M12:"Brand Compliance Engine",M13:"Schema Payload Generator",M14:"Intent & Bounce Predictor",M15:"Content Decay Engine",M16:"CDN Edge Previewer",M17:"A/B Testing Engine",M18:"Indexing Sentinel",M19:"Localization Sync",M20:"Digital PR Engine",M21:"DOM Inspector",M22:"Live LLM Citation Tester"};
const TABS=["exec","edit","geo","tech","cdn","snt","m01","m02","m03","m04","m05","m06","m07","m08","m09","m10","m11","m12","m13","m14","m15","m16","m17","m18","m19","m20","m21","m22","raw"];
const TAB_LABELS={exec:"Executive Summary",edit:"Editorial Blueprint",geo:"GEO Optimization",tech:"Technical Payload",cdn:"CDN Deployment",snt:"Sentinel Brief",raw:"Raw JSON"};
for(let i=1;i<=22;i++){const k="m"+(i<10?"0":"")+i;TAB_LABELS[k]=MN[k.toUpperCase()]||("Module "+i);}

function toggleTheme(){document.body.classList.toggle('light');localStorage.setItem('theme',document.body.classList.contains('light')?'light':'dark');}
(function(){const t=localStorage.getItem('theme');if(t==='light')document.body.classList.add('light');})();

function fetchWithTimeout(url,options={},timeoutMs=120000){
return new Promise((resolve,reject)=>{
const controller=new AbortController();
const timer=setTimeout(()=>controller.abort(),timeoutMs);
fetch(url,{...options,signal:controller.signal}).then(res=>{clearTimeout(timer);resolve(res);}).catch(err=>{clearTimeout(timer);if(err.name==='AbortError'){reject(new Error('Request timed out after '+(timeoutMs/1000)+' seconds. The analysis is taking longer than expected.'));}else{reject(err);}});
});
}

async function runUrlAnalysis(){
const url=document.getElementById('iUrl').value.trim();
const brand=document.getElementById('iUrlBrand').value.trim();
if(!url){alert('Please enter a published blog or article URL.');return;}
if(!url.startsWith('http')){alert('Please enter a valid URL starting with http:// or https://');return;}
const btn=document.getElementById('urlBtn');
btn.disabled=true;btn.textContent='Fetching & Analyzing...';
const aid='url_'+Date.now()+'_'+Math.floor(Math.random()*1e6);
showProgress('Fetching URL content & analyzing competitors...');
buildModGrid();
const poll=startProgressPolling(aid);
try{
const res=await fetchWithTimeout('/api/analyze-url',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:url,brand:brand,locale:'en-US',device:'desktop',analysis_id:aid})},300000);
if(!res.ok){const errText=await res.text();stopProgressPolling(poll);document.getElementById('statusBox').innerHTML='<p style="color:var(--red);font-size:.82rem">Server error ('+res.status+'): '+esc(errText.slice(0,200))+'</p>';btn.disabled=false;btn.textContent='\u25B6 Analyze This URL';return;}
const data=await res.json();
stopProgressPolling(poll);
if(data.error){document.getElementById('statusBox').innerHTML='<p style="color:var(--red);font-size:.82rem">Error: '+esc(JSON.stringify(data.error).slice(0,500))+'</p>';btn.disabled=false;btn.textContent='\u25B6 Analyze This URL';return;}
markModuleDots(data);
showComplete(data);
setTimeout(()=>renderAll(data),400);
}catch(err){stopProgressPolling(poll);document.getElementById('statusBox').innerHTML='<p style="color:var(--red);font-weight:600">'+err.message+'</p><p style="font-size:.82rem;color:var(--txt3);margin-top:8px">If this persists, try using the keyword-based analysis instead, or check the browser console (F12) for details.</p>';}
btn.disabled=false;btn.textContent='\u25B6 Analyze This URL';
}
function showProgress(label){
const el=document.getElementById('statusBox');
el.innerHTML='<div class="progress"><div class="fill" id="pFill" style="width:0%"></div></div><p id="pText" style="font-size:.82rem;color:var(--txt3);margin-top:4px">'+esc(label)+'</p><div class="mod-grid" id="modGrid"></div>';
}
function buildModGrid(){
const mg=document.getElementById('modGrid');
if(!mg)return;
mg.innerHTML='';
Object.entries(MN).forEach(([k,v])=>{mg.innerHTML+=`<div class="mod-i" id="m_${k}" title="${esc(v)}"><div class="d w"></div><span>${k}</span></div>`;});
}
function startProgressPolling(analysisId){
if(window._progTimer)clearInterval(window._progTimer);
const timer=setInterval(async()=>{
try{
const r=await fetch('/api/progress/'+analysisId,{cache:'no-store'});
if(!r.ok)return;
const d=await r.json();
if(!d.ok)return;
const f=document.getElementById('pFill');if(f)f.style.width=(d.percent||0)+'%';
const t=document.getElementById('pText');
if(t){
if(d.current_module&&d.current_module_name)t.textContent='Running '+d.current_module+' - '+d.current_module_name+'...';
else if(d.phase_label)t.textContent=d.phase_label;
}
applyProgressDots(d);
}catch(e){}
},600);
window._progTimer=timer;
return timer;
}
function stopProgressPolling(timer){
if(window._progTimer){clearInterval(window._progTimer);window._progTimer=null;}
}
function applyProgressDots(d){
if(!d.module_status)return;
Object.keys(MN).forEach(k=>{
const st=d.module_status[k];
const el=document.getElementById('m_'+k);
if(!el)return;
const dot=el.querySelector('.d');
if(st==='completed')dot.className='d ok';
else if(st==='error')dot.className='d er';
else if(st==='running')dot.className='d r';
});
}
function markModuleDots(data){
Object.keys(MN).forEach(k=>{const el=document.getElementById('m_'+k);if(el){const d=el.querySelector('.d');d.className=data.module_results&&data.module_results[k]&&!data.module_results[k].error?'d ok':'d er';}});
}
function showComplete(data){
const mods=data.module_results||{};const ok=Object.keys(MN).filter(k=>mods[k]&&!mods[k].error).length;const fail=Object.keys(MN).length-ok;
const meta=data.analysis_metadata||{};
const elapsed=(meta.started_at&&meta.completed_at)?Math.round((new Date(meta.completed_at)-new Date(meta.started_at))/1000)+'s':'';
document.getElementById('topStatus').textContent='Analysis complete - '+ok+'/'+Object.keys(MN).length+' modules';
const errList=Object.keys(mods).filter(k=>mods[k]&&mods[k].error);
document.getElementById('statusBox').innerHTML='<div style="background:rgba(52,211,153,.12);border:1px solid rgba(52,211,153,.4);border-radius:10px;padding:12px;margin-bottom:10px"><p style="color:var(--grn);font-weight:700;font-size:.9rem">&#10003; Analysis Complete</p><p style="font-size:.8rem;color:var(--txt2);margin-top:4px">'+ok+'/'+Object.keys(MN).length+' modules completed'+(fail?' &middot; '+fail+' failed':'')+(elapsed?' &middot; took '+elapsed:'')+'</p></div>'+(errList.length?'<p style="font-size:.78rem;color:var(--red);margin-bottom:8px">Failed modules: '+errList.join(', ')+'</p>':'');
const f=document.getElementById('pFill');if(f)f.style.width='100%';
}

function showToast(msg){const t=document.createElement('div');t.className='copy-toast';t.textContent=msg;document.body.appendChild(t);setTimeout(()=>t.remove(),2000);}
function copyText(txt){navigator.clipboard.writeText(txt).then(()=>showToast('Copied to clipboard!'));}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function showModuleInfo(mk){
const desc={
M01:"Analyzes the live SERP (DuckDuckGo), real SERP features (featured snippets, PAA, knowledge panels), and verifies Knowledge Graph entities against Wikidata (including Wikipedia sitelinks).",
M02:"Simulates how generative engines (Gemini, ChatGPT, Perplexity) and answer engines would treat your content. Uses real competitor pages to benchmark GEO readiness, citation triggers, and RAG-friendliness.",
M03:"Validates heading hierarchy, semantic HTML, schema markup and content flow. Compares your structure against real competitor headings from fetched pages.",
M04:"Profiles E-E-A-T gaps using live competitor entities, content gaps from fetched competitor pages, SME placement and unique value proposition analysis.",
M05:"Detects keyword cannibalization and builds internal link plans. Analyzes the actual link structure of the submitted URL (internal/external ratio, anchor text, real link health via HTTP verification).",
M06:"Scores fluff, cliches and AI-style patterns in your text using real competitor readability and fluff comparison.",
M07:"Verifies citations and sources in your content. Assesses hallucination risk and source credibility.",
M08:"Plans multimodal assets (images, video, infographics) benchmarked against real competitor media usage counts from fetched pages.",
M09:"Designs GEO/AEO tracking configuration, monitoring dashboards and alert systems, plus real related-query SERP landscape research.",
M10:"Simulates client-side rendering impact on indexing and content availability using the actual fetched HTML.",
M11:"Chunks your text and scores RAG-readiness, self-containedness and answer-extractability. Benchmarks against real competitor content depth.",
M12:"Enforces brand voice, terminology, regulated words and blacklisted terms across your content.",
M13:"Generates validated JSON-LD schemas (Article, FAQ, HowTo, Breadcrumb, Organization) from real entity and brand data with search-engine coverage analysis.",
M14:"Predicts bounce risk and intent alignment. Uses real competitor heading patterns and readability to benchmark your content's depth.",
M15:"Detects content decay using real Wayback Machine snapshots, HTTP status/headers and freshness scoring. Generates a refresh brief.",
M16:"Generates CDN edge worker snippets, server-header inspection and pre-render simulation for edge deployment.",
M17:"Designs statistical A/B tests for content experiments with sample-size, duration and rollback guardrails.",
M18:"Monitors indexing status and crawl budget health using real robots.txt, headers, sitemap and SERP presence.",
M19:"Builds hreflang configuration and localization sync using real related-query SERP research across locales.",
M20:"Creates a digital PR plan with real outlet discovery from live search, verified Wikidata entities and real competitor backlink/entity themes.",
M21:"Inspects the actual DOM from the fetched HTML: total elements, depth, layout-shift risk, script/style weight and rendering complexity.",
M22:"Prompts ChatGPT, Gemini, Perplexity and Claude with a fixed question set and captures transcripts, cited sources, sentiment and share-of-voice. Runs honest-mock without provider API keys."
};
openDetail(ev=null,null,mk,'key');
const m=document.getElementById('detailModal');
if(m){const t=m.querySelector('.dm-title');if(t)t.textContent=mk+': '+(MN[mk]||'');const box=m.querySelector('.dm-box');if(box){const p=document.createElement('p');p.style.cssText='margin:0 0 14px;padding:12px 14px;background:var(--s3);border-radius:8px;font-size:.9rem;color:var(--txt2);line-height:1.6';p.innerHTML=esc(desc[mk]||'');const title=m.querySelector('.dm-title');if(title)title.insertAdjacentElement('afterend',p);}}
}

function renderExportCard(){
return `<div class="card" style="border-color:var(--pri);margin-bottom:16px">
<h3>&#128228; Export &amp; Share Report</h3>
<div class="sg" style="grid-template-columns:1fr 1fr;gap:10px">
<button type="button" class="btn btn-go" onclick="downloadReportPdf(this)">&#11015; Download PDF Report</button>
<button type="button" class="btn btn-url" onclick="toggleMailBox()">&#9993; Email Me the PDF</button>
</div>
<div class="sg" style="grid-template-columns:1fr 1fr;gap:10px;margin-top:10px">
<button type="button" class="btn btn-url" onclick="downloadReportJson(this)">&#11015; Download JSON</button>
<button type="button" class="btn btn-url" onclick="shareReport(this)">&#128279; Copy Share Link</button>
</div>
<label style="display:flex;align-items:center;gap:8px;margin-top:12px;font-size:.82rem;color:var(--txt2);cursor:pointer"><input type="checkbox" id="slimPdf" style="width:auto"> Slim narrative PDF (skips the raw-JSON appendix — smaller &amp; faster)</label>
<p id="shareMsg" style="font-size:.82rem;margin-top:10px"></p>
<div id="mailBox" class="hidden" style="margin-top:14px">
<div class="fg"><label>Your Email Address</label><input id="mailEmail" type="email" placeholder="you@example.com"></div>
<button type="button" class="btn btn-go" id="otpBtn" onclick="sendOtp()" style="width:auto;padding:9px 18px">Send OTP</button>
<div id="otpRow" class="hidden" style="margin-top:12px">
<div class="fg"><label>Enter the 6-Digit OTP from Your Email</label><input id="mailOtp" inputmode="numeric" maxlength="6" placeholder="000000"></div>
<button type="button" class="btn btn-go" id="verifyBtn" onclick="verifyAndSend()" style="width:auto;padding:9px 18px">Verify &amp; Send PDF</button>
</div>
<p id="mailMsg" style="font-size:.82rem;margin-top:10px"></p>
</div>
</div>`;
}
function setMailMsg(m,err){const el=document.getElementById('mailMsg');if(!el)return;el.innerHTML=esc(m);el.style.color=err?'var(--red)':'var(--grn)';}
function toggleMailBox(){const b=document.getElementById('mailBox');if(b)b.classList.toggle('hidden');}
async function downloadReportPdf(btn){
const data=window._lastResults;
if(!data){showToast('Run an analysis first.');return;}
btn.disabled=true;btn.textContent='Generating PDF...';
try{
const res=await fetchWithTimeout('/api/download_pdf',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({report:data,narrative_only:!!(document.getElementById('slimPdf')||{}).checked})},60000);
if(!res.ok){const e=await res.json().catch(()=>({}));showToast((e.error||'PDF generation failed').slice(0,80));return;}
const blob=await res.blob();
const a=document.createElement('a');a.href=URL.createObjectURL(blob);
const cd=res.headers.get('Content-Disposition')||'';
const m=cd.match(/filename="?([^";]+)"?/);a.download=m?m[1]:'content_intelligence_report.pdf';
document.body.appendChild(a);a.click();a.remove();
setTimeout(()=>URL.revokeObjectURL(a.href),4000);
showToast('PDF downloaded!');
}catch(err){showToast('Failed: '+err.message.slice(0,80));}
finally{btn.disabled=false;btn.textContent='\u2B07 Download PDF Report';}
}
async function downloadReportJson(btn){
const data=window._lastResults;
if(!data){showToast('Run an analysis first.');return;}
btn.disabled=true;const old=btn.textContent;btn.textContent='Generating JSON...';
try{
const res=await fetchWithTimeout('/api/download_json',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({report:data})},60000);
if(!res.ok){const e=await res.json().catch(()=>({}));showToast((e.error||'JSON export failed').slice(0,80));return;}
const blob=await res.blob();
const a=document.createElement('a');a.href=URL.createObjectURL(blob);
const cd=res.headers.get('Content-Disposition')||'';
const m=cd.match(/filename="?([^";]+)"?/);a.download=m?m[1]:'content_report.json';
document.body.appendChild(a);a.click();a.remove();
setTimeout(()=>URL.revokeObjectURL(a.href),4000);
showToast('JSON downloaded!');
}catch(err){showToast('Failed: '+err.message.slice(0,80));}
finally{btn.disabled=false;btn.textContent=old;}
}
function setShareMsg(m,err){const el=document.getElementById('shareMsg');if(!el)return;el.innerHTML=esc(m);el.style.color=err?'var(--red)':'var(--grn)';}
async function shareReport(btn){
const data=window._lastResults;
if(!data){showToast('Run an analysis first.');return;}
btn.disabled=true;const old=btn.textContent;btn.textContent='Creating link...';
setShareMsg('Creating versioned share link...',false);
try{
const res=await fetchWithTimeout('/api/share',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({report:data})},30000);
const d=await res.json();
if(d.error){setShareMsg(d.error,true);}
else{
const url=(d.share_url||('/api/share/'+d.share_id));
const full=new URL(url,window.location.origin).href;
try{await navigator.clipboard.writeText(full);setShareMsg('Share link copied: '+full,false);}
catch(e){setShareMsg('Share link: '+full,false);}
}
}catch(err){setShareMsg('Failed: '+err.message,true);}
finally{btn.disabled=false;btn.textContent=old;}
}
async function sendOtp(){
const email=document.getElementById('mailEmail').value.trim();
if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)){setMailMsg('Please enter a valid email.',true);return;}
const btn=document.getElementById('otpBtn');btn.disabled=true;btn.textContent='Sending OTP...';
setMailMsg('Sending OTP to '+email+' ...',false);
try{
const res=await fetchWithTimeout('/api/send_otp',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})},30000);
const d=await res.json();
if(d.error){setMailMsg(d.error,true);}
else{setMailMsg('OTP sent to '+email+'. Check your inbox (and spam).',false);const r=document.getElementById('otpRow');if(r)r.classList.remove('hidden');}
}catch(err){setMailMsg('Failed: '+err.message,true);}
finally{btn.disabled=false;btn.textContent='Send OTP';}
}
async function verifyAndSend(){
const email=document.getElementById('mailEmail').value.trim();
const otp=document.getElementById('mailOtp').value.trim();
if(!otp||otp.length!==6){setMailMsg('Enter the 6-digit OTP.',true);return;}
const btn=document.getElementById('verifyBtn');btn.disabled=true;btn.textContent='Sending Report...';
setMailMsg('Verifying OTP and sending the PDF report...',false);
try{
const res=await fetchWithTimeout('/api/verify_and_send_report',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:email,otp:otp,report:window._lastResults})},60000);
const d=await res.json();
if(d.error){setMailMsg(d.error,true);}
else{setMailMsg('Success! PDF report sent to '+email+'.',false);}
}catch(err){setMailMsg('Failed: '+err.message,true);}
finally{btn.disabled=false;btn.textContent='Verify & Send PDF';}
}

document.getElementById('fForm').addEventListener('submit',async e=>{
e.preventDefault();
const btn=document.getElementById('runBtn');
btn.disabled=true;btn.textContent='Running 22-Module Analysis...';
const aid='an_'+Date.now()+'_'+Math.floor(Math.random()*1e6);
showProgress('Fetching live SERP data & analyzing competitors...');
buildModGrid();
const poll=startProgressPolling(aid);
try{
const body={seed:document.getElementById('iSeed').value,entity:document.getElementById('iEntity').value,brand:document.getElementById('iBrand').value,website:document.getElementById('iWebsite').value,locale:document.getElementById('iLocale').value,device:document.getElementById('iDevice').value,funnel:document.getElementById('iFunnel').value,knowledge:document.getElementById('iKnow').value,voice:document.getElementById('iVoice').value,secondary:document.getElementById('iSec').value,blacklist:document.getElementById('iBlack').value,sme:document.getElementById('iSME').value,analysis_id:aid};
const res=await fetchWithTimeout('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)},300000);
if(!res.ok){const errText=await res.text();stopProgressPolling(poll);document.getElementById('statusBox').innerHTML='<p style="color:var(--red);font-size:.82rem">Server error ('+res.status+'): '+esc(errText.slice(0,200))+'</p>';btn.disabled=false;btn.textContent='Run 22-Module Analysis';return;}
const data=await res.json();
stopProgressPolling(poll);
window._lastResults=data;
if(data.error){document.getElementById('statusBox').innerHTML='<p style="color:var(--red);font-size:.82rem">Error: '+esc(JSON.stringify(data.error).slice(0,500))+'</p>';btn.disabled=false;btn.textContent='Run 22-Module Analysis';return;}
markModuleDots(data);
showComplete(data);
setTimeout(()=>renderAll(data),400);
}catch(err){stopProgressPolling(poll);document.getElementById('statusBox').innerHTML='<p style="color:var(--red);font-weight:600">'+err.message+'</p><p style="font-size:.82rem;color:var(--txt3);margin-top:8px">If this persists, check the browser console (F12) for details, or try refreshing the page.</p>';}
btn.disabled=false;btn.textContent='Run 22-Module Analysis';
});

function renderAll(data){
const ma=document.getElementById('resultsView');
const b=data.blueprint||{};
const mr=data.module_results||{};
const ud=data._url_data||null;
let urlBanner='';
if(ud){
urlBanner=`<div class="card" style="border-color:var(--acc);margin-bottom:16px">
<h3>&#128279; URL Analysis Results</h3>
<div class="sg">
<div class="sb b"><div class="v" style="font-size:1rem;word-break:break-all">${esc(ud.url||'')}</div><div class="l">Analyzed URL</div></div>
<div class="sb"><div class="v">${esc(ud.title||'N/A')}</div><div class="l">Page Title</div></div>
<div class="sb p"><div class="v">${ud.word_count||0}</div><div class="l">Words</div></div>
<div class="sb g"><div class="v">${ud.link_count||0}</div><div class="l">Links</div></div>
<div class="sb"><div class="v">${ud.image_count||0}</div><div class="l">Images</div></div>
<div class="sb ${ud.has_schema?'g':'r'}"><div class="v">${ud.has_schema?'Yes':'No'}</div><div class="l">Schema Found</div></div>
</div>
${ud.h1?'<p style="font-size:.85rem;margin-top:8px"><strong>H1:</strong> '+esc(ud.h1)+'</p>':''}
${ud.meta_desc?'<p style="font-size:.82rem;color:var(--txt3)"><strong>Meta:</strong> '+esc(ud.meta_desc.substring(0,200))+'</p>':''}
${ud.h2s&&ud.h2s.length?'<p style="font-size:.82rem;color:var(--txt3)"><strong>H2s Found:</strong> '+ud.h2s.length+' headings</p>':''}
</div>`;
}
let tabs='<div class="tabs">';
TABS.forEach((t,i)=>{tabs+=`<button class="tab${i===0?' on':''}" onclick="showTab('${t}',this)">${TAB_LABELS[t]||t}</button>`;});
tabs+='</div>';
let panels='';
panels+=`<div class="panel on" id="p_exec">${urlBanner}${renderExportCard()}${renderExec(b.executive_summary||{})}</div>`;
panels+=`<div class="panel" id="p_edit">${renderEdit(b.output_1_editorial_blueprint||{})}</div>`;
panels+=`<div class="panel" id="p_geo">${renderGeo(b.output_2_geo_optimization||{})}</div>`;
panels+=`<div class="panel" id="p_tech">${renderTech(b.output_3_technical_payload||{})}</div>`;
panels+=`<div class="panel" id="p_cdn">${renderCDN(b.output_4_cdn_deployment||{})}</div>`;
panels+=`<div class="panel" id="p_snt">${renderSnt(b.output_5_sentinel_brief||{})}</div>`;
for(let i=1;i<=22;i++){const k="m"+(i<10?"0":"")+i;const mk="M"+(i<10?"0":"")+i;panels+=`<div class="panel" id="p_${k}">${renderModule(mk,mr[mk]||{})}</div>`;}
window._lastResults=data;window._rawB=b;window._rawMr=mr;
panels+=`<div class="panel" id="p_raw">
<div class="card"><h3>Full Blueprint JSON</h3>
<button class="json-toggle" onclick="this.nextElementSibling.classList.toggle('open');this.textContent=this.nextElementSibling.classList.contains('open')?'Hide Blueprint JSON':'Show Blueprint JSON'">&#128196; Show Blueprint JSON</button>
<div class="json-content"><pre><code id="rawBCode"></code></pre><button class="btn" style="margin-top:8px;background:var(--txt);color:var(--bg);width:auto;padding:7px 16px;font-size:.82rem" onclick="copyText(JSON.stringify(window._rawB,null,2))">Copy Blueprint JSON</button></div></div>
<div class="card"><h3>Full Module Results JSON</h3>
<button class="json-toggle" onclick="this.nextElementSibling.classList.toggle('open');this.textContent=this.nextElementSibling.classList.contains('open')?'Hide Module JSON':'Show Module JSON'">&#128196; Show Module Results JSON</button>
<div class="json-content"><pre><code id="rawMrCode"></code></pre><button class="btn" style="margin-top:8px;background:var(--txt);color:var(--bg);width:auto;padding:7px 16px;font-size:.82rem" onclick="copyText(JSON.stringify(window._rawMr,null,2))">Copy Module JSON</button></div></div></div>`;
ma.innerHTML=`<button class="btn btn-url" style="width:auto;padding:9px 18px;margin-bottom:14px" onclick="backToSite()">&#8592; New Analysis</button>`+tabs+panels;
document.getElementById('rawBCode').innerHTML=hl(JSON.stringify(b,null,2));
document.getElementById('rawMrCode').innerHTML=hl(JSON.stringify(mr,null,2));
showResultsView();
}

function showPage(id,el){document.querySelectorAll('.navbtn').forEach(t=>t.classList.remove('on'));if(el)el.classList.add('on');document.getElementById('resultsView').classList.add('hidden');document.getElementById('sitePages').classList.remove('hidden');document.querySelectorAll('.page').forEach(p=>p.classList.remove('on'));const p=document.getElementById('pg-'+id);if(p)p.classList.add('on');const m=document.getElementById('mainArea');if(m)m.scrollTop=0;}
function showResultsView(){document.getElementById('sitePages').classList.add('hidden');document.getElementById('resultsView').classList.remove('hidden');document.querySelectorAll('.navbtn').forEach(t=>t.classList.remove('on'));const nb=document.getElementById('navAnalyzer');if(nb)nb.classList.add('on');const m=document.getElementById('mainArea');if(m)m.scrollTop=0;}
function navAnalyzer(el){if(window._lastResults&&document.getElementById('resultsView').innerHTML.trim()){showResultsView();document.querySelectorAll('.navbtn').forEach(t=>t.classList.remove('on'));if(el)el.classList.add('on');const nb=document.getElementById('navAnalyzer');if(nb)nb.classList.add('on');}else{showPage('analyzer',el);}}
function backToSite(){showPage('analyzer',document.getElementById('navAnalyzer'));}

function showTab(id,el){document.querySelectorAll('.tab').forEach(t=>t.classList.remove('on'));document.querySelectorAll('.panel').forEach(p=>p.classList.remove('on'));const btn=el||(typeof event!=='undefined'&&event?(event.currentTarget||(event.target&&event.target.closest?event.target.closest('.tab'):null)):null);if(btn)btn.classList.add('on');const p=document.getElementById('p_'+id);if(p)p.classList.add('on');}

function renderExec(s){
let h=`<div class="card"><h3 class="section-click" onclick="openDetailValue('Executive Summary',window._rawB.executive_summary||window._rawB&&{})" title="Click for full raw data">&#127919; Executive Summary <span class="cb-hint">(click for full detail)</span></h3>`;
h+=`<div class="sg"><div class="sb b"><div class="v">${s.total_modules_executed||22}</div><div class="l">Modules</div></div><div class="sb r"><div class="v">${s.critical_issues_count||0}</div><div class="l">Critical</div></div><div class="sb y"><div class="v">${s.high_priority_count||0}</div><div class="l">High Priority</div></div><div class="sb p"><div class="v">${s.total_recommendations||0}</div><div class="l">Recommendations</div></div></div>`;
const cl=s.competitive_landscape||{};
if(cl.competitors_analyzed){
h+=`<div class="mblock cyan" style="margin-top:16px"><div class="mh">&#128202; Live Competitive Landscape</div>`;
h+=`<div class="sg" style="grid-template-columns:repeat(auto-fit,minmax(140px,1fr))"><div class="sb b"><div class="v">${cl.competitors_analyzed}</div><div class="l">Competitors Analyzed</div></div><div class="sb"><div class="v">${cl.serp_results_reviewed||0}</div><div class="l">SERP Results</div></div><div class="sb g"><div class="v">${(cl.content_gaps_vs_competitors||[]).length}</div><div class="l">Content Gaps</div></div><div class="sb p"><div class="v">${(cl.competitor_entity_themes||[]).length}</div><div class="l">Entity Themes</div></div></div>`;
const yvc=cl.your_content_vs_competitors||{};
if(yvc.word_count_yours){
h+=`<table><tr><th>Metric</th><th>Your Content</th><th>Competitor Avg</th><th>Delta</th><th>Position</th></tr>`;
if(yvc.word_count_yours!==undefined)h+=`<tr><td><strong>Word Count</strong></td><td>${yvc.word_count_yours||'N/A'}</td><td>${yvc.word_count_competitor_average||0}</td><td>${yvc.word_count_delta_percent!==null&&yvc.word_count_delta_percent!==undefined?(yvc.word_count_delta_percent>0?'<span class="ok">+':'<span class="no">')+yvc.word_count_delta_percent+'%</span>':'N/A'}</td><td>${yvc.word_count_position||''}</td></tr>`;
if(yvc.link_count_yours!==undefined)h+=`<tr><td><strong>Links</strong></td><td>${yvc.link_count_yours||'N/A'}</td><td>${yvc.link_count_competitor_average||0}</td><td colspan="2">&nbsp;</td></tr>`;
if(yvc.image_count_yours!==undefined)h+=`<tr><td><strong>Images</strong></td><td>${yvc.image_count_yours||'N/A'}</td><td>${yvc.image_count_competitor_average||0}</td><td colspan="2">&nbsp;</td></tr>`;
h+=`<tr><td><strong>Schema</strong></td><td>${yvc.schema_present_yours?'<span class="ok">Yes</span>':'<span class="no">No</span>'}</td><td>${yvc.schema_competitor_percentage||0}% adoption</td><td colspan="2">&nbsp;</td></tr>`;
h+=`</table>`;
}
const ccb=cl.competitor_content_benchmarks||{};
if(ccb.average_word_count){
h+=`<h4>Competitor Content Benchmarks (real, from N=${cl.competitors_analyzed} live pages)</h4><table><tr><th>Benchmark</th><th>Avg</th><th>Median</th><th>Max</th><th>P75</th></tr>`;
h+=`<tr><td>Word Count</td><td>${ccb.average_word_count||0}</td><td>${ccb.median_word_count||0}</td><td>${ccb.max_word_count||0}</td><td>${ccb.percentile_75_word_count||0}</td></tr>`;
h+=`<tr><td>H2 Headings</td><td>${ccb.average_h2_count||0}</td><td colspan="3">&nbsp;</td></tr>`;
h+=`<tr><td>H3 Headings</td><td>${ccb.average_h3_count||0}</td><td colspan="3">&nbsp;</td></tr>`;
h+=`<tr><td>Images</td><td>${ccb.average_image_count||0}</td><td colspan="3">&nbsp;</td></tr>`;
h+=`<tr><td>Internal Links</td><td>${ccb.average_internal_links||0}</td><td colspan="3">&nbsp;</td></tr>`;
h+=`<tr><td>External Links</td><td>${ccb.average_external_links||0}</td><td colspan="3">&nbsp;</td></tr>`;
h+=`<tr><td>Schema Adoption</td><td>${ccb.schema_adoption_percentage||0}%</td><td colspan="3">&nbsp;</td></tr>`;
h+=`</table>`;
}
const gaps=cl.content_gaps_vs_competitors||[];
if(gaps.length){h+=`<h4>Content Gaps vs Competitors (${gaps.length})</h4><div class="chips">${gaps.slice(0,15).map(g=>'<span class="chip">'+esc(String(g))+'</span>').join('')}</div>`;}
const ent=cl.competitor_entity_themes||[];
if(ent.length){h+=`<h4>Competitor Entity Themes</h4><div class="chips">${ent.slice(0,10).map(e=>'<span class="chip">'+esc(typeof e==='object'?JSON.stringify(e):String(e))+'</span>').join('')}</div>`;}
h+=`</div>`;
}
if(s.critical_issues&&s.critical_issues.length){h+=`<h4>Critical Issues</h4><table><tr><th>Module</th><th>Action</th><th>Detail</th></tr>`;s.critical_issues.forEach(i=>{h+=`<tr class="issue"><td><span class="tag cr">CRITICAL</span> ${esc(i.module||'')}</td><td>${esc(i.action||'')}</td><td>${esc(i.detail||'')}</td></tr>`;});h+=`</table>`;}
if(s.high_priority_actions&&s.high_priority_actions.length){h+=`<h4>High Priority Actions</h4><table><tr><th>Module</th><th>Action</th><th>Detail</th></tr>`;s.high_priority_actions.forEach(i=>{h+=`<tr class="issue"><td><span class="tag hi">HIGH</span> ${esc(i.module||'')}</td><td>${esc(i.action||'')}</td><td>${esc(i.detail||'')}</td></tr>`;});h+=`</table>`;}
h+=`</div>`;return h;}

function renderEdit(e){
let h=`<div class="card"><h3 class="section-click" onclick="openDetailValue('Editorial Blueprint',window._rawB.output_1_editorial_blueprint||{})" title="Click for full raw data">&#128221; Editorial &amp; Writing Blueprint <span class="cb-hint">(click for full detail)</span></h3>`;
const o=e.structural_outline||{};
h+=`<div class="sg"><div class="sb b"><div class="v">${o.total_estimated_words||'N/A'}</div><div class="l">Est. Words</div></div><div class="sb"><div class="v">${o.total_sections||0}</div><div class="l">H2 Sections</div></div><div class="sb p"><div class="v">${(e.direct_answer_blocks||[]).length}</div><div class="l">Answer Blocks</div></div><div class="sb g"><div class="v">${(e.smee_placement_markers||[]).length}</div><div class="l">SME Placements</div></div></div>`;
if(o.h1){h+=`<h4>H1 Title</h4><p style="font-size:.95rem;margin-bottom:12px"><strong>${esc(o.h1.title||'')}</strong></p><p style="margin-bottom:14px">${esc(o.h1.purpose||'')} | Target: ${o.h1.word_count_target||''}</p>`;}
if(o.h2_sections){h+=`<h4>Content Outline (${o.h2_sections.length} Sections)</h4><table><tr><th>#</th><th>Heading</th><th>Content Type</th><th>Word Target</th><th>Schema</th><th>Direct Answer</th></tr>`;o.h2_sections.forEach((s,i)=>{h+=`<tr><td>${i+1}</td><td><strong>${esc(s.title||'')}</strong></td><td>${esc(s.content_type||'')}</td><td>${s.word_count_target||''}</td><td>${s.schema_type||'none'}</td><td>${s.direct_answer_required?'&#10003;':'-'}</td></tr>`;if(s.h3_subsections){s.h3_subsections.forEach(j=>{h+=`<tr><td></td><td style="padding-left:20px;color:var(--txt3)">${esc(j.title||'')}</td><td>${esc(j.content_type||'')}</td><td>${j.word_count_target||''}</td><td></td><td></td></tr>`;});}});h+=`</table>`;}
const dab=e.direct_answer_blocks||[];
if(dab.length){h+=`<h4>Direct Answer Blocks (${dab.length})</h4><table><tr><th>ID</th><th>Heading Context</th><th>Word Count</th><th>Format</th><th>Citation Prob</th></tr>`;dab.forEach(d=>{h+=`<tr><td>${d.block_id||''}</td><td>${esc(d.heading_context||'')}</td><td>${d.target_word_count||''}</td><td>${esc(d.extraction_format||'')}</td><td>${d.citation_probability||''}</td></tr>`;});h+=`</table>`;}
const sm=e.smee_placement_markers||[];
if(sm.length){h+=`<h4>SME Quote Placements (${sm.length})</h4><table><tr><th>Expert</th><th>Title</th><th>Target Section</th><th>Priority</th><th>E-E-A-T Impact</th></tr>`;sm.forEach(s=>{h+=`<tr><td>${esc(s.sme_name||'')}</td><td>${esc(s.sme_title||'')}</td><td>${esc(s.target_section||'')}</td><td><span class="tag ${s.priority==='CRITICAL'?'cr':s.priority==='HIGH'?'hi':'md'}">${s.priority||''}</span></td><td>${s.eEat_enhancement||''}</td></tr>`;});h+=`</table>`;}
const ig=e.information_gain_checklist||[];
if(ig.length){h+=`<h4>Information Gain Checklist (${ig.length} Gaps)</h4><table><tr><th>Gap</th><th>Description</th><th>Opportunity</th><th>Action</th></tr>`;ig.forEach(g=>{h+=`<tr><td><span class="tag ${g.opportunity_level==='HIGH'?'cr':'hi'}">${g.opportunity_level||''}</span> ${g.category||''}</td><td>${g.description||''}</td><td>Competitor mentions: ${g.competitor_mention_count||0}</td><td>${g.recommended_action||''}</td></tr>`;});h+=`</table>`;}
const uv=e.unique_value_propositions||[];
if(uv.length){h+=`<h4>Unique Value Propositions (${uv.length})</h4><table><tr><th>UVP Type</th><th>Description</th><th>Differentiation Score</th><th>Recommendation</th></tr>`;uv.forEach(u=>{h+=`<tr><td>${u.uvp_type||''}</td><td>${u.description||''}</td><td>${u.differentiation_score||''}</td><td>${u.recommendation||''}</td></tr>`;});h+=`</table>`;}
const q=e.quality_targets||{};
if(Object.keys(q).length){h+=`<h4>Quality Targets</h4><table>`;Object.entries(q).forEach(([k,v])=>{h+=`<tr><td><strong>${esc(k.replace(/_/g,' '))}</strong></td><td>${esc(String(v))}</td></tr>`;});h+=`</table>`;}
const fl=e.content_flow||{};
if(Object.keys(fl).length){h+=`<h4>Content Flow Strategy</h4><table>`;Object.entries(fl).forEach(([k,v])=>{h+=`<tr><td><strong>${k.replace(/_/g,' ')}</strong></td><td>${Array.isArray(v)?v.join(', '):v}</td></tr>`;});h+=`</table>`;}
h+=`</div>`;return h;}

function renderGeo(g){
let h=`<div class="card"><h3 class="section-click" onclick="openDetailValue('GEO & AEO Optimization',window._rawB.output_2_geo_optimization||{})" title="Click for full raw data">&#127760; GEO &amp; AEO Optimization <span class="cb-hint">(click for full detail)</span></h3>`;
h+=`<div class="sg"><div class="sb ${(g.geo_readiness_score||0)>.6?'g':(g.geo_readiness_score||0)>.3?'y':'r'}"><div class="v">${(g.geo_readiness_score||0).toFixed(2)}</div><div class="l">GEO Readiness</div></div><div class="sb ${(g.rag_optimized_chunks||{}).rag_readiness_score>.6?'g':'y'}"><div class="v">${((g.rag_optimized_chunks||{}).rag_readiness_score||0).toFixed(3)}</div><div class="l">RAG Score</div></div><div class="sb b"><div class="v">${(g.rag_optimized_chunks||{}).total_chunks||0}</div><div class="l">RAG Chunks</div></div><div class="sb p"><div class="v">${(g.citation_triggers||[]).length}</div><div class="l">Citation Triggers</div></div></div>`;
const abs=g.answer_block_strategy||{};
if(Object.keys(abs).length){h+=`<h4>Answer Block Strategy</h4>`;Object.entries(abs).forEach(([type,cfg])=>{h+=`<h4 style="font-size:.84rem;margin-top:8px">${type.replace(/_/g,' ').toUpperCase()}</h4><table>`;if(typeof cfg==='object'&&!Array.isArray(cfg)){Object.entries(cfg).forEach(([k,v])=>{h+=`<tr><td><strong>${k.replace(/_/g,' ')}</strong></td><td>${typeof v==='object'?JSON.stringify(v):v}</td></tr>`;});}h+=`</table>`;});}
const ess=g.engine_specific_strategies||{};
if(Object.keys(ess).length){h+=`<h4>Engine-Specific Strategies</h4>`;Object.entries(ess).forEach(([eng,strats])=>{h+=`<h4 style="font-size:.84rem">${eng.replace(/_/g,' ').toUpperCase()}</h4><ul>`;strats.forEach(s=>{h+=`<li>${s}</li>`;});h+=`</ul>`;});}
const ct=g.citation_triggers||[];
if(ct.length){h+=`<h4>Citation Triggers (${ct.length})</h4><table><tr><th>Type</th><th>Probability</th><th>Position</th><th>Frequency</th><th>Recommendation</th></tr>`;ct.forEach(t=>{h+=`<tr><td>${t.trigger_type||''}</td><td>${t.citation_probability||''}</td><td>${t.optimal_position||''}</td><td>${t.frequency_in_competitors||0}</td><td>${t.recommendation||''}</td></tr>`;});h+=`</table>`;}
const cs=g.citation_source_targets||[];
if(cs.length){h+=`<h4>Required Citation Sources (${cs.length})</h4><table><tr><th>Type</th><th>Description</th><th>Priority</th></tr>`;cs.forEach(c=>{h+=`<tr><td>${c.type||''}</td><td>${c.description||''}</td><td><span class="tag ${c.priority==='CRITICAL'?'cr':c.priority==='HIGH'?'hi':'md'}">${c.priority||''}</span></td></tr>`;});h+=`</table>`;}
const imp=g.estimated_ai_visibility_improvement||{};
if(Object.keys(imp).length){h+=`<h4>Estimated Improvements</h4><table>`;Object.entries(imp).forEach(([k,v])=>{h+=`<tr><td><strong>${esc(k.replace(/_/g,' '))}</strong></td><td>${esc(String(v))}</td></tr>`;});h+=`</table>`;}
h+=`</div>`;return h;}

function renderTech(t){
let h=`<div class="card"><h3 class="section-click" onclick="openDetailValue('Technical Payload',window._rawB.output_3_technical_payload||{})" title="Click for full raw data">&#9881; Technical Payload <span class="cb-hint">(click for full detail)</span></h3>`;
h+=`<div class="sg"><div class="sb b"><div class="v">${Object.keys(t.json_ld_schemas||{}).length}</div><div class="l">Schema Types</div></div><div class="sb ${(t.cannibalization_status||'')==='LOW'?'g':'r'}"><div class="v">${t.cannibalization_status||'N/A'}</div><div class="l">Cannibalization</div></div><div class="sb ${(t.hallucination_risk||'')==='MINIMAL'?'g':'r'}"><div class="v">${t.hallucination_risk||'N/A'}</div><div class="l">Hallucination Risk</div></div><div class="sb b"><div class="v">${t.dom_size||0}</div><div class="l">DOM Elements</div></div><div class="sb"><div class="v">${t.csr_rendering_status||'N/A'}</div><div class="l">Render Mode</div></div></div>`;
const schemas=t.json_ld_schemas||{};
if(Object.keys(schemas).length){h+=`<h4>JSON-LD Schemas (${Object.keys(schemas).length})</h4>`;Object.entries(schemas).forEach(([nm,sc])=>{const id='sch_'+nm.replace(/[^a-z0-9]/gi,'');h+=`<button class="json-toggle" onclick="document.getElementById('${id}').classList.toggle('open');this.textContent=document.getElementById('${id}').classList.contains('open')?'Hide ${nm.toUpperCase()} Schema':'Show ${nm.toUpperCase()} Schema'">&#128196; Show ${nm.toUpperCase()} Schema</button><div class="json-content" id="${id}"><pre><code>${hl(JSON.stringify(sc,null,2))}</code></pre></div>`;});}
const il=t.internal_linking_blueprint||{};
if(Object.keys(il).length){h+=`<h4>Internal Linking Blueprint</h4><table>`;Object.entries(il).forEach(([k,v])=>{if(typeof v!=='object')h+=`<tr><td><strong>${esc(k.replace(/_/g,' '))}</strong></td><td>${esc(String(v))}</td></tr>`;});h+=`</table>`;}
const sv=t.schema_validation||{};
if(Object.keys(sv).length){h+=`<h4>Schema Validation</h4><table><tr><th>Schema</th><th>Valid</th><th>Errors</th></tr>`;Object.entries(sv).forEach(([k,v])=>{h+=`<tr${v.valid?'':' class="issue"'}><td>${k}</td><td><span class="tag ${v.valid?'lo':'cr'}">${v.valid?'VALID':'INVALID'}</span></td><td>${(v.errors||[]).join('; ')||'None'}</td></tr>`;});h+=`</table>`;}
const se=t.search_engine_coverage||{};
if(Object.keys(se).length){h+=`<h4>Search Engine Coverage</h4>`;if(se.engine_coverage){h+=`<table><tr><th>Engine</th><th>Coverage</th><th>Rich Results</th></tr>`;Object.entries(se.engine_coverage).forEach(([k,v])=>{h+=`<tr><td>${k}</td><td>${v.coverage}/${(v.supported_types||[]).length} types</td><td>${v.rich_results_eligible?'Yes':'No'}</td></tr>`;});h+=`</table>`;}}
h+=`</div>`;return h;}

function renderCDN(c){
let h=`<div class="card"><h3 class="section-click" onclick="openDetailValue('CDN & Edge Deployment',window._rawB.output_4_cdn_deployment||{})" title="Click for full raw data">&#128231; CDN &amp; Edge Deployment <span class="cb-hint">(click for full detail)</span></h3>`;
const ew=c.edge_worker_snippet||{};
if(ew.worker_code){h+=`<h4>Edge Worker Code (${ew.cdn_provider||'Cloudflare'})</h4><pre><code>${ew.worker_code}</code></pre>`;if(ew.testing_steps){h+=`<h4>Testing Steps</h4><ul>`;ew.testing_steps.forEach(s=>{h+=`<li>${s}</li>`;});h+=`</ul>`;}}
const sh=c.server_header_inspection||{};
if(sh.inspection_results){h+=`<h4>Server Header Inspection</h4><table><tr><th>Header</th><th>Expected</th><th>Current</th><th>Status</th></tr>`;sh.inspection_results.forEach(r=>{h+=`<tr class="${r.status==='CORRECT'?'':'issue'}"><td>${r.header}</td><td style="font-size:.8rem">${r.expected}</td><td>${r.current}</td><td><span class="tag ${r.status==='CORRECT'?'lo':'cr'}">${r.status}</span></td></tr>`;});h+=`</table>`;}
const pr=c.prerender_simulation||{};
if(Object.keys(pr).length){h+=`<h4>Pre-Render Simulation</h4><table>`;Object.entries(pr).forEach(([k,v])=>{if(typeof v!=='object')h+=`<tr><td><strong>${esc(k.replace(/_/g,' '))}</strong></td><td>${esc(String(v))}</td></tr>`;else if(v&&typeof v==='object'){Object.entries(v).forEach(([k2,v2])=>{h+=`<tr><td style="padding-left:16px">${k2.replace(/_/g,' ')}</td><td>${v2}</td></tr>`;});}});h+=`</table>`;}
const cd=c.cdn_configuration||{};
if(Object.keys(cd).length){const id='cdn_cfg';h+=`<button class="json-toggle" onclick="document.getElementById('${id}').classList.toggle('open');this.textContent=document.getElementById('${id}').classList.contains('open')?'Hide CDN Config':'Show CDN Config'">&#128196; Show CDN Configuration</button><div class="json-content" id="${id}"><pre><code>${hl(JSON.stringify(cd,null,2))}</code></pre></div>`;}
const dg=c.deployment_guide||{};
if(dg.deployment_steps){h+=`<h4>Deployment Guide</h4><ul>`;dg.deployment_steps.forEach(s=>{h+=`<li>${s}</li>`;});h+=`</ul>`;}
h+=`</div>`;return h;}

function renderSnt(s){
let h=`<div class="card"><h3 class="section-click" onclick="openDetailValue('Sentinel Brief',window._rawB.output_5_sentinel_brief||{})" title="Click for full raw data">&#128737; Post-Publish Sentinel Brief <span class="cb-hint">(click for full detail)</span></h3>`;
const tc=s.tracking_configuration||{};
if(tc.monitoring_targets){h+=`<h4>Monitoring Targets</h4><table><tr><th>Engine</th><th>Frequency</th><th>Queries</th><th>Metrics</th></tr>`;Object.entries(tc.monitoring_targets).forEach(([k,v])=>{h+=`<tr><td>${k.replace(/_/g,' ')}</td><td>${v.check_frequency||''}</td><td>${(v.queries_to_monitor||[]).length}</td><td>${(v.metrics||[]).join(', ')}</td></tr>`;});h+=`</table>`;}
const at=s.alert_system||{};
if(at.alert_types){h+=`<h4>Alert Configuration (${at.alert_types.length})</h4><table><tr><th>Alert</th><th>Trigger</th><th>Severity</th><th>Notification</th><th>Response</th></tr>`;at.alert_types.forEach(a=>{const sv=a.severity||'';const rw=sv==='CRITICAL'||sv==='HIGH'?' class="issue"':'';h+=`<tr${rw}><td><strong>${a.alert||''}</strong></td><td style="font-size:.8rem">${a.trigger||''}</td><td><span class="tag ${sv==='CRITICAL'?'cr':sv==='HIGH'?'hi':sv==='POSITIVE'?'lo':'md'}">${sv}</span></td><td>${a.notification||''}</td><td style="font-size:.8rem">${a.response_protocol||''}</td></tr>`;});h+=`</table>`;}
const ib=s.indexing_status||{};
if(ib.indexing_checks){h+=`<h4>Indexing Status</h4><table><tr><th>Check</th><th>Status</th></tr>`;Object.entries(ib.indexing_checks).forEach(([k,v])=>{h+=`<tr${v===false?' class="issue"':''}><td>${k.replace(/_/g,' ')}</td><td><span class="tag ${v===true||v==='PASS'?'lo':v===false?'cr':'md'}">${v}</span></td></tr>`;});h+=`</table>`;}
const rb=s.refresh_brief||{};
if(rb.refresh_brief&&rb.refresh_brief.length){h+=`<h4>Content Refresh Brief (${rb.refresh_brief.length} items)</h4><table><tr><th>Section</th><th>Action</th><th>Priority</th><th>Effort</th></tr>`;rb.refresh_brief.forEach(r=>{const pv=r.priority||'';const rw=pv==='CRITICAL'||pv==='HIGH'?' class="issue"':'';h+=`<tr${rw}><td>${r.section||''}</td><td>${r.action||''}</td><td><span class="tag ${pv==='CRITICAL'?'cr':pv==='HIGH'?'hi':'md'}">${pv}</span></td><td>${r.estimated_effort||''}</td></tr>`;});h+=`</table>`;}
const rg=s.rollback_guards||{};
if(rg.auto_rollback_triggers){h+=`<h4>Rollback Guardrails</h4><table><tr><th>Trigger</th><th>Condition</th><th>Action</th></tr>`;rg.auto_rollback_triggers.forEach(r=>{h+=`<tr><td>${r.trigger||''}</td><td style="font-size:.8rem">${r.condition||''}</td><td style="font-size:.8rem">${r.action||''}</td></tr>`;});h+=`</table>`;}
h+=`</div>`;return h;}

function isIssue(v){
if(typeof v==='boolean')return v===false;
if(typeof v==='number')return false;
if(typeof v!=='string')return false;
const s=v.trim();const u=s.toUpperCase();
if(!s)return false;
if(/(NOT_?CONFIGURED|NOT_?SET|NO_?DATA|NO_?TEXT|NO_?URL|NO_?CONTENT|FAILED|MISSING|INCORRECT|INVALID|NEEDS_?WORK|BLOCKED|BROKEN|UNAVAILABLE|TIMED_?OUT|NOT_?DETECTED|REQUIRES_?JS|NOT_?FOUND|UNSAFE|PROBLEM|STOPPED)/.test(u))return true;
if(s.length>40)return false;
return /^(ERROR|HIGH|CRITICAL|POOR|NO|FALSE|BAD|ISSUE|WARNING|VERIFY|ATTENTION|REQUIRED)$/.test(u);
}
function renderModule(mk,mr){
if(!mr||typeof mr!=='object')return`<div class="card"><h3>${mk}: ${MN[mk]||''}</h3><p style="color:var(--txt3)">No data returned for this module.</p></div>`;
if(mr.error)return`<div class="card"><h3>${mk}: ${MN[mk]||''}</h3><p style="background:var(--issue-fill);color:var(--issue-ink);font-weight:700;padding:10px 14px;border-radius:8px">Error: ${esc(mr.error)}</p></div>`;
let h=`<div class="card mod-card" id="mc_${mk}">
<div class="mod-head" onclick="toggleMod('${mk}')" title="Click to collapse / expand this module">
<span class="mnum">${mk}</span><span class="mname">${MN[mk]||''}</span><span class="mcaret">&#9660;</span>
</div>
<div class="mod-body">`;
try{
const SKIPKEYS=['module','module_name','recommendations','implementation_steps','where_to_add','detailed_analysis','live_verified_statistics','competitive_benchmarking','score_benchmarks','recommendation_playbook'];
const pretty=k=>esc(String(k).replace(/_/g,' '));
function cell(val,kk){
if(val==null)return'&mdash;';
if(typeof val==='object')return rv(val,kk);
const s=String(val);
return isIssue(val)?'<span class="issue">'+esc(s)+'</span>':esc(s);
}
const statKeys=Object.keys(mr).filter(k=>!SKIPKEYS.includes(k)&&typeof mr[k]==='number'&&/score|count|total|ratio|percentage|probability|rate|density|strength|readiness|coverage|freshness|depth|breadth|size|elements|words|minutes|risk|penalty|estimate|frequency|number|priority|index|percent|health|quality/i.test(k));
const statShown=statKeys.slice(0,10);
if(statShown.length){
h+='<div class="sg">';
statShown.forEach(k=>{
const v=mr[k];
const pct=/ratio|percentage|probability|score|rate|density|strength|readiness|coverage|freshness|depth|breadth|penalty|index|percent|health|quality/i.test(k);
let disp=(pct&&v<=1.5)?(Math.round(v*100)+'%'):String(v);
const neg=/broken|error|issue|missing|invalid|critical|high_prio|problem|risk|fail|penalty/i.test(k);
let cls;
if(pct){cls=v>=0.7?'g':v>=0.4?'y':'r';}
else if(neg){cls=v>0?'r':'g';}
else{cls=v===0?'y':'b';}
h+=`<div class="sb ${cls} clickable-block" onclick="openDetail(event,null,'${mk}','key',${JSON.stringify(k)})" title="Click for full detail"><div class="v">${esc(disp)}</div><div class="l">${pretty(k)}</div></div>`;
});
h+='</div>';
}
/* ===========================  ANALYSIS FIRST  =========================== */
h+='<div class="mblock" style="border-color:rgba(124,92,252,.45);background:linear-gradient(135deg,rgba(124,92,252,.07),rgba(34,211,238,.04))"><div class="mh">&#128270; Full Analysis <span class="cb-hint">all findings for this module</span></div>';
if(mr.score_benchmarks&&Array.isArray(mr.score_benchmarks)&&mr.score_benchmarks.length){
h+='<div class="mblock cyan"><div class="mh">&#127942; Score Benchmarks <span class="cb-hint">what to aim for</span></div>';
h+='<table class="tbl-click"><tr><th>Score</th><th>Your Value</th><th>Target</th><th>Status</th><th>What It Means For Rankings / AI Overview / AI Citations</th></tr>';
mr.score_benchmarks.slice(0,12).forEach(b=>{
const sc=b.scale==='0-100'?esc(String(b.value)):((b.value||0)<=1.5?Math.round((b.value||0)*100)+'%':esc(String(b.value)));
const lvl=b.level||'unknown';
const lc=lvl==='excellent'?'lo':lvl==='good'?'md':lvl==='needs_work'?'hi':'cr';
const lt=lvl==='excellent'?'EXCELLENT':lvl==='good'?'GOOD':lvl==='needs_work'?'NEEDS WORK':'FAIL';
const tg=b.scale==='0-100'?(b.target!==undefined?b.target+'%':'N/A'):((b.target||0)<=1.5?Math.round((b.target||0)*100)+'%':'N/A');
h+='<tr class="dm-click" data-dm="'+dmRef(b,pretty(b.key))+'"><td><strong>'+pretty(b.key)+'</strong></td><td><strong class="'+(lvl==='excellent'?'ok':lvl==='good'?'num':lvl==='needs_work'?'no':'no')+'">'+sc+'</strong></td><td>'+tg+'</td><td><span class="tag '+lc+'">'+lt+'</span></td><td style="font-size:.78rem">R: '+esc(b.rankings||'')+'<br>A: '+esc(b.ai_overview||'')+'<br>C: '+esc(b.ai_citation||'')+'</td></tr>';
});
h+='</table><p style="font-size:.72rem;color:var(--txt3);margin-top:6px">Benchmarks are standard industry guidance (heuristic, unverified) - not measured ranking guarantees. Click any row for full detail.</p></div>';
}
if(mr.detailed_analysis&&typeof mr.detailed_analysis==='object'){
h+='<div class="acc"><button class="accb open" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">Detailed Analysis <span class="accarrow">&#9660;</span></button><div class="accp open">';
Object.entries(mr.detailed_analysis).forEach(([k,v])=>{
if(k==='score_benchmarks'||k==='live_verified_statistics')return;
h+='<div class="acc"><button class="accb" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">'+pretty(k)+' <span class="accarrow">&#9660;</span></button><div class="accp">'+rv(v,k)+'</div></div>';
});
h+='</div></div>';
}
if(mr.live_verified_statistics&&typeof mr.live_verified_statistics==='object'){
const lvs=mr.live_verified_statistics;
if(lvs.total_statistics){
h+='<div class="acc"><button class="accb open" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">Live Verified Statistics ('+lvs.total_statistics+') <span class="accarrow">&#9660;</span></button><div class="accp open"><table class="tbl-click"><tr><th style="width:8px">#</th><th>Statistic</th><th>Source</th></tr>';
(lvs.statistics||[]).forEach((st,i)=>{
const src=st.source_url||'';
h+='<tr onclick="openDetail(event,null,\''+mk+'\',\'obj\',\'live_verified_statistics\')" title="Click for full detail"><td>'+(i+1)+'</td><td style="font-size:.8rem">'+esc(st.stat||'')+'</td><td style="font-size:.72rem;word-break:break-all">'+(src?'<a href="'+esc(src)+'" target="_blank" rel="noopener" onclick="event.stopPropagation()">'+esc(st.source_title||src.slice(0,60))+'</a>':'&mdash;')+'</td></tr>';
});
h+='</table></div></div>';
}
}
if(mr.competitive_benchmarking&&typeof mr.competitive_benchmarking==='object'){
h+='<div class="acc"><button class="accb open" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">Competitive Benchmarking <span class="accarrow">&#9660;</span></button><div class="accp open">';
h+='<p style="font-size:.78rem;color:var(--txt3);margin-bottom:8px">'+esc(mr.competitive_benchmarking.methodology||'')+'</p>';
h+='<div class="sg">';
if(mr.competitive_benchmarking.competitors_analyzed!==undefined)h+='<div class="sb b clickable-block" onclick="openDetail(event,null,\''+mk+'\',\'obj\',\'competitive_benchmarking\')" title="Click for full detail"><div class="v">'+mr.competitive_benchmarking.competitors_analyzed+'</div><div class="l">Competitors Analyzed</div></div>';
const ccb=mr.competitive_benchmarking.competitor_content_benchmarks||{};
if(ccb.average_word_count!==undefined)h+='<div class="sb"><div class="v">'+ccb.average_word_count+'</div><div class="l">Competitor Avg Words</div></div>';
const yvc=mr.competitive_benchmarking.your_content_vs_competitors||{};
if(yvc.word_count_delta_percent!==undefined&&yvc.word_count_delta_percent!==null)h+='<div class="sb '+(yvc.word_count_delta_percent>=0?'g':'r')+'"><div class="v">'+(yvc.word_count_delta_percent>0?'+':'')+yvc.word_count_delta_percent+'%</div><div class="l">Word Count Delta vs Avg</div></div>';
h+='</div>';
h+='<div class="acc"><button class="accb" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">Full Benchmarking Data <span class="accarrow">&#9660;</span></button><div class="accp">'+rv(mr.competitive_benchmarking,'competitive_benchmarking')+'</div></div>';
h+='</div></div>';
}
Object.keys(mr).forEach(k=>{
if(SKIPKEYS.includes(k)||statShown.includes(k))return;
h+='<div class="mblock clickable-block" onclick="openDetail(event,null,\''+mk+'\',\'key\',\''+k+'\')" title="Click for full detail"><div class="mh">'+pretty(k)+' <span class="cb-hint">(click for full detail)</span></div>'+rv(mr[k],k)+'</div>';
});
h+='</div>';
/* ===========================  RECOMMENDATIONS AFTER ANALYSIS  =========================== */
if(mr.recommendation_playbook&&typeof mr.recommendation_playbook==='object'){
const pb=mr.recommendation_playbook;
h+='<div class="mblock" style="border-color:rgba(52,211,153,.5);background:linear-gradient(135deg,rgba(52,211,153,.06),rgba(251,191,36,.04))"><div class="mh">&#9889; Recommendations &amp; Action Plan <span class="cb-hint">after analysis above</span></div>';
h+='<div class="acc"><button class="accb open" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">What To Do <span class="accarrow">&#9660;</span></button><div class="accp open"><ol class="steps">';
(pb.what_to_do||[]).forEach(w=>{h+='<li>'+esc(String(w))+'</li>';});
h+='</ol></div></div>';
h+='<div class="acc"><button class="accb" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">When To Do It <span class="accarrow">&#9660;</span></button><div class="accp"><ul class="where">';
(pb.when_to_do||[]).forEach(w=>{h+='<li>'+esc(String(w))+'</li>';});
h+='</ul></div></div>';
h+='<div class="acc"><button class="accb" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">Tools To Use <span class="accarrow">&#9660;</span></button><div class="accp"><table class="tbl-click"><tr><th>Tool</th><th>How To Use It</th></tr>';
(pb.tools_to_use||[]).forEach(t=>{
const rid=dmRef(t,'tool');
h+='<tr class="dm-click" data-dm="'+rid+'"><td><strong>'+esc(t.tool||'')+'</strong></td><td style="font-size:.82rem">'+esc(t.use||'')+'</td></tr>';
});
h+='</table></div></div>';
const ab=pb.ab_test_plan||{};
if(Object.keys(ab).length){
h+='<div class="acc"><button class="accb" onclick="this.classList.toggle(\'open\');this.nextElementSibling.classList.toggle(\'open\')">A/B Test Plan - How To Verify It Works <span class="accarrow">&#9660;</span></button><div class="accp">';
h+='<table class="kv2 tbl-click">';
[['Hypothesis',ab.hypothesis],['Variant A',ab.variant_a],['Variant B',ab.variant_b],['Metrics',(ab.metrics||[]).join(', ')],['Duration',(ab.duration_days||'')+' days'],['How To Judge',ab.check]].forEach(([k2,v2])=>{
const rid=dmRef(ab,k2);
h+='<tr class="dm-click" data-dm="'+rid+'" data-dml="'+esc('A/B test > '+k2)+'"><th>'+esc(k2)+'</th><td>'+esc(String(v2||''))+'</td></tr>';
});
h+='</table></div></div>';
}
h+='</div>';
} else {
if(mr.recommendations&&mr.recommendations.length){
h+='<div class="mblock"><div class="mh">&#9889; Recommendations</div>';
h+='<table class="tbl-click"><tr><th style="width:120px">Priority</th><th>Action</th><th>Detail</th></tr>';
mr.recommendations.forEach(r=>{
const p=r.priority||'MEDIUM';
const pc=p==='CRITICAL'?'cr':p==='HIGH'?'hi':p==='LOW'?'lo':'md';
const rw=p==='CRITICAL'||p==='HIGH'?' class="issue"':'';
h+='<tr'+rw+'><td><span class="tag '+pc+'">'+esc(p)+'</span></td><td><strong>'+esc(r.action||'')+'</strong></td><td style="font-size:.82rem">'+esc(r.detail||'')+'</td></tr>';
});
h+='</table></div>';
}
if(mr.implementation_steps&&mr.implementation_steps.length){
h+='<div class="mblock green"><div class="mh">&#9989; Implementation Steps</div><ol class="steps">';
mr.implementation_steps.forEach(s=>{h+='<li>'+esc(String(s))+'</li>';});
h+='</ol></div>';
}
if(mr.where_to_add&&mr.where_to_add.length){
h+='<div class="mblock cyan"><div class="mh">&#128205; Where To Add</div><ul class="where">';
mr.where_to_add.forEach(s=>{h+='<li>'+esc(String(s))+'</li>';});
h+='</ul></div>';
}
}
}catch(e){h+='<p style="background:var(--issue-fill);color:var(--issue-ink);padding:12px;border-radius:8px;font-weight:700">Render error: '+esc(e.message)+'</p>';}
h+=`</div></div>`;return h;}
function prettyK(k){return esc(String(k).replace(/_/g,' '));}
window._dmSeq=0;window._dmCache={};
function dmRef(value,label){
const id='dm_'+(++window._dmSeq);
try{window._dmCache[id]=(typeof value==='string')?value:JSON.parse(JSON.stringify(value));}catch(e){window._dmCache[id]=String(value);}
return id;
}
function dmHtml(value,label,extraClass){
const id=dmRef(value,label);
return `<span class="dm-click ${extraClass||''}" data-dm="${id}" data-dml="${esc(label||'')}" title="Click for full detail">${esc(label!=null?label:'')}</span>`;
}
document.addEventListener('click',function(ev){
const t=ev.target.closest('.dm-click');
if(!t)return;
ev.stopPropagation();
const id=t.getAttribute('data-dm');
const lbl=t.getAttribute('data-dml');
let val=window._dmCache[id];
if(val===undefined){if(t.textContent!=='')val=t.textContent;}
openDetailValue(lbl||'Detail',val);
});
function openDetailValue(title,dataVal){
const body=document.createElement('div');
body.className='detail-modal';
body.id='detailModal';
body.innerHTML='<div class="dm-box"><button class="dm-close" onclick="document.getElementById(\'detailModal\').remove()">&#10005; Close</button><div class="dm-title">'+title+'</div><div>'+rv(dataVal,'detail')+'</div><div style="margin-top:14px"><button class="btn" style="width:auto;padding:8px 16px;font-size:.82rem;background:var(--txt);color:var(--bg)" onclick="copyText(window._detailJson)">Copy JSON</button></div></div>';
window._detailJson=JSON.stringify(dataVal);
body.onclick=e=>{if(e.target===body)body.remove();};
document.body.appendChild(body);
}
function rv(v,k){
if(v==null)return'<span class="dash">&mdash;</span>';
if(typeof v==='boolean')return v?'<span class="ok">&#10003; Yes</span>':'<span class="no">&#10007; No</span>';
if(typeof v==='number')return'<span class="num">'+esc(String(v))+'</span>';
if(typeof v==='string')return isIssue(v)?'<span class="issue">'+esc(v)+'</span>':'<span class="str">'+esc(v)+'</span>';
if(Array.isArray(v)){
if(v.length===0)return'<span class="dash">&mdash;</span>';
if(typeof v[0]==='object'&&v[0]!==null){
let ks=[];try{ks=[...new Set(v.flatMap(i=>Object.keys(i)))];}catch(e){ks=Object.keys(v[0]||{});}
if(ks.length){
let t='<div style="overflow-x:auto"><table class="tbl-click">';ks.forEach(kk=>{t+='<th>'+prettyK(kk)+'</th>';});t+='</tr>';
v.slice(0,25).forEach((item,idx)=>{
const rid=dmRef(item,k+' item '+(idx+1));
let rowIss=false;const c=ks.map(kk=>{let val=item[kk];if(!rowIss&&isIssue(val))rowIss=true;return '<td style="font-size:.8rem">'+((typeof val==='object'&&val!==null)?rv(val,kk):cellGlobal(val,kk))+'</td>';}).join('');
t+='<tr class="dm-click" data-dm="'+rid+'" data-dml="'+esc(k)+' item '+(idx+1)+'" title="Click for full detail"'+(rowIss?' data-iss="1"':'')+'>'+c+'</tr>';
});
if(v.length>25)t+='<tr><td colspan="'+ks.length+'" class="more">+'+(v.length-25)+' more</td></tr>';
return t+'</table></div>';
}
}
const chipIds=v.map(i=>dmRef(i,k));
return'<div class="chips">'+v.map((i,idx)=>'<span class="chip dm-click" data-dm="'+chipIds[idx]+'" data-dml="'+esc(k)+'" title="Click for full detail">'+esc(String(i))+'</span>').join('')+'</div>';
}
if(typeof v==='object'){
const entries=Object.entries(v);
if(!entries.length)return'<span class="dash">&mdash;</span>';
if(entries.some(([,val])=>val&&typeof val==='object')){
let s='<div class="subs">';
entries.forEach(([kk,val])=>{
const rid=dmRef({[kk]:val},k+' > '+kk);
s+='<div class="sub dm-click" data-dm="'+rid+'" data-dml="'+esc(k+' > '+kk)+'" title="Click for full detail"><div class="subh">'+prettyK(kk)+'</div><div class="subb">'+rv(val,kk)+'</div></div>';
});
return s+'</div>';
}
let t='<table class="kv2 tbl-click">';
entries.forEach(([kk,val])=>{
const rid=dmRef({[kk]:val},k+' > '+kk);
let rowIss=isIssue(val);
t+='<tr class="dm-click" data-dm="'+rid+'" data-dml="'+esc(k+' > '+kk)+'" title="Click for full detail"'+(rowIss?' data-iss="1"':'')+'><th>'+prettyK(kk)+'</th><td>'+rv(val,kk)+'</td></tr>';
});
return t+'</table>';
}
return esc(String(v));
}
function cellGlobal(val,kk){
if(val==null)return'&mdash;';
if(typeof val==='object')return rv(val,kk);
const s=String(val);
return isIssue(val)?'<span class="issue">'+esc(s)+'</span>':esc(s);
}
function toggleMod(mk){const c=document.getElementById('mc_'+mk);if(c)c.classList.toggle('closed');}
function openDetail(ev,el,mk,type,key){
if(ev)ev.stopPropagation();
if(ev&&ev.target&&ev.target.closest&&ev.target.closest('.dm-click'))return;
const mr=(window._rawMr||{})[mk]||{};
let title=mk+': '+(MN[mk]||'');
let dataVal;
if(type==='key'&&key!==undefined){dataVal=mr[key];title+=' &rarr; '+prettyK(key);}
else if(type==='obj'&&key!==undefined){dataVal=mr[key];title+=' &rarr; '+prettyK(key);}
else dataVal=mr;
const body=document.createElement('div');
body.className='detail-modal';
body.id='detailModal';
body.innerHTML='<div class="dm-box"><button class="dm-close" onclick="document.getElementById(\'detailModal\').remove()">&#10005; Close</button><div class="dm-title">'+title+'</div><div>'+rv(dataVal,'detail')+'</div><div style="margin-top:14px"><button class="btn" style="width:auto;padding:8px 16px;font-size:.82rem;background:var(--txt);color:var(--bg)" onclick="copyText(window._detailJson)">Copy JSON</button></div></div>';
window._detailJson=JSON.stringify(dataVal);
body.onclick=e=>{if(e.target===body)body.remove();};
document.body.appendChild(body);
}

function hl(j){return j.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"([^"]+)"(?=\s*:)/g,'<span class="jk">"$1"</span>').replace(/"([^"]*)"/g,'<span class="js">"$1"</span>').replace(/\b(-?\d+\.?\d*)\b/g,'<span class="jn">$1</span>').replace(/\b(true|false|null)\b/g,'<span class="jb">$1</span>');}
</script>
</body>
</html>"""
