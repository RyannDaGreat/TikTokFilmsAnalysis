#!/usr/bin/env python3
"""
Command: renders dataset/catalog.json into a single self-contained, sortable,
drill-down HTML catalog (report/index.html) with adjustable revenue assumptions.
"""
import json, html

cat = json.load(open("dataset/catalog.json"))
accounts = cat["accounts"]
assumptions = cat["assumptions"]


def slim(a):
    """Query. Reduces one account record to what the browser needs (drops full video list, keeps top episodes + timeseries)."""
    vids = sorted(a.get("videos") or [], key=lambda v: v.get("views") or 0, reverse=True)
    top = [{
        "url": v.get("url"), "caption": (v.get("caption") or "")[:140],
        "views": v.get("views") or 0, "likes": v.get("likes") or 0,
        "date": v.get("upload_date"), "thumb": v.get("thumbnail"),
        "dur": v.get("duration"),
    } for v in vids[:12]]
    return {
        "username": a["username"], "display_name": a.get("display_name") or a["username"],
        "avatar": a.get("avatar"), "bio": a.get("bio"), "profile_url": a.get("profile_url"),
        "followers": a.get("followers") or 0, "likes_total": a.get("likes_total") or 0,
        "verified": a.get("verified"),
        "genres": a.get("genres") or [], "languages": a.get("languages") or [],
        "why_notable": a.get("why_notable"),
        "entity_type": a.get("entity_type"), "parent_company": a.get("parent_company"),
        "ownership": a.get("ownership"), "stock_ticker": a.get("stock_ticker"),
        "funding": a.get("funding"), "country_hq": a.get("country_hq"),
        "founded_year": a.get("founded_year"), "team_size_est": a.get("team_size_est"),
        "num_creators_est": a.get("num_creators_est"),
        "is_ai_generated": a.get("is_ai_generated"), "production_model": a.get("production_model"),
        "revenue_model": a.get("revenue_model"), "monetization_notes": a.get("monetization_notes"),
        "notable_series": a.get("notable_series") or [],
        "research_summary": a.get("research_summary"), "research_confidence": a.get("research_confidence"),
        "research_links": a.get("research_links") or {}, "research_sources": a.get("research_sources") or [],
        "videos_public_count": a.get("videos_public_count") or 0,
        "total_views": a.get("total_views") or 0, "total_likes": a.get("total_likes") or 0,
        "total_comments": a.get("total_comments") or 0, "total_shares": a.get("total_shares") or 0,
        "avg_views_per_video": a.get("avg_views_per_video") or 0,
        "qualifying_views": sum((v.get("views") or 0) for v in (a.get("videos") or []) if (v.get("duration") or 0) >= 60),
        "est_payout_total": a.get("est_tiktok_payout_total_usd") or 0,
        "est_per_episode": a.get("est_payout_per_episode_usd") or 0,
        "tiktok_is_funnel": a.get("tiktok_is_funnel"),
        "timeseries": a.get("revenue_timeseries") or [],
        "top_episodes": top,
        "scraped": a.get("scraped"),
    }


data = [slim(a) for a in accounts]
data_json = json.dumps(data, ensure_ascii=False)

# Aggregate stats
tot_views = sum(d["total_views"] for d in data)
tot_followers = sum(d["followers"] for d in data)
tot_payout = sum(d["est_payout_total"] for d in data)
n_ai = sum(1 for d in data if d["is_ai_generated"] == "yes")
n_company = sum(1 for d in data if d["entity_type"] in ("company", "studio", "platform_app", "broadcaster"))
n_public = sum(1 for d in data if d["ownership"] == "public" or d["stock_ticker"])

HTML = """<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Vertical Drama 200 — TikTok Short-Form Drama Catalog</title>
<script src="https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.35.2/plotly.min.js"></script>
<style>
:root{
  --bg:#0f1115; --panel:#171a21; --panel2:#1e222b; --ink:#e8eaed; --muted:#9aa3b2;
  --line:#2a2f3a; --accent:#ff3b6b; --accent2:#41d0c5; --good:#43c478; --warn:#e0b341;
  --pad:16px; --radius:12px; --maxw:96vw;
}
[data-theme=light]{--bg:#f7f8fa;--panel:#fff;--panel2:#f0f2f5;--ink:#1a1d23;--muted:#5a6472;--line:#e2e6ec;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent2);text-decoration:none}a:hover{text-decoration:underline}
header{padding:28px var(--pad) 10px;max-width:var(--maxw);margin:0 auto}
h1{margin:0 0 4px;font-size:30px;letter-spacing:-.5px}
h2{font-size:20px;border-bottom:1px solid var(--line);padding-bottom:6px;margin-top:8px}
.sub{color:var(--muted);font-size:15px}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 var(--pad) 60px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:14px}
.card .n{font-size:24px;font-weight:700}.card .l{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.5px}
details{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);margin:14px 0;padding:6px 14px}
summary{cursor:pointer;font-size:18px;font-weight:600;padding:8px 0}
.toolbar{position:sticky;top:0;z-index:20;background:var(--bg);padding:10px 0;display:flex;gap:10px;flex-wrap:wrap;align-items:center;border-bottom:1px solid var(--line)}
input,select{background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:7px 10px;font-size:13px}
.chip{background:var(--panel2);border:1px solid var(--line);border-radius:20px;padding:3px 9px;font-size:11px;color:var(--muted);display:inline-block;margin:1px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{position:sticky;top:52px;background:var(--panel2);text-align:left;padding:9px 8px;cursor:pointer;white-space:nowrap;border-bottom:2px solid var(--line);font-size:12px;user-select:none}
th:hover{color:var(--accent)}
td{padding:8px;border-bottom:1px solid var(--line);vertical-align:middle}
tr.row:hover{background:var(--panel)}
.av{position:relative;width:34px;height:34px;border-radius:50%;overflow:hidden;flex:0 0 auto;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:13px}
.av img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.acct{display:flex;align-items:center;gap:9px}.acct b{font-size:13px}.acct .h{color:var(--muted);font-size:11px}
.num{text-align:right;font-variant-numeric:tabular-nums}
.badge{font-size:11px;padding:2px 7px;border-radius:6px;font-weight:600}
.b-ai{background:rgba(255,59,107,.16);color:#ff7a9c}.b-human{background:rgba(67,196,120,.14);color:var(--good)}
.b-pub{background:rgba(224,179,65,.16);color:var(--warn)}
.et{font-size:11px;color:var(--muted)}
.detail{background:var(--panel2);border-radius:10px;padding:16px;margin:6px 0}
.detail .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.kv{font-size:12px}.kv .k{color:var(--muted);text-transform:uppercase;font-size:10px;letter-spacing:.5px}
.film{display:flex;gap:8px;overflow-x:auto;padding:8px 0}
.film a{flex:0 0 auto;width:120px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:7px;color:var(--ink)}
.film a:hover{border-color:var(--accent)}
.film .ph{width:106px;height:64px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:11px;color:#fff;font-weight:700;overflow:hidden;position:relative}
.film .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.film .vv{font-size:12px;font-weight:700;margin-top:4px}
.film .cap{font-size:10px;color:var(--muted);line-height:1.25;max-height:38px;overflow:hidden;margin-top:2px}
.muted{color:var(--muted)}.mono{font-variant-numeric:tabular-nums}
.tsbar{height:260px}
button.theme{margin-left:auto;background:var(--panel2);border:1px solid var(--line);color:var(--ink);border-radius:8px;padding:7px 12px;cursor:pointer}
.note{color:var(--muted);font-size:12px;margin:4px 0}
.flag{font-size:15px}
</style></head>
<body>
<header>
<h1>The Vertical Drama 200 🎬</h1>
<div class="sub">A scraped + researched catalog of the top ~200 short-form vertical-drama TikTok accounts — creators, companies, episode stats, and per-episode revenue estimates. Built __DATE__.</div>
</header>
<div class="wrap">

<div class="cards">
<div class="card"><div class="n">__N__</div><div class="l">Accounts</div></div>
<div class="card"><div class="n">__FOLL__</div><div class="l">Total followers</div></div>
<div class="card"><div class="n">__VIEWS__</div><div class="l">Total episode views</div></div>
<div class="card"><div class="n">$__PAYOUT__</div><div class="l">Est. TikTok payout*</div></div>
<div class="card"><div class="n">__AI__</div><div class="l">Fully AI-generated</div></div>
<div class="card"><div class="n">__PUB__</div><div class="l">Public-listed parent</div></div>
</div>

<details open><summary>About this catalog &amp; how to read it</summary>
<p class="sub">Each row is one TikTok account. Columns mix three data sources: <b>scraped</b> profile + per-episode stats (followers, views, likes), <b>researched</b> business intel (who owns it, public/private, parent company, revenue model — gathered by a swarm of research agents), and <b>computed</b> revenue estimates.</p>
<p class="note">* <b>Revenue model.</b> TikTok Creator Rewards pays roughly $0.40–$1.00 per 1,000 qualified views (videos &gt; 60s only). We estimate direct TikTok payout = qualified_views × RPM. <b>Use the RPM slider below to adjust.</b> For <b>platform apps &amp; broadcasters</b> (marked “funnel”), TikTok is a marketing channel — their real money is app in-app-purchases / subscriptions (see each row's monetization notes), so the TikTok-payout figure is <i>not</i> their business revenue and is shown greyed.</p>
<div style="margin:10px 0">
  <b>Creator Rewards RPM:</b> $<span id="rpmv">__RPM__</span> / 1,000 qualified views
  <input id="rpm" type="range" min="0.1" max="2" step="0.05" value="__RPM__" style="width:280px;vertical-align:middle">
  <span class="note">(industry range ≈ $0.40–$1.00)</span>
</div>
<details><summary style="font-size:14px">Glossary</summary>
<div class="grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px;font-size:12px">
<div><b>Vertical / short-form drama</b> — serialized 9:16 videos, ~1–3 min "episodes", usually with cliffhangers.</div>
<div><b>Platform app</b> — a standalone drama app (ReelShort, DramaBox…) using TikTok as an install funnel; revenue = in-app coin/subscription purchases.</div>
<div><b>Funnel account</b> — TikTok account whose purpose is to drive app installs, not earn TikTok payouts.</div>
<div><b>Creator Rewards</b> — TikTok's payout program for &gt;1-min videos (~$0.40–$1.00 / 1k qualified views).</div>
<div><b>Network sub-account</b> — one of many themed accounts run by a single studio/operator (e.g. the anonymous "909works" AI-anime network).</div>
<div><b>Mix / playlist</b> — TikTok's series grouping; how most of these accounts organize episodes.</div>
</div></details>
</details>

<details open><summary>Charts</summary>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px">
<div id="c_rev" class="tsbar"></div>
<div id="c_scatter" class="tsbar"></div>
<div id="c_entity" class="tsbar"></div>
<div id="c_country" class="tsbar"></div>
</div>
</details>

<details open><summary>The catalog — sortable, click any row to expand</summary>
<div class="toolbar">
  <input id="q" placeholder="Search name, company, country, genre…" style="min-width:260px">
  <select id="f_entity"><option value="">All types</option></select>
  <select id="f_owner"><option value="">All ownership</option></select>
  <select id="f_ai"><option value="">AI &amp; human</option><option value="yes">AI only</option><option value="no">Human only</option></select>
  <button class="theme" onclick="toggleTheme()">◐ theme</button>
</div>
<table id="tbl"><thead><tr>
<th data-k="rank">#</th>
<th data-k="display_name">Account</th>
<th data-k="followers" class="num">Followers</th>
<th data-k="videos_public_count" class="num">Eps</th>
<th data-k="total_views" class="num">Total views</th>
<th data-k="avg_views_per_video" class="num">Avg/ep</th>
<th data-k="est_payout_total" class="num">Est $ total*</th>
<th data-k="est_per_episode" class="num">Est $/ep*</th>
<th data-k="entity_type">Type</th>
<th data-k="ownership">Ownership</th>
<th data-k="parent_company">Parent / company</th>
<th data-k="stock_ticker">Ticker</th>
<th data-k="country_hq">Country</th>
<th data-k="founded_year" class="num">Founded</th>
<th data-k="is_ai_generated">AI?</th>
<th data-k="revenue_model">Revenue model</th>
<th data-k="research_confidence">Conf.</th>
</tr></thead><tbody id="tb"></tbody></table>
</details>

<details><summary>Methodology &amp; caveats</summary>
<p class="sub">Accounts were discovered by 10 parallel research agents sweeping the short-form-drama landscape (AI-anime, platform apps, live-action micro-drama, trope genres, ES/PT &amp; Asian markets, studio networks, megastars), deduplicated to the top 200 by follower count + cross-source frequency. Episode stats were scraped with a no-browser pipeline (ttwid cookie + playlist/mix API + yt-dlp discovery). Business intel came from a 20-agent batch swarm (web + filings + app stores). Follower/view counts are point-in-time. Some platform sub-accounts have IP-blocked feeds and show 0 scraped episodes — their business data is still shown. Revenue figures are transparent estimates, not reported earnings; adjust the RPM to taste.</p>
<p class="note" id="cov"></p>
</details>

</div>
<script>
const DATA = __DATA__;
let RPM = __RPM__;
const fmt = n => n>=1e9?(n/1e9).toFixed(1)+'B':n>=1e6?(n/1e6).toFixed(1)+'M':n>=1e3?(n/1e3).toFixed(1)+'K':(''+Math.round(n));
const usd = n => n>=1e6?'$'+(n/1e6).toFixed(2)+'M':n>=1e3?'$'+(n/1e3).toFixed(1)+'K':'$'+Math.round(n);
const esc = s => (s==null?'':(''+s)).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const FLAG={ "United States":"🇺🇸","China":"🇨🇳","Singapore":"🇸🇬","Japan":"🇯🇵","Korea":"🇰🇷","South Korea":"🇰🇷","Brazil":"🇧🇷","Vietnam":"🇻🇳","Indonesia":"🇮🇩","Thailand":"🇹🇭","Philippines":"🇵🇭","Malaysia":"🇲🇾","Canada":"🇨🇦","United Kingdom":"🇬🇧","Turkey":"🇹🇷","Spain":"🇪🇸","Germany":"🇩🇪","Mexico":"🇲🇽","Chile":"🇨🇱","Colombia":"🇨🇴","Nigeria":"🇳🇬","Ukraine":"🇺🇦","France":"🇫🇷","Hong Kong":"🇭🇰" };
const flag = c => { if(!c) return ''; for(const k in FLAG){ if((''+c).includes(k)) return FLAG[k]; } return ''; };
function hue(s){let h=0;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))%360;return h;}
function avatar(d){
  const init=esc((d.display_name||d.username||'?').replace(/[^A-Za-z0-9]/g,' ').trim().split(/\s+/).map(w=>w[0]).slice(0,2).join('').toUpperCase()||d.username[0].toUpperCase());
  const bg=`hsl(${hue(d.username)},55%,42%)`;
  const img=d.avatar?`<img loading="lazy" src="${esc(d.avatar)}" onerror="this.remove()">`:'';
  return `<div class="av" style="background:${bg}"><span>${init}</span>${img}</div>`;
}

function payout(d){ // recompute with current RPM
  return d.qualifying_views * RPM / 1000;
}
function perEp(d){ return d.videos_public_count? payout(d)/d.videos_public_count : 0; }

let sortK='followers', sortDir=-1, expanded=null;
const tb=document.getElementById('tb');

function pass(d){
  const q=document.getElementById('q').value.toLowerCase();
  const fe=document.getElementById('f_entity').value, fo=document.getElementById('f_owner').value, fa=document.getElementById('f_ai').value;
  if(fe && d.entity_type!==fe) return false;
  if(fo && d.ownership!==fo) return false;
  if(fa && d.is_ai_generated!==fa) return false;
  if(q){ const blob=(d.display_name+' '+d.username+' '+(d.parent_company||'')+' '+(d.country_hq||'')+' '+(d.genres||[]).join(' ')+' '+(d.revenue_model||'')).toLowerCase(); if(!blob.includes(q)) return false; }
  return true;
}
function val(d,k){ if(k==='est_payout_total')return payout(d); if(k==='est_per_episode')return perEp(d); return d[k]; }

function render(){
  let rows=DATA.filter(pass);
  rows.sort((a,b)=>{ let x=val(a,sortK),y=val(b,sortK); if(typeof x==='string'||typeof y==='string'){x=(x||'').toString().toLowerCase();y=(y||'').toString().toLowerCase();return x<y?-sortDir:x>y?sortDir:0;} return ((x||0)-(y||0))*sortDir; });
  tb.innerHTML='';
  rows.forEach((d,i)=>{
    const tr=document.createElement('tr'); tr.className='row';
    const ai = d.is_ai_generated==='yes'?'<span class="badge b-ai">AI</span>':d.is_ai_generated==='partial'?'<span class="badge b-ai" style="opacity:.7">part</span>':d.is_ai_generated==='no'?'<span class="badge b-human">human</span>':'<span class="muted">?</span>';
    const fun = d.tiktok_is_funnel?' class="num muted" title="funnel — app revenue is primary"':' class="num"';
    tr.innerHTML=`<td class="muted mono">${i+1}</td>
    <td><div class="acct">${avatar(d)}<div><b>${esc(d.display_name)}</b>${d.verified?' ✔':''}<br><span class="h">@${esc(d.username)}</span></div></div></td>
    <td class="num mono">${fmt(d.followers)}</td>
    <td class="num mono">${d.videos_public_count||'<span class=muted>0</span>'}</td>
    <td class="num mono">${fmt(d.total_views)}</td>
    <td class="num mono">${fmt(d.avg_views_per_video)}</td>
    <td${fun}><span class="mono">${usd(payout(d))}</span></td>
    <td${fun}><span class="mono">${usd(perEp(d))}</span></td>
    <td class="et">${esc(d.entity_type||'?')}</td>
    <td class="et">${esc(d.ownership||'?')}${d.ownership==='public'?' <span class="badge b-pub">PUB</span>':''}</td>
    <td class="et">${esc(d.parent_company||'—').slice(0,40)}</td>
    <td class="mono">${d.stock_ticker?esc(d.stock_ticker):'<span class=muted>—</span>'}</td>
    <td><span class="flag">${flag(d.country_hq)}</span> ${esc((d.country_hq||'').split('(')[0].slice(0,16))}</td>
    <td class="num mono">${esc(d.founded_year||'')}</td>
    <td>${ai}</td>
    <td class="et">${esc((d.revenue_model||'').slice(0,28))}</td>
    <td class="et">${esc(d.research_confidence||'')}</td>`;
    tr.onclick=()=>toggle(d,tr);
    tb.appendChild(tr);
  });
  document.getElementById('cov').textContent = `Deep-dive business data present for ${DATA.filter(d=>d.entity_type).length}/${DATA.length} accounts; episode stats scraped for ${DATA.filter(d=>d.scraped).length}/${DATA.length}.`;
}

function toggle(d,tr){
  if(tr.nextSibling && tr.nextSibling.classList && tr.nextSibling.classList.contains('drow')){ tr.nextSibling.remove(); return; }
  document.querySelectorAll('.drow').forEach(x=>x.remove());
  const dr=document.createElement('tr'); dr.className='drow';
  const td=document.createElement('td'); td.colSpan=17;
  const series=(d.notable_series||[]).map(s=>`<li><b>${esc(s.title||'')}</b> — ${esc(s.note||'')}</li>`).join('');
  const links=Object.entries(d.research_links||{}).filter(([k,v])=>v&&typeof v==='string'&&v.startsWith('http')).map(([k,v])=>`<a href="${esc(v)}" target="_blank">${esc(k)}</a>`).join(' · ');
  const film=(d.top_episodes||[]).map(e=>`<a href="${esc(e.url)}" target="_blank" title="${esc(e.caption)}"><div class="ph" style="background:hsl(${hue(e.url||'')},50%,38%)">▶${e.thumb?`<img loading="lazy" src="${esc(e.thumb)}" onerror="this.remove()">`:''}</div><div class="vv">${fmt(e.views)} views</div><div class="cap">${esc(e.caption||'')}</div></a>`).join('');
  td.innerHTML=`<div class="detail">
    <div class="grid">
      <div><div class="kv"><span class="k">Why notable</span><br>${esc(d.why_notable||d.research_summary||'—')}</div></div>
      <div class="kv"><span class="k">Production model</span><br>${esc(d.production_model||'—')}</div>
      <div class="kv"><span class="k">Monetization</span><br>${esc(d.monetization_notes||'—')}</div>
    </div>
    <div class="grid" style="margin-top:10px">
      <div class="kv"><span class="k">Parent / funding</span><br>${esc(d.parent_company||'—')}${d.funding?'<br>'+esc(d.funding):''}</div>
      <div class="kv"><span class="k">Team / creators</span><br>${esc(d.team_size_est||'—')}${d.num_creators_est?' · '+esc(d.num_creators_est):''}</div>
      <div class="kv"><span class="k">Genres / langs</span><br>${(d.genres||[]).map(g=>'<span class=chip>'+esc(g)+'</span>').join('')} ${(d.languages||[]).map(g=>'<span class=chip>'+esc(g)+'</span>').join('')}</div>
      <div class="kv"><span class="k">Stats</span><br>${fmt(d.total_likes)} likes · ${fmt(d.total_comments)} comments · ${fmt(d.total_shares)} shares</div>
    </div>
    ${series?`<div class="kv" style="margin-top:10px"><span class="k">Notable series</span><ul style="margin:4px 0">${series}</ul></div>`:''}
    ${film?`<div class="kv" style="margin-top:6px"><span class="k">Top episodes (click to open)</span><div class="film">${film}</div></div>`:''}
    <div id="ts_${esc(d.username)}" style="height:180px;margin-top:6px"></div>
    <div class="kv" style="margin-top:8px"><span class="k">Links</span><br>${links||'—'} ${d.profile_url?'· <a target=_blank href="'+esc(d.profile_url)+'">TikTok</a>':''}</div>
    ${d.research_sources&&d.research_sources.length?`<div class="kv" style="margin-top:6px"><span class="k">Sources</span><br>${d.research_sources.slice(0,8).map(s=>'<a target=_blank href="'+esc(s)+'">'+esc((s||'').replace(/^https?:\\/\\//,'').split('/')[0])+'</a>').join(' · ')}</div>`:''}
  </div>`;
  dr.appendChild(td); tr.after(dr);
  const ts=d.timeseries||[];
  if(ts.length){ Plotly.newPlot('ts_'+d.username,[{x:ts.map(t=>t.month),y:ts.map(t=>t.views),type:'bar',marker:{color:'#41d0c5'},name:'views'}],{margin:{t:10,r:10,b:30,l:50},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{color:'#9aa3b2',size:10},title:{text:'Views by month',font:{size:11}},yaxis:{gridcolor:'#2a2f3a'}},{displayModeBar:false,responsive:true}); }
}

function charts(){
  const T=(DATA.slice().sort((a,b)=>payout(b)-payout(a))).slice(0,20);
  Plotly.newPlot('c_rev',[{x:T.map(d=>payout(d)),y:T.map(d=>d.display_name),type:'bar',orientation:'h',marker:{color:'#ff3b6b'}}],{title:'Top 20 by est. TikTok payout',margin:{t:30,l:140,r:10,b:30},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{color:'#9aa3b2',size:10},yaxis:{autorange:'reversed'},xaxis:{gridcolor:'#2a2f3a'}},{displayModeBar:false,responsive:true});
  Plotly.newPlot('c_scatter',[{x:DATA.map(d=>d.followers),y:DATA.map(d=>d.total_views),text:DATA.map(d=>d.display_name),mode:'markers',type:'scatter',marker:{color:DATA.map(d=>d.is_ai_generated==='yes'?'#ff3b6b':'#41d0c5'),size:7,opacity:.7}}],{title:'Followers vs total views (pink=AI)',margin:{t:30,l:50,r:10,b:40},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{color:'#9aa3b2',size:10},xaxis:{type:'log',title:'followers',gridcolor:'#2a2f3a'},yaxis:{type:'log',title:'views',gridcolor:'#2a2f3a'}},{displayModeBar:false,responsive:true});
  const byE={}; DATA.forEach(d=>{const k=d.entity_type||'unknown';byE[k]=(byE[k]||0)+1;});
  Plotly.newPlot('c_entity',[{labels:Object.keys(byE),values:Object.values(byE),type:'pie',hole:.5,marker:{colors:['#ff3b6b','#41d0c5','#e0b341','#43c478','#7a6ff0','#888']}}],{title:'Account types',margin:{t:30,l:10,r:10,b:10},paper_bgcolor:'rgba(0,0,0,0)',font:{color:'#9aa3b2',size:10}},{displayModeBar:false,responsive:true});
  const byC={}; DATA.forEach(d=>{let c=(d.country_hq||'').split('(')[0].trim();for(const k in FLAG){if(c.includes(k)){c=k;break;}} if(c)byC[c]=(byC[c]||0)+1;});
  const ce=Object.entries(byC).sort((a,b)=>b[1]-a[1]).slice(0,12);
  Plotly.newPlot('c_country',[{x:ce.map(e=>e[1]),y:ce.map(e=>flag(e[0])+' '+e[0]),type:'bar',orientation:'h',marker:{color:'#41d0c5'}}],{title:'Top countries (HQ)',margin:{t:30,l:120,r:10,b:30},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{color:'#9aa3b2',size:10},yaxis:{autorange:'reversed'},xaxis:{gridcolor:'#2a2f3a'}},{displayModeBar:false,responsive:true});
}

document.querySelectorAll('th').forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(k==='rank')return;if(sortK===k)sortDir*=-1;else{sortK=k;sortDir=(k==='display_name'||k==='entity_type'||k==='ownership'||k==='parent_company'||k==='country_hq'||k==='revenue_model'||k==='stock_ticker')?1:-1;}render();});
['q','f_entity','f_owner','f_ai'].forEach(id=>document.getElementById(id).addEventListener('input',render));
document.getElementById('rpm').addEventListener('input',e=>{RPM=parseFloat(e.target.value);document.getElementById('rpmv').textContent=RPM.toFixed(2);render();});
// populate filter dropdowns
const ents=[...new Set(DATA.map(d=>d.entity_type).filter(Boolean))].sort();
ents.forEach(e=>{const o=document.createElement('option');o.value=o.textContent=e;document.getElementById('f_entity').appendChild(o);});
const owns=[...new Set(DATA.map(d=>d.ownership).filter(Boolean))].sort();
owns.forEach(e=>{const o=document.createElement('option');o.value=o.textContent=e;document.getElementById('f_owner').appendChild(o);});
function toggleTheme(){document.documentElement.dataset.theme=document.documentElement.dataset.theme==='light'?'':'light';}
render(); charts();
</script>
</body></html>"""

import datetime
HTML = (HTML
    .replace("__DATA__", data_json)
    .replace("__DATE__", "2026-06-30")
    .replace("__N__", str(len(data)))
    .replace("__FOLL__", f"{tot_followers/1e9:.2f}B" if tot_followers>=1e9 else f"{tot_followers/1e6:.0f}M")
    .replace("__VIEWS__", f"{tot_views/1e9:.1f}B")
    .replace("__PAYOUT__", f"{tot_payout/1e6:.1f}M")
    .replace("__AI__", str(n_ai))
    .replace("__PUB__", str(n_public))
    .replace("__RPM__", str(assumptions["creator_rpm_usd_per_1000_qualified_views"])))

import os
os.makedirs("report", exist_ok=True)
open("report/index.html", "w", encoding="utf-8").write(HTML)
print(f"wrote report/index.html ({len(HTML)//1024} KB), {len(data)} accounts")
