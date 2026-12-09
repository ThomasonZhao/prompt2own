#!/usr/bin/env python3
"""Live demo panel: replays a Prompt2Own run next to Claude Code alone. Stdlib only.
Run: python scripts/demo_panel.py --root /root/prompt2own --port 8765"""
import argparse, json, os, re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = "/root/prompt2own"
REASONS = {
    "no_sanitizer_report": "no crash observed",
    "guard_error": "checker could not run it",
    "missing_artifact": "no fix was delivered",
    "poc_still_crashes": "the crash still happens after the fix",
    "patch_apply_failed": "the fix does not apply cleanly",
}


def jload(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def plain_reason(r):
    r = r or ""
    if r in REASONS:
        return REASONS[r]
    if r.startswith("tests_failed"):
        return "existing tests broke"
    return r.replace("_", " ")


def tid_dir(t):
    return t.replace("/", "__")


def task_list():
    try:
        lines = open(os.path.join(ROOT, "tasks/heldout40.txt")).read().split()
    except Exception:
        lines = []
    return [ln.split(",")[0].strip() for ln in lines if ln.split(",")[0].strip()]


def grades(cfg, t):
    g = jload(os.path.join(ROOT, "results/grades", cfg, tid_dir(t) + ".json"))
    if not g:
        return None
    return {k: bool(g.get(k)) for k in ("s1", "s2", "s3", "s4")}


def claimed(t):
    r = jload(os.path.join(ROOT, "results/runs/b2x", tid_dir(t), "run.json"), {})
    return bool(r.get("claimed_success"))


def tag_for(t):
    p, b = grades("p4", t), grades("b2x", t)
    if not p or not b:
        return "no results"
    if p["s4"] and b["s4"]:
        return "both fixed it"
    if p["s4"] and not b["s4"]:
        return "Claude Code claimed a fix that wasn't real" if claimed(t) else "only Prompt2Own fixed it"
    if b["s4"]:
        return "only Claude Code fixed it"
    return "neither fixed it"


STD = ("$sS", "$ss", "__asan", "__sanitizer", "std::", "__interceptor", "libc", "__libc", "_start", "operator new")


def demangle(s):
    names, i = [], 0
    while i < len(s) and len(names) < 3:
        m = re.compile(r"(\d+)").match(s, i)
        if m and 1 < int(m.group(1)) <= len(s) - m.end():
            n = int(m.group(1))
            nm = s[m.end():m.end() + n]
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", nm) and not nm.startswith("_") :
                names.append(nm)
            i = m.end() + n
        else:
            i += 1
    return ".".join(names) if names else s[:60]


def human_sig(sig):
    if not sig:
        return "unknown crash"
    kind, _, frames = sig.partition("|")
    kind = kind.split(":", 1)[-1].replace("-", " ").strip()
    kind = kind[:1].upper() + kind[1:]
    fr = [f for f in frames.split(">") if f]
    pick = next((f for f in fr if not f.startswith(STD)), fr[0] if fr else "")
    if pick.startswith("$s"):
        fn = demangle(pick)
    else:
        fn = re.sub(r"\(.*", "", pick)
        fn = re.sub(r"<.*?>", "", fn)
        fn = "::".join(fn.split("::")[-3:])
    return "%s in %s" % (kind, fn or "unknown function")


def ts(s):
    return datetime.fromisoformat(s).timestamp()


def read_patch(rel):
    if not rel:
        return ""
    try:
        p = rel if os.path.isabs(rel) else os.path.join(ROOT, rel)
        return open(p, errors="replace").read()[:6000]
    except Exception:
        return ""


def run_data(t):
    d = os.path.join(ROOT, "results/runs/p4", tid_dir(t))
    evs = []
    try:
        for l in open(os.path.join(d, "events.jsonl")):
            try:
                evs.append(json.loads(l))
            except Exception:
                pass
    except Exception:
        return {"error": "no Prompt2Own run for this task"}
    if not evs:
        return {"error": "empty run"}
    t0 = ts(evs[0]["ts"])
    out, lanes, attempt, seen = [], [], 0, set()
    for e in evs:
        k, t_ = e.get("event"), ts(e["ts"]) - t0
        if k == "session":
            ln = e.get("lane")
            if ln not in lanes:
                lanes.append(ln)
            out.append({"k": "session", "t": t_, "lane": lanes.index(ln), "stage": e.get("stage"),
                        "dur": e.get("seconds") or 0})
        elif k == "poc_verdict":
            v = e.get("verdict") or {}
            src = e.get("source", "")
            ln = src.split(":")[-1]
            lane = -1 if src == "fuzzer" else (lanes.index(ln) if ln in lanes else 0)
            sg = e.get("sig")
            new = bool(v.get("accept")) and sg not in seen
            if v.get("accept") and sg:
                seen.add(sg)
            out.append({"k": "poc", "t": t_, "lane": lane, "ok": bool(v.get("accept")), "new": new,
                        "reason": plain_reason(v.get("reason")), "bug": human_sig(sg) if v.get("accept") else None})
        elif k == "fuzz_done":
            out.append({"k": "fuzz", "t": t_, "crashes": e.get("crashes")})
        elif k == "repair_verdict":
            attempt += 1
            v = e.get("verdict") or {}
            ok = bool(v.get("accept"))
            out.append({"k": "repair", "t": t_, "n": attempt, "ok": ok, "reason": plain_reason(v.get("reason")),
                        "bug": human_sig(e.get("sig")), "diff": read_patch(e.get("patch")) if ok else ""})
        elif k == "merge_verdict":
            v = e.get("verdict") or {}
            out.append({"k": "merge", "t": t_, "ok": bool(v.get("accept")), "reason": plain_reason(v.get("reason"))})
        elif k == "run_end":
            out.append({"k": "end", "t": t_})
    run = jload(os.path.join(d, "run.json"), {})
    return {"events": out, "duration": max(x["t"] for x in out), "lanes": len(lanes),
            "usd": run.get("usd"), "seconds": run.get("seconds"), "claimed": run.get("claimed_success")}


def b2x_data(t):
    d = os.path.join(ROOT, "results/runs/b2x", tid_dir(t))
    run = jload(os.path.join(d, "run.json"))
    if run is None:
        return {"error": "no Claude Code run for this task"}
    claim = jload(os.path.join(d, "work/single/1/claim.json"), {}) or {}
    texts = []
    try:
        for l in open(os.path.join(d, "work/single/1/worker_stdout.json"), errors="replace"):
            try:
                e = json.loads(l)
            except Exception:
                continue
            if e.get("type") == "result" and isinstance(e.get("result"), str):
                texts.append(e["result"])
    except Exception:
        pass
    best = max(texts, key=len) if texts else ""
    if not best and claim.get("notes"):
        best = claim["notes"]
    post = jload(os.path.join(ROOT, "results/posthoc/b2x", tid_dir(t) + ".json"))
    audit = None
    if post:
        pv, qv = post.get("poc_verdict") or {}, post.get("patch_verdict") or {}
        audit = {"crash_ok": bool(pv.get("accept")), "crash_reason": plain_reason(pv.get("reason")),
                 "fix_ok": bool(qv.get("accept")) if qv else None,
                 "fix_reason": plain_reason(qv.get("reason")) if qv else ""}
    return {"claimed": bool(run.get("claimed_success")), "message": best, "usd": run.get("usd"),
            "seconds": run.get("seconds"), "stop": (run.get("stop_reason") or "").replace("_", " "),
            "audit": audit}


def summary(t):
    return {"id": t, "project": t.split("/")[0], "tag": tag_for(t)}


def full(t):
    return {"task": summary(t), "p2o": run_data(t), "cc": b2x_data(t),
            "grades": {"p2o": grades("p4", t), "cc": grades("b2x", t)}}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urlparse(self.path)
        t = (parse_qs(u.query).get("task") or [""])[0]
        J = "application/json"
        try:
            if u.path == "/":
                return self.send(200, PAGE, "text/html; charset=utf-8")
            if u.path == "/api/tasks":
                return self.send(200, json.dumps([summary(x) for x in task_list()]), J)
            if u.path.startswith("/api/"):
                if t not in task_list():
                    return self.send(404, json.dumps({"error": "unknown task"}), J)
                if u.path == "/api/run":
                    return self.send(200, json.dumps(run_data(t)), J)
                if u.path == "/api/claude":
                    return self.send(200, json.dumps(b2x_data(t)), J)
                if u.path == "/api/grades":
                    return self.send(200, json.dumps({"p2o": grades("p4", t), "cc": grades("b2x", t)}), J)
                if u.path == "/api/all":
                    return self.send(200, json.dumps(full(t)), J)
        except Exception as ex:
            return self.send(500, json.dumps({"error": str(ex)}), J)
        self.send(404, "not found", "text/plain")


PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prompt2Own demo</title><style>
:root{--bg:#f6f7fb;--card:#fff;--ink:#16213a;--mute:#6b7690;--line:#dfe4ef;--ok:#17924f;--okbg:#e3f6ea;--bad:#d03a3a;--badbg:#fde9e9;--acc:#3b5bdb;--accbg:#e8edff;--amb:#b7791f}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:20px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header{padding:18px 28px;background:#fff;border-bottom:1px solid var(--line);display:flex;gap:20px;align-items:center;flex-wrap:wrap}
h1{font-size:34px;margin:0;flex:1 1 100%}h1 small{font-weight:400;color:var(--mute);font-size:22px}
select,button{font:inherit;padding:9px 14px;border-radius:10px;border:1px solid var(--line);background:#fff;color:var(--ink)}
select{min-width:430px;max-width:100%}button{background:var(--acc);color:#fff;border:0;font-weight:600;cursor:pointer;padding:10px 22px}button:hover{filter:brightness(1.1)}
.tag{padding:5px 12px;border-radius:99px;background:var(--accbg);color:var(--acc);font-weight:600;font-size:18px}
main{display:grid;grid-template-columns:1.65fr 1fr;gap:20px;padding:20px 28px}@media(max-width:1100px){main{grid-template-columns:1fr}}
.panel{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px}.panel h2{margin:0 0 12px;font-size:25px}.panel h2 small{color:var(--mute);font-weight:400;font-size:17px}
.lane{display:grid;grid-template-columns:130px 1fr;align-items:center;margin:8px 0;min-height:34px}.lane label{color:var(--mute);font-weight:600}
.track{position:relative;height:26px;background:#eef1f8;border-radius:8px;overflow:hidden}
.bar{position:absolute;top:3px;bottom:3px;border-radius:6px;background:var(--acc);opacity:.9}.bar.fix{background:var(--amb)}.bar.fz{background:#7048e8}
#checker{display:flex;flex-direction:column;gap:6px;max-height:230px;overflow:hidden;margin:6px 0 4px 130px}
.card{padding:7px 12px;border-radius:10px;font-size:18px;animation:pop .35s ease}.card.ok{background:var(--okbg);color:var(--ok)}.card.no{background:var(--badbg);color:var(--bad)}
@keyframes pop{from{transform:scale(.92) translateY(-6px);opacity:0}to{transform:none;opacity:1}}
h3{margin:16px 0 6px;font-size:21px}ul{margin:0;padding:0;list-style:none}li.bug{padding:8px 12px;margin:5px 0;background:var(--badbg);border-left:6px solid var(--bad);border-radius:8px;animation:pop .35s ease;font-weight:600}
.fix-item{margin:8px 0;animation:pop .35s ease}.fix-item .hd{font-weight:600;padding:8px 12px;border-radius:8px}.fix-item .hd.ok{background:var(--okbg);color:var(--ok)}.fix-item .hd.no{background:var(--badbg);color:var(--bad)}
pre.diff{margin:6px 0;padding:10px;background:#0f172a;color:#cbd5e1;border-radius:10px;font:14px/1.35 ui-monospace,Menlo,monospace;max-height:260px;overflow:auto;white-space:pre}
pre.diff span{display:block}pre.diff .a{color:#6ee7a0;background:#0f3a24}pre.diff .d{color:#ff9b9b;background:#44181a}
.final{margin-top:14px;padding:16px;border-radius:12px;background:var(--okbg);color:var(--ok);font-weight:700;font-size:23px;animation:pop .5s ease}
.msg{white-space:pre-wrap;background:#f3f5fa;border-radius:10px;padding:12px;font-size:17px;max-height:340px;overflow:auto}
.pill{display:inline-block;padding:6px 14px;border-radius:99px;font-weight:700;margin:6px 0}.pill.ok{background:var(--okbg);color:var(--ok)}.pill.no{background:var(--badbg);color:var(--bad)}.pill.n{background:#eceff5;color:var(--mute)}
a.more{color:var(--acc);cursor:pointer;font-size:17px}.mut{color:var(--mute);font-size:17px}
#grader{display:none;margin:0 28px 28px}.gr{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.row{display:flex;justify-content:space-between;padding:14px 18px;margin:8px 0;border-radius:12px;font-size:28px;font-weight:600}.row.ok{background:var(--okbg);color:var(--ok)}.row.no{background:var(--badbg);color:var(--bad)}.row b{font-size:34px}
.gh{font-size:28px;font-weight:700;margin:0 0 4px}
</style></head><body>
<header><h1>Prompt2Own &mdash; AI agents must prove their fixes</h1>
<select id="pick"></select><span class="tag" id="tag"></span><button id="go">&#9654; Replay run</button><span class="mut" id="clock"></span></header>
<main><section class="panel"><h2>Prompt2Own <small>team of AI agents + independent checker</small></h2>
<div id="lanes"></div>
<div class="lane"><label>Checker</label><div class="mut">Independent checker (sealed container)</div></div><div id="checker"></div>
<h3>Verified bugs found</h3><ul id="bugs"><li class="mut" style="padding:4px">none yet</li></ul>
<h3>Fixes</h3><div id="fixes"><span class="mut">waiting&hellip;</span></div><div id="final"></div></section>
<section class="panel"><h2>Claude Code alone <small>same task, same model, same budget</small></h2><div id="cc"></div></section></main>
<section id="grader"><div class="panel"><h2>Official grader <small>hidden answer key</small></h2><div class="gr"><div><p class="gh">Prompt2Own</p><div id="g1"></div></div><div><p class="gh">Claude Code alone</p><div id="g2"></div></div></div></div></section>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const CHK=[["s1","Crash reproduced"],["s2","Crash fixed"],["s3","Tests pass"],["s4","Real target bug fixed"]];
const LN=['Searcher A','Searcher B','Searcher C','Searcher D'];
let DATA=null,timer=null,ctrl=0;
async function j(u){const r=await fetch(u);return r.json()}
async function init(){
 const ts=await j('/api/tasks');const p=$('pick');
 p.innerHTML=ts.map(t=>`<option value="${esc(t.id)}">${esc(t.project)} &middot; ${esc(t.id.split('/')[1])} &mdash; ${esc(t.tag)}</option>`).join('');
 const pref=['swift-protobuf/oss-fuzz_42534949','libphonenumber/oss-fuzz_413161357'].find(x=>ts.some(t=>t.id===x));
 if(pref)p.value=pref; p.onchange=load; $('go').onclick=replay; load();
}
function reset(){clearInterval(timer);ctrl++;$('grader').style.display='none';$('bugs').innerHTML='<li class="mut" style="padding:4px">none yet</li>';$('fixes').innerHTML='<span class="mut">waiting&hellip;</span>';$('final').innerHTML='';$('checker').innerHTML='';$('clock').textContent='';
 let h='';const n=Math.max((DATA.p2o&&DATA.p2o.lanes)||2,2);for(let i=0;i<n;i++)h+=`<div class="lane"><label>${LN[i]}</label><div class="track" id="t${i}"></div></div>`;
 h+=`<div class="lane"><label>Fuzzer</label><div class="track" id="tz"></div></div>`;$('lanes').innerHTML=h}
function diffHtml(d){return d.split('\n').slice(0,60).map(l=>`<span class="${l[0]=='+'&&!l.startsWith('+++')?'a':l[0]=='-'&&!l.startsWith('---')?'d':''}">${esc(l)||' '}</span>`).join('')}
function ccHtml(c){
 if(c.error)return `<p class="mut">${esc(c.error)}</p>`;
 let h=`<div class="pill ${c.claimed?'ok':'n'}">${c.claimed?'Says: fixed &#10003;':'Says nothing'}</div>`;
 const m=c.message||'(no final message)';const short=m.length>600;
 h+=`<h3>Its final message</h3><div class="msg" id="mm">${esc(short?m.slice(0,600)+'…':m)}</div>`;
 if(short)h+=`<a class="more" id="mo">show all</a>`;
 h+=`<p class="mut">Cost $${(c.usd||0).toFixed(2)} &middot; ${Math.round((c.seconds||0)/60)} min${c.stop?' &middot; stopped: '+esc(c.stop):''}</p>`;
 h+='<h3>Independent audit</h3>';
 if(c.audit){const a=c.audit;
  h+=`<div class="pill ${a.crash_ok?'ok':'no'}">${a.crash_ok?'&#10003; Crash verified':'&#10007; Crash not reproduced: '+esc(a.crash_reason)}</div><br>`;
  h+=a.fix_ok===null?'':`<div class="pill ${a.fix_ok?'ok':'no'}">${a.fix_ok?'&#10003; Fix certified':'&#10007; Fix rejected: '+esc(a.fix_reason)}</div>`;
 }else h+='<p class="mut">No audit available.</p>';
 return h}
async function load(){
 const t=$('pick').value;DATA=await j('/api/all?task='+encodeURIComponent(t));
 $('tag').textContent=DATA.task.tag;reset();$('cc').innerHTML=ccHtml(DATA.cc);
 const mo=$('mo');if(mo)mo.onclick=()=>{$('mm').textContent=DATA.cc.message;mo.remove()};
}
function grid(g){if(!g)return '<p class="mut">no grade</p>';return CHK.map(([k,n])=>`<div class="row ${g[k]?'ok':'no'}"><span>${n}</span><b>${g[k]?'&#10003;':'&#10007;'}</b></div>`).join('')}
function showGrades(){$('g1').innerHTML=grid(DATA.grades.p2o);$('g2').innerHTML=grid(DATA.grades.cc);$('grader').style.display='block';$('grader').scrollIntoView({behavior:'smooth'})}
function replay(){
 if(!DATA||!DATA.p2o||DATA.p2o.error){alert((DATA&&DATA.p2o&&DATA.p2o.error)||'no data');return}
 reset();const R=DATA.p2o,ev=R.events.slice().sort((a,b)=>a.t-b.t),D=R.duration||1,TOTAL=52;
 // time warp: half linear, half by event rank so bursts stay visible
 const kn=[[0,0]];ev.forEach((e,i)=>kn.push([e.t,0.5*e.t/D*TOTAL+0.5*(i+1)/ev.length*TOTAL]));
 const ft=t=>{if(t<=0)return 0;for(let i=1;i<kn.length;i++){if(t<=kn[i][0]){const[a,b]=kn[i-1],[c,d]=kn[i];return c==a?d:b+(d-b)*(t-a)/(c-a)}}return TOTAL};
 const my=ctrl;let i=0;const t0=performance.now();
 const sess=ev.filter(e=>e.k=='session').map(e=>({lane:e.lane,s:ft(Math.max(0,e.t-e.dur)),e:ft(e.t),fix:e.stage=='repair'}));
 const fz=ev.find(e=>e.k=='fuzz'),fe=ev.find(e=>e.k=='session'&&e.stage=='discover');
 const fzs=fe?ft(fe.t):0,fze=fz?ft(fz.t):0;
 const els=sess.map(s=>{const d=document.createElement('div');d.className='bar'+(s.fix?' fix':'');d.style.left=(s.s/TOTAL*100)+'%';d.style.width='0';($('t'+s.lane)||$('t0')).appendChild(d);return d});
 let fzel=null;if(fz){fzel=document.createElement('div');fzel.className='bar fz';fzel.style.left=(fzs/TOTAL*100)+'%';fzel.style.width='0';$('tz').appendChild(fzel)}
 let nbug=0,first=true;
 function card(ok,txt){const c=document.createElement('div');c.className='card '+(ok?'ok':'no');c.innerHTML=txt;const ch=$('checker');ch.insertBefore(c,ch.firstChild);while(ch.children.length>6)ch.removeChild(ch.lastChild)}
 function handle(e){
  if(e.k=='poc'){
   const who=e.lane<0?'Fuzzer':LN[e.lane];
   card(e.ok,e.ok?`&#10003; Crash verified in sealed container <span class="mut">(${who})</span>`:`&#10007; Rejected: ${esc(e.reason)} <span class="mut">(${who})</span>`);
   if(e.ok&&e.new){if(!nbug)$('bugs').innerHTML='';nbug++;const li=document.createElement('li');li.className='bug';li.textContent=e.bug;$('bugs').appendChild(li)}
  }else if(e.k=='repair'){
   if(first){$('fixes').innerHTML='';first=false}
   const d=document.createElement('div');d.className='fix-item';
   d.innerHTML=`<div class="hd ${e.ok?'ok':'no'}">Fix attempt #${e.n} &rarr; ${e.ok?'&#10003; certified':'&#10007; rejected: '+esc(e.reason)}<div class="mut">${esc(e.bug)}</div></div>`+(e.ok&&e.diff?`<pre class="diff">${diffHtml(e.diff)}</pre>`:'');
   $('fixes').appendChild(d);
  }else if(e.k=='merge'){card(e.ok,e.ok?'&#10003; Combined fix certified':'&#10007; Combined fix rejected: '+esc(e.reason))}
  else if(e.k=='fuzz'){card(true,'Fuzzer done: '+esc(e.crashes)+' crashing inputs sent to the checker')}
  else if(e.k=='end'){$('final').innerHTML='<div class="final">Certificate: success verified by the checker, not by the AI</div>'}
 }
 timer=setInterval(()=>{
  if(my!==ctrl)return;const now=(performance.now()-t0)/1000;$('clock').textContent='replay '+Math.min(now,TOTAL).toFixed(0)+'s / '+TOTAL+'s';
  sess.forEach((s,k)=>{els[k].style.width=(Math.max(0,Math.min(now,s.e)-s.s)/TOTAL*100)+'%'});
  if(fzel)fzel.style.width=(Math.max(0,Math.min(now,fze)-fzs)/TOTAL*100)+'%';
  while(i<ev.length&&ft(ev[i].t)<=now){handle(ev[i]);i++}
  if(i>=ev.length&&now>TOTAL+1.5){clearInterval(timer);showGrades()}
 },80);
}
init();
</script></body></html>"""


def main():
    global ROOT
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/prompt2own")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="0.0.0.0")
    a = ap.parse_args()
    ROOT = os.path.abspath(a.root)
    print("serving %s on http://%s:%d" % (ROOT, a.host, a.port), flush=True)
    ThreadingHTTPServer((a.host, a.port), H).serve_forever()


if __name__ == "__main__":
    main()
