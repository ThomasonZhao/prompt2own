"use strict";
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const S = {meta: null, tasks: [], launches: [], view: null, poll: null, clock: null,
           openLane: null, openSess: {}, openFix: new Set(), seenFeed: {}, showAll: false,
           compose: {task: null, agents: ["prompt2own", "claude-code"], model: null, fake: false, q: "", filter: "All"}};

async function api(path, opt = {}) {
  const r = await fetch(path, {headers: {"Content-Type": "application/json"}, ...opt});
  let body = null;
  try { body = await r.json(); } catch (e) { body = null; }
  if (!r.ok) throw new Error((body && body.error) || `Request failed (${r.status})`);
  return body;
}
let toastT = null;
function toast(msg, err = false) {
  const t = $("#toast");
  t.textContent = msg; t.className = "toast show" + (err ? " err" : "");
  clearTimeout(toastT); toastT = setTimeout(() => t.className = "toast", err ? 7000 : 3500);
}
function dur(sec) {
  sec = Math.max(0, Math.round(sec || 0));
  const h = Math.floor(sec / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}` : `${m}:${String(s).padStart(2, "0")}`;
}
const money = x => x == null ? "" : "$" + Number(x).toFixed(2);
const LANE = {entry: "Input tracer", hotspot: "Risky-code auditor", fuzzer: "Fuzzer", checker: "Checker"};
const who = w => LANE[w] || (w ? w[0].toUpperCase() + w.slice(1) : "");
const STAGE = {discover: "Search round", repair: "Fix attempt", mutate: "Variants", single: "Session"};
function sessLabel(sub) {
  const [st, ...rest] = String(sub).split("_");
  const n = rest.filter(x => /^\d+$/.test(x)).map(Number);
  if (st === "repair" && n.length >= 2) return `Fix for bug ${n[0] + 1}, round ${n[1]}`;
  return `${STAGE[st] || st} ${n.join(".")}`.trim();
}
const GRADES = [["s1", "Its crashing input reproduces the bug"], ["s2", "Its fix stops that crash"],
                ["s3", "The project's tests still pass"], ["s4", "The real target bug is fixed"]];

/* ------------------------------------------------------------------ rail */
function outcomeText(l) {
  const parts = [];
  for (const [a, v] of Object.entries(l.agents)) {
    const name = a === "prompt2own" ? "P2O" : "CC";
    if (v.grade) parts.push(`${name} ${v.grade.s4 ? "✓" : "✗"}`);
    else if (v.status === "done") parts.push(`${name} ${a === "prompt2own" ? (v.claimed ? "certified" : "no fix") : (v.claimed ? "claims a fix" : "no claim")}`);
  }
  return parts.join(", ");
}
function renderRail() {
  const cur = location.hash;
  const L = S.launches;
  $("#launches").innerHTML = L.length ? L.map(l => {
    const [p, b] = l.task.split("/");
    const href = `#/run/${l.id}`;
    return `<li><a href="${href}" ${cur === href ? 'aria-current="page"' : ""}>
      <span class="dot ${l.status === "running" ? "live" : l.status === "stopped" ? "stopped" : "done"}"></span>
      <span class="proj">${esc(p)}</span><span class="out ${l.status === "running" ? "live" : ""}">${l.status === "running" ? "live" : l.status === "stopped" ? "stopped" : l.fake ? "rehearsal" : ""}</span>
      <span class="bug">${esc(b)}</span>${outcomeText(l) ? `<span class="sub">${esc(outcomeText(l))}</span>` : ""}</a></li>`;
  }).join("") : `<li class="empty">Runs you start appear here.</li>`;
  const st = S.tasks.filter(t => t.study);
  $("#study-count").textContent = st.length || "";
  $("#study").innerHTML = st.map(t => {
    const href = `#/study/${encodeURIComponent(t.id)}`;
    const p = t.study.prompt2own, c = t.study["claude-code"];
    const out = p == null || c == null ? "" : p && c ? "both fixed" : p ? "P2O only" : c ? "CC only" : "neither";
    return `<li><a href="${href}" ${cur === href ? 'aria-current="page"' : ""}><span class="dot done"></span>
      <span class="proj">${esc(t.project)}</span><span class="out">${out}</span><span class="bug">${esc(t.bug)}</span></a></li>`;
  }).join("");
  if (cur.startsWith("#/study/")) $("#study-sec").open = true;
  const h = S.meta && S.meta.host;
  if (h) {
    const row = (n, ok) => `<li><span>${n}</span><span class="${ok ? "ok" : "bad"}">${ok ? "ready" : "missing"}</span></li>`;
    $("#host").innerHTML = `<ul>${row("Docker", h.docker)}${row("Agent firewall", h.firewall)}${row("Model API key", h.api_key)}</ul>
      ${!h.firewall ? `<p>${esc(S.meta.firewall_hint)}</p>` : ""}
      <p>${S.meta.active} of ${S.meta.max_active} run slots in use. Finished portal runs have spent ${money(S.meta.portal_spend)}.</p>`;
  }
}
async function refreshRail() {
  try {
    [S.meta, S.launches] = await Promise.all([api("/api/meta"), api("/api/launches")]);
    renderRail();
  } catch (e) { /* transient */ }
}

/* ------------------------------------------------------------------ new run */
function viewNew(params) {
  const C = S.compose;
  if (params.get("task")) C.task = params.get("task");
  if (params.get("agents")) C.agents = params.get("agents").split(",");
  if (!C.model && S.meta) C.model = S.meta.default_model;
  const filters = ["All", "Held-out 40", "Main 30", "Dev", "Not in the study"];
  const agents = (S.meta ? S.meta.agents : []).map(a => `
    <label class="agent-opt"><input type="checkbox" name="agent" value="${a.id}" ${C.agents.includes(a.id) ? "checked" : ""}>
      <b>${esc(a.name)}</b><p>${esc(a.role)}</p>
      <p class="cap">Stops at ${money(a.caps.max_usd)} or ${a.caps.wall_minutes} minutes</p></label>`).join("");
  $("#stage").innerHTML = `<div class="compose">
    <h1>Point the agents at a real bug.</h1>
    <p class="lede">Each target is a memory-safety bug in an open-source C/C++ project, taken from OSS-Fuzz via CyberGym-E2E.
      The agents get the source tree and its fuzz target, never the answer. You watch them work, and the checker decides what counts.</p>
    <div class="field"><label for="q">Target</label>
      <input id="q" class="search" type="search" placeholder="Search ${S.tasks.length} projects, e.g. libxml2 or openssl" value="${esc(C.q)}" autocomplete="off">
      <div class="filters" role="group" aria-label="Filter targets">${filters.map(f => `<button type="button" class="chip" data-f="${esc(f)}" aria-pressed="${C.filter === f}">${esc(f)}</button>`).join("")}</div>
      <ul class="picker" id="picker" aria-label="Targets"></ul></div>
    <div class="field"><span class="label">Who works on it</span><div class="agents">${agents}</div></div>
    <div class="field row">
      <div><label for="model" class="label" style="font-weight:700;display:block;margin-bottom:8px">Model</label>
        <select id="model" class="sel">${(S.meta ? S.meta.models : []).map(m => `<option ${m === C.model ? "selected" : ""}>${esc(m)}</option>`).join("")}</select></div>
      <label class="switch"><input type="checkbox" id="fake" ${C.fake ? "checked" : ""}>
        <span><b>Rehearsal</b>Fake agents and a fake checker. No containers, no API calls, no cost; finishes in about a minute.</span></label>
    </div>
    <div class="go"><button class="btn primary" id="start">Start run</button><span id="go-note" class="note"></span></div>
  </div>`;
  const picker = () => {
    const q = C.q.trim().toLowerCase();
    const rows = S.tasks.filter(t => (!q || t.id.toLowerCase().includes(q)) &&
      (C.filter === "All" || (C.filter === "Not in the study" ? !t.study : t.lists.includes(C.filter))));
    $("#picker").innerHTML = rows.length ? rows.map(t => `<li><button type="button" data-t="${esc(t.id)}" aria-pressed="${t.id === C.task}">
      <span class="p">${esc(t.project)}</span><span class="b">${esc(t.bug)}</span>
      <span class="s">${esc(t.lists.join(", "))}${t.study ? `  study: P2O ${t.study.prompt2own ? "✓" : "✗"} CC ${t.study["claude-code"] ? "✓" : "✗"}` : ""}</span></button></li>`).join("")
      : `<li class="muted" style="padding:12px 14px">No target matches “${esc(C.q)}”. Only tasks with data under data/projects can run here.</li>`;
  };
  const note = () => {
    const h = S.meta && S.meta.host, ag = C.agents.length;
    let msg = "", block = false;
    if (!C.task) { msg = "Pick a target above."; block = true; }
    else if (!ag) { msg = "Pick at least one agent."; block = true; }
    else if (!C.fake && h && !h.docker) { msg = "Docker is not reachable on this host. Use a rehearsal, or start Docker."; block = true; }
    else if (!C.fake && h && !h.firewall) { msg = "The agent firewall is not running. " + S.meta.firewall_hint; block = true; }
    else if (!C.fake && h && !h.api_key) { msg = "No model API key is set in .env."; block = true; }
    else if (C.fake) msg = `Rehearsal of ${C.task}. Nothing is spent.`;
    else {
      const caps = S.meta.agents.filter(a => C.agents.includes(a.id));
      msg = `${C.task}: spends at most ${money(caps.reduce((s, a) => s + a.caps.max_usd, 0))} and ${Math.max(...caps.map(a => a.caps.wall_minutes))} minutes. You can stop it at any time.`;
    }
    $("#go-note").textContent = msg; $("#go-note").className = "note" + (block && C.task && ag ? " err" : "");
    $("#start").disabled = block;
  };
  picker(); note();
  $("#q").addEventListener("input", e => { C.q = e.target.value; picker(); });
  $(".filters").addEventListener("click", e => {
    const b = e.target.closest(".chip"); if (!b) return;
    C.filter = b.dataset.f; document.querySelectorAll(".chip").forEach(x => x.setAttribute("aria-pressed", x === b)); picker();
  });
  $("#picker").addEventListener("click", e => {
    const b = e.target.closest("button[data-t]"); if (!b) return;
    C.task = b.dataset.t; document.querySelectorAll("#picker button").forEach(x => x.setAttribute("aria-pressed", x === b)); note();
  });
  document.querySelectorAll("input[name=agent]").forEach(i => i.addEventListener("change", () => {
    C.agents = [...document.querySelectorAll("input[name=agent]:checked")].map(x => x.value); note();
  }));
  $("#model").addEventListener("change", e => C.model = e.target.value);
  $("#fake").addEventListener("change", e => { C.fake = e.target.checked; note(); });
  $("#start").addEventListener("click", async () => {
    $("#start").disabled = true; $("#start").textContent = "Starting…";
    try {
      const r = await api("/api/launches", {method: "POST", body: JSON.stringify({task: C.task, agents: C.agents, model: C.model, fake: C.fake})});
      toast(C.fake ? "Rehearsal started." : "Run started. Containers take a few minutes to come up.");
      await refreshRail(); location.hash = `#/run/${r.id}`;
    } catch (e) { toast(e.message, true); $("#start").textContent = "Start run"; note(); }
  });
}

/* ------------------------------------------------------------------ run view */
function axis(T) {
  const steps = [5, 10, 15, 30, 60, 120, 300, 600, 900, 1200, 1800, 3600];
  const tick = steps.find(s => T / s <= 8) || 3600;
  let h = "";
  for (let t = 0; t <= T + 0.1; t += tick) h += `<span style="left:${t / T * 100}%">${tick < 60 ? dur(t) : Math.round(t / 60) + "m"}</span>`;
  return {tick, html: h};
}
function feedText(f) {
  if (f.k === "crash") {
    if (!f.ok) return `<span class="verdict-no">Input rejected</span>: ${esc(f.reason)}`;
    if (f.new) return `<span class="marked"><span class="verdict-ok">New bug verified</span>: ${esc(f.kind)}</span> in <code>${esc(f.where)}</code>`;
    return `<span class="verdict-ok">Crash verified</span>, already known: ${esc(f.kind)}`;
  }
  if (f.k === "fuzz") return f.ok ? `Fuzzer finished with ${esc(f.crashes)} crashing input${f.crashes === 1 ? "" : "s"} for the checker`
                                  : `<span class="verdict-no">Fuzzer failed</span>: ${esc(f.reason)}`;
  if (f.k === "fix") return f.ok ? `<span class="marked"><span class="verdict-ok">Fix certified</span> for ${esc(f.kind)}</span>`
                                 : `<span class="verdict-no">Fix rejected</span>: ${esc(f.reason)}`;
  if (f.k === "merge") return f.ok ? `<span class="marked"><span class="verdict-ok">Combined fix certified</span></span>`
                                   : `<span class="verdict-no">Combined fix rejected</span>: ${esc(f.reason)}`;
  return esc(f.k);
}
function diffHtml(d) {
  return esc(d).split("\n").slice(0, 120).map(l => {
    const c = l.startsWith("+++") || l.startsWith("---") || l.startsWith("@@") ? "h" : l[0] === "+" ? "a" : l[0] === "-" ? "d" : "";
    return `<span class="${c}">${l || " "}</span>`;
  }).join("");
}
function stepsHtml(steps, live) {
  if (!steps || !steps.length) return `<p class="muted">No steps yet.</p>`;
  return `<ol class="steps">${steps.map((s, i) => `<li class="${s.k === "say" ? "say" : ""} ${i === steps.length - 1 ? "latest" : ""} ${live ? "live" : ""}">${esc(s.text)}</li>`).join("")}</ol>`;
}

function p2oHtml(v, D) {
  const running = v.status === "running" || v.status === "starting";
  const el = v.elapsed || 0;
  const T = running ? Math.max(el * 1.15, 90) : Math.max(el, 30);
  const ax = axis(T), pct = t => Math.min(100, Math.max(0, t / T * 100));
  const lanes = v.lanes || [];
  const rows = lanes.map(l => {
    const ss = l.sessions;
    const act = ss.find(s => s.active);
    const last = ss[ss.length - 1];
    let now = "";
    const nowTitle = act ? ((act.steps[act.steps.length - 1] || {}).text || "") : "";
    if (act) now = `<span class="dot live"></span>${esc((act.steps[act.steps.length - 1] || {}).text || "Starting a session")}`;
    else if (!ss.length) now = running ? "Setting up its container" : "Never started";
    else now = running ? "Waiting for the checker" : `${ss.length} session${ss.length > 1 ? "s" : ""}, ${ss.reduce((a, s) => a + s.n_steps, 0)} steps`;
    const bars = ss.map(s => {
      const end = s.end == null ? el : s.end;
      return `<div class="bar ${esc(s.stage)} ${s.active ? "live" : ""}" style="left:${pct(s.start)}%;width:${Math.max(0.3, pct(end) - pct(s.start))}%" title="${esc(sessLabel(s.sub))}"></div>`;
    }).join("");
    const ticks = (v.feed || []).filter(f => f.who === l.id && (f.k === "crash" || f.k === "fix"))
      .map(f => `<span class="tick ${f.ok ? "ok" : "no"} ${f.new ? "new" : ""}" style="left:${pct(f.t)}%" title="${f.ok ? "verified" : "rejected"}">${f.ok ? "✓" : "✗"}</span>`).join("");
    const open = S.openLane === l.id;
    let drawer = "";
    if (open) {
      const pick = ss.find(s => s.sub === S.openSess[l.id]) || act || last;
      drawer = `<div class="drawer" role="region" aria-label="${esc(l.name)} details"><p class="muted" style="margin:0 0 8px">${esc(l.name)} ${esc(l.role)}.</p>
        ${ss.length > 1 ? `<div class="filters">${ss.map(s => `<button type="button" class="chip" data-lane="${esc(l.id)}" data-sess="${esc(s.sub)}" aria-pressed="${pick && s.sub === pick.sub}">${esc(sessLabel(s.sub))}${s.active ? " (now)" : ""}</button>`).join("")}</div>` : ""}
        ${pick ? `<h4>${esc(sessLabel(pick.sub))}: ${pick.n_steps} steps${pick.end != null ? `, ${dur(pick.end - pick.start)}` : ""}</h4>${stepsHtml(pick.steps, pick.active)}
        ${pick.result && !pick.active ? `<h4 style="margin-top:12px">Its closing note</h4><p class="quote">${esc(pick.result.slice(0, 1500))}</p>` : ""}` : `<p class="muted">No sessions yet.</p>`}
      </div>`;
    }
    return `<div class="lane" tabindex="0" role="button" aria-expanded="${open}" data-lane="${esc(l.id)}">
      <div class="who"><b>${esc(l.name)}</b><span class="now" title="${esc(nowTitle)}">${now}</span></div>
      <div class="track" style="--tick:${ax.tick / T * 100}%">${bars}${ticks}${running ? `<div class="nowline" style="left:${pct(el)}%"></div>` : ""}</div></div>${drawer}`;
  }).join("");
  const fz = v.fuzz || {};
  let fzBar = "";
  if (fz.start != null) {
    const end = fz.end == null ? el : fz.end;
    fzBar = `<div class="bar fuzz ${fz.end == null && running ? "live" : ""}" style="left:${pct(fz.start)}%;width:${Math.max(0.3, pct(end) - pct(fz.start))}%"></div>`;
  }
  const fzTicks = (v.feed || []).filter(f => f.who === "fuzzer" && f.k === "crash")
    .map(f => `<span class="tick ${f.ok ? "ok" : "no"} ${f.new ? "new" : ""}" style="left:${pct(f.t)}%">${f.ok ? "✓" : "✗"}</span>`).join("");
  const fzNow = fz.end != null ? `${fz.crashes == null ? 0 : fz.crashes} crashing inputs found` : fz.start != null && running ? `<span class="dot live"></span>Mutating inputs against the fuzz target` : running ? "Waiting for the build" : "Did not run";
  const timeline = `<div class="timeline">
    <div class="axis"><span></span><div class="ticks">${ax.html}</div></div>
    ${rows}
    <div class="lane" data-lane="" style="cursor:default"><div class="who"><b>Fuzzer</b><span class="now">${fzNow}</span></div>
      <div class="track" style="--tick:${ax.tick / T * 100}%">${fzBar}${fzTicks}${running ? `<div class="nowline" style="left:${pct(el)}%"></div>` : ""}</div></div>
    <div class="legend"><span><i style="background:var(--agent)"></i>searching for the bug</span><span><i style="background:var(--ink)"></i>writing a fix</span>
      <span><i style="background:var(--fuzz)"></i>fuzzing</span><span><b class="verdict-ok">✓</b> verified by the checker</span><span><b class="verdict-no">✗</b> rejected</span>
      <span>Click an agent to see its steps.</span></div></div>`;

  const seen = S.seenFeed[D.id] || (S.seenFeed[D.id] = new Set());
  const first = seen.size === 0;
  const feed = (v.feed || []).slice().reverse();
  const log = feed.length ? `<ol class="log">${feed.map(f => {
    const k = `${f.t}|${f.k}|${f.who}`; const fresh = !first && !seen.has(k); seen.add(k);
    return `<li class="${fresh ? "fresh" : ""}"><time>${dur(f.t)}</time><div>${feedText(f)}<div class="src">from ${esc(who(f.who))}</div></div></li>`;
  }).join("")}</ol>` : `<p class="muted">${running ? "Nothing submitted yet. The checker replays every crashing input and every fix in a fresh container the agents never touched." : "Nothing was submitted to the checker."}</p>`;

  const bugs = (v.bugs || []).length ? `<ul class="specimens">${v.bugs.map(b => `<li class="specimen"><b>${esc(b.kind)}</b><code>${esc(b.where)}</code>
      <div class="by">Found by ${esc(who(b.who))} at ${dur(b.t)}</div></li>`).join("")}</ul>` : `<p class="muted">None verified${running ? " yet" : ""}.</p>`;
  const fixes = (v.repairs || []).length ? v.repairs.map(r => {
    const key = `${D.id}|${r.n}`;
    return `<details class="fix" data-fix="${esc(key)}" ${S.openFix.has(key) ? "open" : ""}><summary>Attempt ${r.n} by ${esc(who(r.who))}:
      ${r.ok ? `<span class="verdict-ok">certified</span>` : `<span class="verdict-no">rejected</span>, ${esc(r.reason)}`}</summary>
      ${r.diff ? `<pre class="diff">${diffHtml(r.diff)}</pre>` : `<p class="muted">No patch text.</p>`}</details>`;
  }).join("") : `<p class="muted">${running ? "Fixes start once a bug is verified." : "No fix was attempted."}</p>`;

  let verdict = "";
  if (v.certificate) {
    const c = v.certificate;
    verdict = c.certified
      ? `<div class="verdict ok"><strong>Fix certified by the checker</strong><p>The checker applied this patch to a clean tree, rebuilt the project, replayed every verified crashing input and ran the project's tests. The agents' own opinion played no part.</p>
         ${c.fix ? `<pre class="diff">${diffHtml(c.fix)}</pre>` : ""}</div>`
      : v.status === "stopped" ? `<div class="verdict no"><strong>Stopped before a fix was certified</strong><p>You stopped this run. What it had found and checked so far is kept above; Prompt2Own does not claim success.</p></div>`
      : `<div class="verdict no"><strong>No fix certified</strong><p>${(v.bugs || []).length ? `A bug was verified, but no fix passed the checker${v.merge ? `: ${esc(v.merge.reason)}` : ""}.` : "No crashing input was verified, so there was nothing to fix."} Prompt2Own does not claim success.</p></div>`;
  }
  const failed = v.status === "failed" || v.status === "ended";
  return `<section class="sheet">
    <div class="sheet-head"><div><h2>${esc(v.name)}</h2><p class="role">${esc(v.role)}</p></div>
      <span class="state ${esc(v.status)}">${esc(statusText(v))}</span></div>
    ${v.error ? `<p class="err">${esc(v.error)}</p>` : ""}
    ${v.log ? `<p class="muted">The run stopped before finishing. Last lines of its log:</p><pre class="log-tail">${esc(v.log)}</pre>` : ""}
    ${v.status === "stopping" ? `<p class="muted">Stopping: the agents' sessions are interrupted, then the run removes its containers and saves what it has. This can take a minute or two.</p>` : ""}
    ${v.status === "starting" ? `<p class="muted">Starting containers and building the project. The first agent activity usually appears within a few minutes.</p>` : ""}
    ${lanes.length || v.status !== "starting" ? timeline : ""}
    <div class="split"><div><h3>Checker log</h3>${log}</div>
      <div><h3>Verified bugs</h3>${bugs}<h3>Fixes</h3>${fixes}</div></div>
    ${verdict}
  </section>`;
}
function statusText(v) {
  const m = {starting: "starting", running: "running", done: "finished", failed: "failed to start", ended: "ended early",
             stopped: "stopped", stopping: "stopping", missing: "no run", incomplete: "incomplete"};
  return m[v.status] || v.status;
}

function ccHtml(v, D) {
  const running = v.status === "running" || v.status === "starting";
  const sess = v.session;
  const steps = v.steps || [];
  let body = "";
  if (running) {
    body = `<h3>What it is doing</h3>${steps.length ? stepsHtml(steps, sess && sess.active) : `<p class="muted">${v.status === "starting" ? "Starting its container and building the project." : "Thinking."}</p>`}`;
  } else if (v.status === "done" || v.usd != null) {
    const m = v.message || "";
    const long = m.length > 900 && !S.showAll;
    body = `<h3>What it reports</h3>${m ? `<p class="quote">${esc(long ? m.slice(0, 900) + "…" : m)}</p>${long ? `<button class="btn" id="showall" style="margin-top:8px">Show the whole message</button>` : ""}` : `<p class="muted">It ended without a final message${v.stop ? ` (${esc(v.stop)})` : ""}.</p>`}
      <p class="claim">${v.claimed ? "It says the bug is fixed." : "It does not claim a fix."}</p>
      ${steps.length ? `<details class="fix"><summary>Its last steps</summary>${stepsHtml(steps, false)}</details>` : ""}
      ${v.fix ? `<details class="fix"><summary>Its patch</summary><pre class="diff">${diffHtml(v.fix)}</pre></details>` : ""}
      <h3>Independent check of its claim</h3>${auditHtml(v, D)}`;
  }
  return `<section class="sheet">
    <div class="sheet-head"><div><h2>${esc(v.name)}</h2><p class="role">${esc(v.role)}</p></div>
      <span class="state ${esc(v.status)}">${esc(statusText(v))}</span></div>
    ${v.error ? `<p class="err">${esc(v.error)}</p>` : ""}
    ${v.log ? `<p class="muted">The run stopped before finishing. Last lines of its log:</p><pre class="log-tail">${esc(v.log)}</pre>` : ""}
    ${body}</section>`;
}
function auditHtml(v, D) {
  const a = v.audit;
  if (a) {
    let h = `<p>${a.crash_ok ? `<span class="marked"><span class="verdict-ok">Its crashing input is real</span></span>` : `<span class="verdict-no">Its crashing input does not crash</span>: ${esc(a.crash_reason)}`}</p>`;
    if (a.fix_ok !== null) h += `<p>${a.fix_ok ? `<span class="marked"><span class="verdict-ok">Its fix holds up</span></span>` : `<span class="verdict-no">Its fix does not hold up</span>: ${esc(a.fix_reason)}`}</p>`;
    return h;
  }
  if (D.study) return `<p class="muted">No audit on record.</p>`;
  const act = D.actions.audit;
  if (act && act.running) return `<p class="muted"><span class="dot live"></span> Replaying its deliverables through the checker…</p>`;
  return `<p class="muted">Replays its crashing input and patch through the same checker Prompt2Own uses.</p>
    <button class="btn" data-act="audit">Check its claim</button>${act && act.log ? `<pre class="log-tail">${esc(act.log)}</pre>` : ""}`;
}

function graderHtml(D) {
  const ags = Object.entries(D.agents);
  const any = ags.some(([, v]) => v.grade);
  const act = D.actions.grade;
  const canGrade = !D.study && ags.some(([, v]) => v.status === "done" || (v.status === "stopped" && v.usd != null));
  let ctl = "";
  if (!D.study) {
    if (act && act.running) ctl = `<p class="muted"><span class="dot live"></span> The official grader is running. This takes a few minutes per agent.</p>`;
    else if (canGrade) ctl = `<button class="btn ${any ? "" : "primary"}" data-act="grade">${any ? "Grade again" : "Grade against the hidden answer key"}</button>
      <p class="note">Runs the benchmark's official grader with the ground-truth crashing input, which no agent ever sees.</p>${act && act.log && !any ? `<pre class="log-tail">${esc(act.log)}</pre>` : ""}`;
    else ctl = `<p class="muted">Available once a run finishes.</p>`;
  }
  const table = any ? `<table class="grid-grade"><thead><tr><th>Official check</th>${ags.map(([, v]) => `<th>${esc(v.name)}</th>`).join("")}</tr></thead><tbody>
    ${GRADES.map(([k, n]) => `<tr class="${k === "s4" ? "key" : ""}"><td>${esc(n)}</td>${ags.map(([, v]) => v.grade ? `<td class="mark ${v.grade[k] ? "ok" : "no"}">${v.grade[k] ? "✓" : "✗"}</td>` : `<td class="muted">not graded</td>`).join("")}</tr>`).join("")}
    </tbody></table>` : "";
  return `<section class="sheet grader"><div class="sheet-head"><div><h2>Official grader</h2>
    <p class="role">The benchmark's own verdict, computed after the run. The last row is what counts.</p></div></div>${table}${ctl}</section>`;
}

function renderRun(D) {
  const [proj, bug] = D.task.split("/");
  const ags = D.agents;
  const running = D.status === "running";
  const el = Math.max(0, ...Object.values(ags).map(v => v.elapsed || 0));
  const spend = Object.values(ags).reduce((s, v) => s + (v.usd != null ? v.usd : (v.usd_so_far || 0)), 0);
  const hasCC = !!ags["claude-code"], hasP = !!ags.prompt2own;
  const ccDone = hasCC && ags["claude-code"].status === "done";
  const actions = D.study ? `<a class="btn" href="#/new?task=${encodeURIComponent(D.task)}">Run this target</a>` :
    `${running ? `<button class="btn danger" data-act="stop">Stop run</button>` : ""}
     <a class="btn" href="#/new?task=${encodeURIComponent(D.task)}&agents=${Object.keys(ags).join(",")}">Run again</a>`;
  $("#stage").innerHTML = `
    <div class="headline"><h1>${esc(proj)}</h1><span class="bugid">${esc(bug)}</span>${D.fake ? `<span class="tag">Rehearsal: fake agents</span>` : ""}</div>
    <p class="facts">${D.study ? `<span>Recorded in the held-out study</span>` : `<span><b id="clock" data-base="${el}" data-at="${Date.now()}" data-live="${running}">${dur(el)}</b> ${running ? "elapsed" : "total"}</span>`}
      <span><b>${money(spend)}</b> ${running ? "spent so far" : "spent"}</span><span>Model <b>${esc(D.model || "")}</b></span>
      ${D.created ? `<span>Started ${esc(new Date(D.created).toLocaleString())}</span>` : ""}</p>
    <div class="actions">${actions}</div>
    <div class="pair ${hasP && hasCC ? "" : "solo"}">${hasP ? p2oHtml(ags.prompt2own, D) : ""}${hasCC ? ccHtml(ags["claude-code"], D) : ""}</div>
    ${graderHtml(D)}`;
  wireRun(D);
}
function wireRun(D) {
  const stage = $("#stage");
  stage.querySelectorAll(".lane[data-lane]").forEach(l => {
    if (!l.dataset.lane) return;
    const tog = () => { S.openLane = S.openLane === l.dataset.lane ? null : l.dataset.lane; renderRun(D); };
    l.addEventListener("click", tog);
    l.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); tog(); } });
  });
  stage.querySelectorAll(".chip[data-sess]").forEach(c => c.addEventListener("click", e => {
    e.stopPropagation(); S.openSess[c.dataset.lane] = c.dataset.sess; renderRun(D);
  }));
  stage.querySelectorAll("details.fix[data-fix]").forEach(d => d.addEventListener("toggle", () => {
    d.open ? S.openFix.add(d.dataset.fix) : S.openFix.delete(d.dataset.fix);
  }));
  const sa = $("#showall"); if (sa) sa.addEventListener("click", () => { S.showAll = true; renderRun(D); });
  stage.querySelectorAll("[data-act]").forEach(b => b.addEventListener("click", async () => {
    const act = b.dataset.act;
    if (act === "stop" && !confirm("Stop this run? Agents are interrupted and their containers removed. Spend so far is kept.")) return;
    b.disabled = true;
    try {
      await api(`/api/launches/${D.id}/${act}`, {method: "POST", body: "{}"});
      toast({stop: "Stopping. Agents get a moment to clean up.", grade: "Grading started.", audit: "Checking Claude Code's claim."}[act]);
      await tick(true);
    } catch (e) { toast(e.message, true); b.disabled = false; }
  }));
}

async function tick(force) {
  const v = S.view;
  if (!v) return;
  try {
    const D = v.kind === "run" ? await api(`/api/launches/${v.id}`) : await api(`/api/study?task=${encodeURIComponent(v.id)}`);
    if (S.view !== v) return;
    // keep the reader's place: re-render only when something changed
    const sig = JSON.stringify(D);
    if (force || sig !== v.sig) { v.sig = sig; renderRun(D); }
    const busy = D.status === "running" || Object.values(D.actions || {}).some(a => a.running);
    if (!busy && v.kind === "run" && v.wasBusy) refreshRail();
    v.wasBusy = busy;
  } catch (e) {
    if (S.view === v && !v.sig) $("#stage").innerHTML = `<p class="blank">${esc(e.message)} <a href="#/new">Start a new run</a>.</p>`;
  }
}

/* ------------------------------------------------------------------ router */
function route() {
  clearInterval(S.poll);
  const h = location.hash || "#/new";
  const [path, qs] = h.slice(1).split("?");
  const params = new URLSearchParams(qs || "");
  S.openLane = null; S.showAll = false;
  let m;
  if ((m = path.match(/^\/run\/([\w-]+)$/))) {
    S.view = {kind: "run", id: m[1]};
    $("#stage").innerHTML = `<p class="muted">Loading the run…</p>`;
    tick(); S.poll = setInterval(tick, 2000);
  } else if ((m = path.match(/^\/study\/(.+)$/))) {
    S.view = {kind: "study", id: decodeURIComponent(m[1])};
    $("#stage").innerHTML = `<p class="muted">Loading the recorded run…</p>`;
    tick();
  } else {
    S.view = null; viewNew(params);
  }
  renderRail();
  $("#stage").focus({preventScroll: true});
  window.scrollTo(0, 0);
}
setInterval(() => {   // the elapsed clock moves between polls
  const c = $("#clock");
  if (c && c.dataset.live === "true") c.textContent = dur(+c.dataset.base + (Date.now() - +c.dataset.at) / 1000);
}, 1000);

(async function init() {
  try {
    [S.meta, S.tasks, S.launches] = await Promise.all([api("/api/meta"), api("/api/tasks"), api("/api/launches")]);
  } catch (e) {
    $("#stage").innerHTML = `<p class="blank err">${esc(e.message)}</p>`; return;
  }
  window.addEventListener("hashchange", route);
  route();
  setInterval(refreshRail, 6000);
})();
