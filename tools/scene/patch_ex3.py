"""예문 3개 · 그림 빼기 · 음절/뜻 풀이 합치기 · 성조 규칙 색 · 휴대폰 자동 스크롤
python3 tools/scene/patch_ex3.py www/index.html  (한 번만 적용)"""
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
assert "function sylGroups" not in s, "이미 적용됨"

def rep(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ("못 찾음", old[:80])
    s = s.replace(old, new, cnt)

# ---------- 카드: 음절 줄 + 한글 발음 + 조각 → 하나로 ----------
a = s.index('    <div class="fsy">'); b = s.index('    ${exBlock(w.th)}')
s = s[:a] + '''    ${sylGroups(w)}
    <div class="fko ${S.recall ? "hide" : ""}" id="ko">${esc(w.ko)}</div>
''' + s[b:]

helper = r'''/* 음절마다 태국어·발음·성조·규칙을 한 번씩, 그 아래 괄호로 낱말 뜻을 끝까지 풀어서 */
const MORPH = {};   // 낱말 → [[조각, 음절 수, 뜻], ...]  (조각도 다시 MORPH에 있으면 더 풀어요)
function ruleCls(t){
  if (/\+생$/.test(t)) return "rg0";
  if (/^저/.test(t)) return /\+(엑|토)$/.test(t) ? "rgR" : /사\(짧\)/.test(t) ? "rgP" : /사\(길\)/.test(t) ? "rgB" : "rg0";
  return /\+사$/.test(t) ? "rgG" : "rgV";
}
const RLEG = `<div class="rleg"><span class="rgR">저+엑·토</span><span class="rgP">저+사(짧)</span><span class="rgB">저+사(길)</span><span class="rgG">중·고+사</span><span class="rgV">중·고+기호</span><span class="rg0">생음</span></div>`;
function sylGroups(w){
  const gl = th => (BYTH.get(th) || GLOSS[th] || {}).ko || "";
  const P = w.p ? w.p.map((th, i) => ({th, n: (w.pn && w.pn[i]) || 1, ko: (w.pk && w.pk[i]) || gl(th)}))
                : [{th: w.th, n: w.s.length, ko: w.ko, root: true}];
  const brs = [];   // [level, c0, c1, ko]
  const tree = (th, n, ko, c0, root) => {   // 반환: 이 낱말 괄호의 층
    const sub = MORPH[th]; let lv = 1;
    if (sub && sub.length > 1 && sub.reduce((a, x) => a + x[1], 0) === n) {
      let c = c0; lv = 0; for (const [t2, n2, k2] of sub) { lv = Math.max(lv, tree(t2, n2, k2, c)); c += n2; } lv++;
    }
    if (!root) brs.push([lv, c0, c0 + n, ko]);
    return lv;
  };
  let col = 1, pos = 0; const cells = [];
  P.forEach((p, pi) => {
    if (pi) { cells.push(`<span class="splus" style="grid-column:${col};grid-row:1">+</span>`); col++; }
    const c0 = col;
    for (let i = pos; i < pos + p.n && i < w.s.length; i++, col++) {
      const r = TRULE(w.s[i]); const ex = r && String(r.tone) !== w.t[i];
      cells.push(`<span class="sc" style="grid-column:${col};grid-row:1"><b class="th">${esc(w.s[i])}</b><span class="sk">${esc(w.kr[i] || "")}${mark(w.t[i])}</span><em>${ex ? '<u class="exb">예외</u> ' : ""}${TN[w.t[i]]}</em>${r ? `<i class="${ruleCls(r.r)}">${r.r}</i>` : ""}</span>`);
    }
    tree(p.th, p.n, p.ko, c0, p.root); pos += p.n;
  });
  const bh = brs.map(([lv, a, b, ko]) => `<div class="smg${lv > 1 ? " smg2" : ""}" style="grid-row:${lv + 1};grid-column:${a}/${b}">${esc(ko)}</div>`).join("");
  return `<div class="sgs ${S.recall ? "hide" : ""}" id="parts" style="grid-template-columns:repeat(${Math.max(1, col - 1)},auto)">${cells.join("")}${bh}</div>${RLEG}${w.x ? `<div class="xnote">⚠ ${esc(w.x)}</div>` : ""}`;
}
'''
rep('function card(w){', helper + 'function card(w){')

# ---------- 예문: 여러 개 ----------
a = s.index('function exBlock(th){'); b = s.index('/* ---------- 화면 ---------- */')
s = s[:a] + r'''const exList = th => { const e = EX[th]; return !e ? [] : Array.isArray(e) ? e : [e]; };
function exBlock(th){
  const L = exList(th); if (!L.length) return `<div class="exs" id="exs" data-th="${esc(th)}"></div>`;
  const one = (e, k) => { const pr = e.T.filter(t => t[1].length).map(t => { const s = t[1].map((x, i) => x + mark(t[2][i])).join(""); return t[3] ? `<b class="tk">${s}</b>` : `<span class="tk">${s}</span>`; }).join(" ");
    return `<div class="exi" data-n="${k}"><div class="exn">${k + 1}</div><div class="exc"><div class="ex th" data-exa="${k}">${e.h}</div><div class="ep">${pr}</div>
      <div class="ek ${S.recall ? "hide" : ""}">${esc(e.k)}</div></div><div class="exbt"><button data-exa="${k}" aria-label="${k + 1}번 예문 태국어 듣기">🔊<small>태</small></button><button data-exb="${k}" aria-label="${k + 1}번 예문 한국어 듣기">🔊<small>한</small></button></div></div>`; };
  return `<div class="exs" id="exs" data-th="${esc(th)}"><span class="el">예문 ${L.length}개</span>${L.map(one).join("")}</div>`;
}
/* 지금 읽는 예문 표시 + 휴대폰에서는 그쪽으로 화면 옮기기 (n = -1 이면 단어 쪽, 맨 위로) */
function exFocus(n, part){
  app.querySelectorAll(".exi").forEach(x => { const on = +x.dataset.n === n; x.classList.toggle("on", on); x.classList.toggle("ko", on && part === "ko"); });
  if (part === "ko") app.querySelector(`.exi[data-n="${n}"] .ek`)?.classList.remove("hide");
  const el = n < 0 ? app.querySelector("#flash") : app.querySelector(`.exi[data-n="${n}"]`); if (!el) return;
  const r = el.getBoundingClientRect(), vh = innerHeight;
  if (n < 0) { if (r.top < 0 || r.top > vh * .3) scrollTo({top: Math.max(0, scrollY + r.top - 8), behavior: "smooth"}); }
  else if (r.top < 0 || r.bottom > vh - 70) scrollTo({top: Math.max(0, scrollY + r.top - (vh - r.height) / 2), behavior: "smooth"});
}

''' + s[b:]

# 소리
rep('function playExTh(th, sp){ const e = EX[th];', 'function playExTh(th, sp, n){ const e = exList(th)[n || 0];')
rep('function playExKo(th, sp){ const e = EX[th];', 'function playExKo(th, sp, n){ const e = exList(th)[n || 0];')

# 클릭
rep('''  app.onclick = e => { const t = e.target.closest("#exa, #exth, #exb2"); if (!t) return; e.stopPropagation();
    if (t.id === "exb2") { app.querySelector("#exk")?.classList.remove("hide"); one(playExKo)(); } else one(playExTh)(); };''',
'''  app.onclick = e => { const t = e.target.closest("[data-exa], [data-exb]"); if (!t) return; e.stopPropagation();
    if (t.dataset.exb != null) { const n = +t.dataset.exb; exFocus(n, "ko"); one((th, sp) => playExKo(th, sp, n))(); } else { const n = +t.dataset.exa; exFocus(n, "th"); one((th, sp) => playExTh(th, sp, n))(); } };''')
rep('const one = f => () => { if (PL && PL.playing) { PL.playing = false; stop(true); renderPlay(); }', 'const one = f => () => { if (PL && PL.playing) { PL.playing = false; stop(true); const y = scrollY; renderPlay(); scrollTo(0, y); }')

# 웹 재생 (듣기)
rep('''    if (S.exPlay && EX[w.th]) for (let r = 0; r < (S.exRep || 1); r++) {
      await wait(300 / sp); if (my !== PL.token) return;
      app.querySelector("#exa")?.classList.add("on"); const e0 = performance.now();
      await playExTh(w.th, sp); if (my !== PL.token) return;
      app.querySelector("#exa")?.classList.remove("on"); if (S.shadow) { await wait(shadowMs(e0, sp)); if (my !== PL.token) return; }
      if (S.exPlay === 2) { await wait(250 / sp); if (my !== PL.token) return;
        app.querySelector("#exk")?.classList.remove("hide"); app.querySelector("#exb2")?.classList.add("on");
        await playExKo(w.th, Math.min(sp, 1.5)); if (my !== PL.token) return;
        app.querySelector("#exb2")?.classList.remove("on"); }
    }''',
'''    if (S.exPlay) for (let n = 0; n < exList(w.th).length; n++) for (let r = 0; r < (S.exRep || 1); r++) {
      await wait(300 / sp); if (my !== PL.token) return;
      exFocus(n, "th"); const e0 = performance.now();
      await playExTh(w.th, sp, n); if (my !== PL.token) return;
      if (S.shadow) { await wait(shadowMs(e0, sp)); if (my !== PL.token) return; }
      if (S.exPlay === 2) { await wait(250 / sp); if (my !== PL.token) return;
        exFocus(n, "ko");
        await playExKo(w.th, Math.min(sp, 1.5), n); if (my !== PL.token) return; }
    }
    exFocus(-2);''')
# 말하기 모드
rep('''  if (S.exPlay && EX[w.th]) for (let r = 0; r < (S.exRep || 1); r++) {
    const t0 = performance.now(); app.querySelector("#exa")?.classList.add("on");
    await playExTh(w.th, sp); if (!live()) return false; app.querySelector("#exa")?.classList.remove("on");
    await wait(S.shadow ? shadowMs(t0, sp) : 300 / sp); if (!live()) return false;
    if (S.exPlay === 2) { app.querySelector("#exk")?.classList.remove("hide"); await playExKo(w.th, Math.min(sp, 1.5)); if (!live()) return false; await wait(300 / sp); }
  }''',
'''  if (S.exPlay) for (let n = 0; n < exList(w.th).length; n++) for (let r = 0; r < (S.exRep || 1); r++) {
    const t0 = performance.now(); exFocus(n, "th");
    await playExTh(w.th, sp, n); if (!live()) return false;
    await wait(S.shadow ? shadowMs(t0, sp) : 300 / sp); if (!live()) return false;
    if (S.exPlay === 2) { exFocus(n, "ko"); await playExKo(w.th, Math.min(sp, 1.5), n); if (!live()) return false; await wait(300 / sp); }
  }''')
rep('if (S.exPlay && EX[w.th]) for', 'if (S.exPlay && exList(w.th).length) for', 0) if False else None

# 네이티브: 예문 여러 개를 줄바꿈으로 이어서
rep('''ex: (EX[w.th] && EX[w.th].a) || "", exk: (EX[w.th] && EX[w.th].ka) || "", exkt: (EX[w.th] && EX[w.th].k) || ""}));''',
'''ex: exList(w.th).map(e => e.a || "").join("\\n"), exk: exList(w.th).map(e => e.ka || "").join("\\n"), exkt: exList(w.th).map(e => e.k || "").join("\\n")}));''')
rep('''    const a = app.querySelector("#exa"), b = app.querySelector("#exb2");
    if (d.part === "th") { a?.classList.add("on"); b?.classList.remove("on"); }
    else { a?.classList.remove("on"); b?.classList.add("on"); app.querySelector("#exk")?.classList.remove("hide"); }''',
'''    exFocus(d.n || 0, d.part === "th" ? "th" : "ko");''')
rep('''app.querySelector("#parts")?.classList.remove("hide"); app.querySelector("#exk")?.classList.remove("hide"); }, 1000 / S.speed);''',
'''app.querySelector("#parts")?.classList.remove("hide"); app.querySelectorAll(".ek").forEach(x => x.classList.remove("hide")); }, 1000 / S.speed);''')
rep('''app.querySelector("#ko")?.classList.remove("hide"); app.querySelector("#parts")?.classList.remove("hide"); app.querySelector("#exk")?.classList.remove("hide"); }''',
'''app.querySelector("#ko")?.classList.remove("hide"); app.querySelector("#parts")?.classList.remove("hide"); app.querySelectorAll(".ek").forEach(x => x.classList.remove("hide")); }''')

# 새 단어로 넘어가면 맨 위로 (재생 중)
rep('''function renderPlay(){
  vtop();''', '''function renderPlay(){
  vtop(); if (PL && PL.playing && PL.lastI !== PL.i) { PL.lastI = PL.i; scrollTo(0, 0); }''')

# 그림 빼기
rep('function scImg(th){ const sp', 'function scImg(th){ return ""; const sp')
rep('function scRefresh(){ const b', 'function scRefresh(){ return; const b')
rep('  loadSc(c);\n  return EXL[c]', '  return EXL[c]')

# 휴대폰은 화면에 억지로 맞추지 않고 스크롤 (글씨 줄이기 끔)
rep('function fitFlash(){ const f = app.querySelector("#flash"), c = app.querySelector(".ctrl"); if (!f || !c || view !== "play") return;',
    'function fitFlash(){ const f = app.querySelector("#flash"), c = app.querySelector(".ctrl"); if (!f || !c || view !== "play") return; f.classList.remove("fit1", "fit2", "fit3"); return;')
# 긴 단어는 풀이 줄을 칸에 맞게 줄이기
rep("  while (e.scrollWidth > box && f > 18) { f -= 2; e.style.fontSize = f + \"px\"; } }",
    "  while (e.scrollWidth > box && f > 18) { f -= 2; e.style.fontSize = f + \"px\"; }\n  const g = app.querySelector(\".sgs\"); if (g) { g.style.zoom = \"\"; const gc = getComputedStyle(g.parentElement).gridTemplateColumns; const tab = matchMedia(\"(orientation:landscape) and (min-width:960px) and (min-height:540px)\").matches; const gb = (tab && gc && gc !== \"none\" ? parseFloat(gc) : g.parentElement.clientWidth - 24) - 16; const k = gb / g.scrollWidth; if (k < 1) g.style.zoom = Math.max(.55, k).toFixed(3); } }")

# 아는 단어 고르기 화면: 답하기 전엔 풀이 뜻·예문 가리기
rep('''c = A ? c.replace(/class="parts[^"]*"/, 'class="parts"').replace(/class="ek[^"]*"/, 'class="ek"') : c.replace(/<div class="(parts|exs)[\\s\\S]*$/, "</div>");''',
    '''c = A ? c.replace(/class="sgs[^"]*"/, 'class="sgs"').replace(/class="ek[^"]*"/g, 'class="ek"') : c.replace(/class="sgs[^"]*"/, 'class="sgs hide"').replace(/<div class="exs[\\s\\S]*$/, "</div>");''')

# 설명 줄
rep('<p class="rlegend">중·고·저 = 자음 종류 · 생 = 끄는 소리 · 사 = 끊는 소리 (짧/길 = 모음 길이)<br>',
    '<p class="rlegend">중·고·저 = 자음 종류 · 생 = 끄는 소리 · 사 = 끊는 소리 (짧/길 = 모음 길이)<br>색: <b style="color:#dc2626">빨강</b> 저+엑·토 · <b style="color:#db2777">분홍</b> 저+사(짧)=3성 · <b style="color:#2563eb">파랑</b> 저+사(길)=2성 · <b style="color:#15803d">초록</b> 중·고+사=1성 · <b style="color:#7c3aed">보라</b> 중·고+기호<br>')

# ---------- CSS ----------
css_phone = r'''
/* 음절·뜻 풀이 (휴대폰 기본) */
.sgs{display:grid;justify-content:center;align-items:start;gap:2px 10px;margin:6px auto 2px}
.sc{display:flex;flex-direction:column;align-items:center;line-height:1.2}
.sc b{font-size:1.15rem;font-weight:700;color:var(--fg);line-height:1.45}
.sc .sk{font-size:1.15rem;font-weight:700}
.sc em{font-style:normal;font-weight:700;color:var(--tone);font-size:.8rem;margin-top:1px}
.sc i{font-style:normal;font-weight:700;font-size:.8rem;white-space:nowrap;margin-top:1px}
.sc i.rg0,.rleg .rg0{color:var(--muted);font-weight:600}
.sc i.rgR,.sc i.rgP,.sc i.rgB{color:#fff;border-radius:6px;padding:0 5px;margin-top:2px}
.rgR{background:#dc2626}.rgP{background:#db2777}.rgB{background:#2563eb}
.sc i.rgG,.rleg .rgG{color:#15803d}.sc i.rgV,.rleg .rgV{color:#7c3aed}
.smg{margin:5px 2px 0;border-top:2px solid var(--accent);padding-top:2px;color:var(--accent);font-weight:700;font-size:.85rem;text-align:center;position:relative;white-space:nowrap;transition:opacity .2s}
.smg::before,.smg::after{content:"";position:absolute;top:-6px;width:2px;height:6px;background:var(--accent)}
.smg::before{left:0}.smg::after{right:0}
.smg2{margin-top:8px;color:#9a3412;border-top-color:#9a3412}.smg2::before,.smg2::after{background:#9a3412}
.sgs.hide .smg{opacity:0}
.splus{align-self:center;font-weight:700;color:var(--muted);font-size:1rem}
.rleg{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 5px;margin-top:6px;font-size:.66rem;font-weight:700}
.rleg span{padding:0 6px;border-radius:6px}.rleg .rgR,.rleg .rgP,.rleg .rgB{color:#fff}
.rleg .rgG,.rleg .rgV,.rleg .rg0{border:1.5px solid currentColor}
.flash.hp .sc .sk,.flash.hp .sc em,.flash.hp .sc i,.flash.hp .sc .tn{visibility:hidden}
.flash.sp .sgs,.flash.sp .rleg{visibility:hidden}
.exs .el{display:table;margin:0;text-align:left}
.exi{display:grid;grid-template-columns:auto 1fr auto;gap:8px;align-items:center;text-align:left;background:var(--bg);border:2px solid var(--line);border-radius:12px;padding:6px 8px;margin-top:6px;transition:border-color .2s,box-shadow .2s;scroll-margin:70px}
.exi.on{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-soft)}
.exn{width:24px;height:24px;border-radius:50%;background:var(--line);color:var(--fg);font-weight:700;display:grid;place-items:center;font-size:.85rem}
.exi.on .exn{background:var(--accent);color:var(--accent-fg)}
.exi .ex{font-size:1.2rem;line-height:1.4;text-align:left}.exi .ex b{color:var(--accent);white-space:nowrap}
.exi .ep{font-size:.78rem;line-height:1.4;color:var(--muted);text-align:left}.exi .ep b{color:var(--fg)}
.exi .ek{font-size:.95rem;line-height:1.35;font-weight:700;text-align:left}
.tk{white-space:nowrap}
.exbt{display:flex;flex-direction:column;gap:4px}
.exbt button{border:1.5px solid var(--line);background:var(--card);border-radius:8px;padding:1px 4px;font-size:.8rem;display:flex;gap:2px;align-items:center}
.exbt small{font-size:.7rem;font-weight:700;color:var(--muted)}
.flash.hp .exi .ep{visibility:hidden}
'''
rep('@media (orientation:landscape) and (min-width:960px) and (min-height:540px){', css_phone + '@media (orientation:landscape) and (min-width:960px) and (min-height:540px){')

css_tab = r'''
.flash{grid-template-columns:minmax(0,.78fr) minmax(0,1.4fr);padding:18px 26px 14px}
.fth,.flash.fit1 .fth{font-size:4rem;margin-top:20px}
.sgs{gap:4px 18px;margin:14px auto 6px}
.sc b{font-size:1.7rem}.sc .sk{font-size:1.6rem}.sc em{font-size:1.05rem;margin-top:2px}.sc i{font-size:1.05rem}
.sc i.rgR,.sc i.rgP,.sc i.rgB{border-radius:7px;padding:0 7px;margin-top:3px}
.smg{margin-top:6px;border-top-width:2.5px;padding-top:3px;font-size:1.15rem}
.smg::before,.smg::after{top:-8px;width:2.5px;height:8px}
.smg2{margin-top:12px}
.splus{font-size:1.4rem}
.rleg{gap:6px 10px;margin-top:16px;font-size:.95rem}.rleg span{padding:1px 8px;border-radius:7px}
.fko,.flash.fit1 .fko{font-size:2.6rem;line-height:1.3;margin-top:10px}
.exs{justify-content:center;gap:8px;padding:0 0 0 24px}
.exs .el{align-self:flex-start;font-weight:700;color:var(--muted)}
.exi{gap:10px;border-radius:14px;padding:7px 12px;margin-top:0}
.exn{width:30px;height:30px;font-size:1.05rem}
.exi .ex,.flash.fit3 .exi .ex{font-size:1.5rem;line-height:1.35}
.exi .ep,.flash.fit2 .exi .ep{font-size:.95rem;line-height:1.4}
.exi .ek{font-size:1.2rem;line-height:1.35}
.exbt{gap:6px}.exbt button{border-radius:10px;padding:2px 8px;font-size:.95rem}.exbt small{font-size:.85rem}
'''
rep('.hph{display:none}\n.ctrl{grid-column:1!important', css_tab + '.hph{display:none}\n.ctrl{grid-column:1!important')

open(p, "w", encoding="utf-8").write(s)
print("ok")
