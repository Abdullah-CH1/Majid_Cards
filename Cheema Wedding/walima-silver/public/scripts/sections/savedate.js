// ============================================================
//  SAVE THE DATE: a paper scroll between two gold rods. The guest pulls the tassel down,
//  the scroll unrolls and shows the date; then the Save the Date button appears.
//  Wording comes from window.INVITE (scripts/config.js); window.INVITE_CAL is set by invite.js.
// ============================================================
(function () {
  "use strict";
  const sec = document.getElementById("savedate");
  const mount = document.getElementById("sdMount");
  if (!sec || !mount) return;

  const C = window.INVITE || {};
  const T = (k, d) => (C[k] != null && C[k] !== "" ? String(C[k]) : d);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const PAPER_U = 84;      // how far the scroll unrolls, in var(--u) units (keep in step with --sd-p in savedate.css)
  const unit = () => (sec.clientWidth || 390) / 100;

  // ---------- artwork ----------
  function rod(id) {
    return `<svg class="sd-rodsvg" viewBox="0 0 860 52" aria-hidden="true" focusable="false"><defs>
      <linearGradient id="${id}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#565157"/><stop offset=".2" stop-color="#9b969d"/>
        <stop offset=".4" stop-color="#e6e1e7"/><stop offset=".56" stop-color="#c1bcc3"/><stop offset=".8" stop-color="#746f75"/><stop offset="1" stop-color="#484549"/></linearGradient>
      <radialGradient id="${id}s" cx=".36" cy=".3" r=".72"><stop offset="0" stop-color="#f6f2f7"/><stop offset=".28" stop-color="#cdc8ce"/>
        <stop offset=".68" stop-color="#817c83"/><stop offset="1" stop-color="#48454a"/></radialGradient></defs>
      <rect x="46" y="19" width="768" height="14" rx="7" fill="url(#${id}b)"/>
      <g fill="url(#${id}b)"><rect x="41" y="15" width="12" height="22" rx="3"/><rect x="807" y="15" width="12" height="22" rx="3"/>
        <rect x="35" y="18" width="7" height="16" rx="2.5"/><rect x="818" y="18" width="7" height="16" rx="2.5"/></g>
      <g stroke="#48454a" stroke-opacity=".35" stroke-width="1"><path d="M53 16v20M807 16v20M60 20v12M800 20v12"/></g>
      <circle cx="20" cy="26" r="17" fill="url(#${id}s)"/><circle cx="840" cy="26" r="17" fill="url(#${id}s)"/>
      <g fill="#fcf9fd" opacity=".5"><ellipse cx="14" cy="19" rx="5.5" ry="3.2"/><ellipse cx="834" cy="19" rx="5.5" ry="3.2"/></g>
      <rect x="60" y="21.5" width="740" height="2.2" rx="1.1" fill="#fcf9fd" opacity=".35"/></svg>`;
  }

  function tassel() {
    let fringe = "";
    for (let i = 0; i < 17; i++) {
      const t = i / 16, x0 = 21 + t * 18, x1 = 13 + t * 34 + Math.sin(i * 2.3) * 1.2;
      const y1 = 156 + Math.sin(i * 1.7) * 2.5 + (1 - Math.abs(t - .5) * 2) * 3;
      fringe += `<path d="M${x0.toFixed(1)} 104 Q${((x0 + x1) / 2 + Math.sin(i) * .8).toFixed(1)} 132 ${x1.toFixed(1)} ${y1.toFixed(1)}" stroke="${i % 3 === 1 ? "url(#sdTfL)" : "url(#sdTf)"}"/>`;
    }
    return `<svg class="sd-tsvg" viewBox="0 0 60 170" aria-hidden="true" focusable="false"><defs>
      <linearGradient id="sdTc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#656066"/><stop offset=".45" stop-color="#d7d2d8"/><stop offset="1" stop-color="#716c73"/></linearGradient>
      <linearGradient id="sdTf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9b969d"/><stop offset=".6" stop-color="#c0bbc1"/><stop offset="1" stop-color="#746f75"/></linearGradient>
      <linearGradient id="sdTfL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d5d0d6"/><stop offset="1" stop-color="#9c979e"/></linearGradient>
      <radialGradient id="sdTb" cx=".36" cy=".3" r=".75"><stop offset="0" stop-color="#c7b3cf"/><stop offset=".35" stop-color="#7b5f88"/><stop offset=".8" stop-color="#4a3556"/><stop offset="1" stop-color="#2f2038"/></radialGradient>
    </defs>
      <g fill="none" stroke-linecap="round">
        <path d="M30 0 C26 14 34 24 30 36 C26 47 33 54 30 62" stroke="url(#sdTc)" stroke-width="2.4"/>
        <path d="M30 0 C34 14 26 24 30 36 C34 47 27 54 30 62" stroke="#5a565b" stroke-width="1.4" opacity=".7"/>
      </g>
      <ellipse cx="30" cy="63" rx="4.2" ry="2.4" fill="url(#sdTc)"/>
      <circle cx="30" cy="73.5" r="8.6" fill="url(#sdTb)"/>
      <ellipse cx="27" cy="70" rx="2.6" ry="1.7" fill="#fff" opacity=".45"/>
      <path d="M23 86 Q30 80.5 37 86 L40.5 99 Q30 102.5 19.5 99 Z" fill="url(#sdTc)"/>
      <path d="M24.5 88 L22 98 M35.5 88 L38 98 M30 84 V100" stroke="#5a565b" stroke-width=".7" opacity=".45"/>
      <path d="M20 103 L13 155 Q30 163 47 155 L40 103 Z" fill="#817c83" opacity=".55"/>
      <g fill="none" stroke-width="1.5" stroke-linecap="round">${fringe}</g>
      <rect x="19" y="99" width="22" height="6" rx="2" fill="url(#sdTc)"/>
      <path d="M19.5 102h21" stroke="#5a565b" stroke-width=".7" opacity=".5"/></svg>`;
  }

  const hand = `<svg class="sd-hand" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 11.24V7.5C9 6.12 10.12 5 11.5 5S14 6.12 14 7.5v3.74c1.21-.81 2-2.18 2-3.74C16 5.01 13.99 3 11.5 3S7 5.01 7 7.5c0 1.56.79 2.93 2 3.74zm9.84 4.63l-4.54-2.26c-.17-.07-.35-.11-.54-.11H13v-6c0-.83-.67-1.5-1.5-1.5S10 6.67 10 7.5v10.74l-3.43-.72c-.08-.01-.15-.03-.24-.03-.31 0-.59.13-.79.33l-.79.8 4.94 4.94c.27.27.65.44 1.06.44h6.79c.75 0 1.33-.55 1.44-1.28l.75-5.27c.01-.07.02-.14.02-.2 0-.62-.38-1.16-.91-1.38z"/></svg>`;

  const ornament = `<svg class="sd-orn" viewBox="0 0 120 24" aria-hidden="true" focusable="false"><g fill="none" stroke="#645f65" stroke-width="1.1" stroke-linecap="round">
      <path d="M4 12 H38 M82 12 H116"/><path d="M38 12 C46 4 52 4 56 10 M82 12 C74 4 68 4 64 10 M38 12 C46 20 52 20 56 14 M82 12 C74 20 68 20 64 14"/></g>
      <path d="M60 3 L66 12 L60 21 L54 12 Z" fill="#726d74"/><path d="M60 7.5 L63 12 L60 16.5 L57 12 Z" fill="#e9e5ea"/>
      <circle cx="4" cy="12" r="1.6" fill="#726d74"/><circle cx="116" cy="12" r="1.6" fill="#726d74"/></svg>`;

  const calIcon = `<svg class="sd-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
      <rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/></g><path d="M12 12.6l1 2.05 2.25.33-1.63 1.59.39 2.24L12 17.75l-2.01 1.06.39-2.24-1.63-1.59 2.25-.33z" fill="currentColor"/></svg>`;
  const bellIcon = `<svg class="sd-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3.5a5.5 5.5 0 0 0-5.5 5.5v3.6L5 15.5v1h14v-1l-1.5-2.9V9A5.5 5.5 0 0 0 12 3.5zM10 18.5a2 2 0 0 0 4 0" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>`;

  // ---------- markup ----------
  const line = T("saveDateLine", "Nikkah at 1:00 PM · JFC Arena Hall");
  const lineHTML = line.split(/\s+·\s+/).map(s => `<span>${esc(s)}</span>`).join("");
  mount.innerHTML = `
    <header class="sd-head">
      <h2 class="sd-heading">${esc(T("saveDateTitle", "Pull to Reveal"))}</h2>
    </header>
    <div class="sd-stage" style="--open:0">
      <div class="sd-paper" id="sdPaper">
        <div class="sd-content">
          <div class="sd-panel">
            ${ornament}
            <p class="sd-l sd-dayname">${esc(T("dayName", "Tuesday"))}</p>
            <p class="sd-l sd-daynum"><span>${esc(T("dayNum", "22"))}</span></p>
            <p class="sd-l sd-month">${esc(T("monthName", "December"))}</p>
            <p class="sd-l sd-year">${esc(T("year", "2026"))}</p>
            <p class="sd-l sd-line">${lineHTML}</p>
          </div>
        </div>
      </div>
      <div class="sd-rod sd-rod-top">${rod("sdRt")}</div>
      <div class="sd-bottom">
        <div class="sd-rod sd-rod-bot">${rod("sdRb")}</div>
        <button type="button" class="sd-tassel" aria-controls="sdPaper" aria-expanded="false"
          aria-label="${esc(T("saveDateHint", "Drag the tassel down"))}, or press to reveal the date">${tassel()}</button>
      </div>
      <div class="sd-hint" aria-hidden="true"><span class="sd-handwrap">${hand}</span><span class="sd-pill">${esc(T("saveDateHint", "Drag the tassel down"))}</span></div>
    </div>
    <canvas class="sd-confetti" aria-hidden="true"></canvas>`;

  const stage = mount.querySelector(".sd-stage");
  const btn = mount.querySelector(".sd-tassel");
  const lines = Array.from(mount.querySelectorAll(".sd-l"));
  const content = mount.querySelector(".sd-content");

  // ---------- state ----------
  let open = 0, vel = 0, raf = 0, target = null, opened = false, touched = false, thresholds = null, burst = false;

  function measure() {
    const u = unit(), top = content.getBoundingClientRect().top;
    const lead = u * 4.65;   // paper already showing between the rods when closed
    thresholds = lines.map(l => { const r = l.getBoundingClientRect(); return (r.top - top + r.height * 0.75 - lead) / (u * PAPER_U); });
  }
  function render() {
    stage.style.setProperty("--open", Math.max(0, Math.min(open, 1.04)).toFixed(4));
    if (!thresholds) measure();
    lines.forEach((l, i) => l.classList.toggle("in", open >= thresholds[i] - 0.02));
    if (opened && !burst && open > 0.9) { burst = true; if (!reduce) confetti(); }
  }

  // damped spring towards the target (a soft settle with a little overshoot when opening)
  function springTo(to, done) {
    target = to; cancelAnimationFrame(raf);
    if (reduce) { open = to; vel = 0; render(); done && done(); return; }
    const k = to === 1 ? 120 : 180, c = to === 1 ? 15 : 22;
    let last = performance.now();
    const step = now => {
      const dt = Math.min(0.032, (now - last) / 1000); last = now;
      vel += ((to - open) * k - vel * c) * dt;
      open += vel * dt;
      if (to === 0 && open < 0) { open = 0; vel = 0; }
      render();
      if (Math.abs(to - open) < 0.0015 && Math.abs(vel) < 0.02) { open = to; vel = 0; render(); target = null; done && done(); return; }
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }

  function interacted() {
    if (touched) return;
    touched = true; sec.classList.add("sd-touched");
  }

  function reveal() {
    if (opened) return;
    opened = true; interacted();
    btn.setAttribute("aria-expanded", "true");
    btn.setAttribute("aria-label", T("saveDateKicker", "Save the Date") + ": " + [T("dayName", "Tuesday"), T("dayNum", "22"), T("monthName", "December"), T("year", "2026")].join(" "));
    sec.classList.add("sd-opening");
    springTo(1, () => sec.classList.add("sd-open"));
    setTimeout(() => sec.classList.add("sd-open"), reduce ? 0 : 650);
  }

  // ---------- dragging the tassel ----------
  let drag = null, justDragged = false;
  btn.addEventListener("pointerdown", e => {
    if (opened || (e.pointerType === "mouse" && e.button !== 0)) return;
    cancelAnimationFrame(raf); target = null;
    drag = { id: e.pointerId, y: e.clientY, from: open, moved: 0 };
    try { btn.setPointerCapture(e.pointerId); } catch (_) {}
    sec.classList.add("sd-dragging"); interacted();
  });
  btn.addEventListener("pointermove", e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dy = e.clientY - drag.y;
    drag.moved = Math.max(drag.moved, Math.abs(dy));
    let v = drag.from + dy / (unit() * PAPER_U);
    if (v > 1) v = 1 + (v - 1) * 0.25;           // a little give past the end
    open = Math.max(0, v); vel = 0; render();
  });
  function endDrag(e) {
    if (!drag || (e && e.pointerId !== drag.id)) return;
    const moved = drag.moved; drag = null;
    sec.classList.remove("sd-dragging");
    if (moved < 6) { if (open > 0.001) springTo(0); return; }     // a tap: the click handler opens it
    justDragged = true; setTimeout(() => { justDragged = false; }, 60);
    if (open >= 0.4) reveal(); else springTo(0);
  }
  btn.addEventListener("pointerup", endDrag);
  btn.addEventListener("pointercancel", endDrag);
  btn.addEventListener("lostpointercapture", endDrag);
  btn.addEventListener("click", () => {          // tap / click / Enter / Space
    if (justDragged) return;
    if (!opened) reveal();
    else { btn.classList.remove("sd-jiggle"); void btn.offsetWidth; btn.classList.add("sd-jiggle"); }
  });

  // ---------- a gentle tug when the scroll comes into view (and now and then until they try it) ----------
  let tugTimer = 0, visible = false;
  function tug() {
    if (touched || opened || reduce || drag || !visible) return;
    btn.classList.remove("sd-tug"); void btn.offsetWidth; btn.classList.add("sd-tug");
    springTo(0.075, () => setTimeout(() => { if (!touched && !drag) springTo(0); }, 120));
  }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(es => es.forEach(en => {
      visible = en.isIntersecting;
      clearInterval(tugTimer);
      if (visible && !touched) { setTimeout(tug, 500); tugTimer = setInterval(tug, 6500); }
    }), { threshold: 0.6 }).observe(stage);
  }

  // ---------- petals and gold leaf ----------
  function confetti() {
    const cv = mount.querySelector(".sd-confetti");
    const ctx = cv.getContext && cv.getContext("2d"); if (!ctx) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const W = mount.clientWidth, H = Math.min(mount.clientHeight + window.innerHeight * 0.3, window.innerHeight * 1.8);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cv.style.height = H + "px";
    ctx.scale(dpr, dpr);
    const u = unit();
    const sr = stage.getBoundingClientRect(), mr = mount.getBoundingClientRect();
    const oy = sr.top - mr.top;
    const cols = [["#fbfafc", "#d6d0dd"], ["#f1dfe6", "#cfaebd"], ["#d9c9da", "#a88fae"], ["#cfcbe0", "#9a94b4"], ["#ecebf1", "#b4aebf"], ["#dcd8e3", "#958d9f"], ["#f4f2f7", "#aaa3b4"]];   // ivory, blush, mauve, lilac, pearl petal | silver leaf
    const N = 78, parts = [];
    for (let i = 0; i < N; i++) {
      const gold = i % 3 === 0;
      const c = gold ? cols[5 + (i % 2)] : cols[i % 5];
      parts.push({
        x: W * (0.12 + Math.random() * 0.76), y: oy - Math.random() * u * 10 + u * 4,
        vx: (Math.random() - 0.5) * u * 9, vy: -Math.random() * u * 10 - u * 2,
        r: u * (gold ? 0.9 + Math.random() * 0.7 : 1.4 + Math.random() * 1.1),
        rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 5, flip: Math.random() * 6.28, vf: 3 + Math.random() * 4,
        sway: Math.random() * 6.28, gold, c, delay: Math.random() * 0.45
      });
    }
    const t0 = performance.now(), DUR = 4.8;          // they drift further down the page and linger before fading
    let last = t0;
    function frame(now) {
      const t = (now - t0) / 1000, dt = Math.min(0.033, (now - last) / 1000); last = now;
      ctx.clearRect(0, 0, W, H);
      for (const p of parts) {
        if (t < p.delay) continue;
        p.vy += u * 40 * dt; p.vy = Math.min(p.vy, u * (p.gold ? 27 : 22));
        p.vx *= 0.985;
        p.sway += dt * 2.2;
        p.x += (p.vx + Math.sin(p.sway) * u * 3) * dt; p.y += p.vy * dt;
        p.rot += p.vr * dt; p.flip += p.vf * dt;
        const a = Math.max(0, Math.min(1, (DUR - t) / 1.4)) * Math.min(1, (t - p.delay) * 6);
        if (a <= 0) continue;
        ctx.save(); ctx.globalAlpha = a; ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.scale(1, Math.abs(Math.cos(p.flip)) * 0.85 + 0.15);
        ctx.fillStyle = p.c[0]; ctx.strokeStyle = p.c[1]; ctx.lineWidth = Math.max(0.6, u * 0.12);
        ctx.beginPath();
        if (p.gold) { ctx.moveTo(0, -p.r); ctx.lineTo(p.r * 0.75, 0); ctx.lineTo(0, p.r); ctx.lineTo(-p.r * 0.75, 0); ctx.closePath(); }
        else { ctx.moveTo(0, -p.r); ctx.bezierCurveTo(p.r * 0.9, -p.r * 0.6, p.r * 0.7, p.r * 0.7, 0, p.r); ctx.bezierCurveTo(-p.r * 0.7, p.r * 0.7, -p.r * 0.9, -p.r * 0.6, 0, -p.r); }
        ctx.fill(); ctx.stroke(); ctx.restore();
      }
      if (t < DUR) requestAnimationFrame(frame); else ctx.clearRect(0, 0, W, H);
    }
    requestAnimationFrame(frame);
  }

  // ---------- calendar buttons ----------
  function buildActions() {
    const box = document.getElementById("sdActions"); if (!box) return;
    const cal = window.INVITE_CAL || (() => {
      const start = new Date(C.countdownTo);
      const end = new Date(start.getTime() + 3 * 3600 * 1000);
      const title = `${T("eventName", "Wedding")} of ${T("name1", "")} & ${T("name2", "")}`;
      const location = [C.venue, C.place].filter(Boolean).join(", ");
      const st = d => d.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
      const q = new URLSearchParams({ action: "TEMPLATE", text: title, dates: `${st(start)}/${st(end)}`, ctz: "Asia/Karachi", location });
      return { google: `https://calendar.google.com/calendar/render?${q}`, start, end, title, location };
    })();

    // one button: "Save the Date". Apple devices get a calendar file with two reminders at 11:00 AM (Pakistan time),
    // the day before and on the day; everyone else gets the event added straight to Google Calendar.
    const start = cal.start instanceof Date ? cal.start : new Date(cal.start);
    const end = cal.end instanceof Date ? cal.end : new Date(cal.end);
    const btn = document.createElement("a");
    btn.className = "sd-cta"; btn.href = cal.google; btn.target = "_blank"; btn.rel = "noopener";
    btn.innerHTML = `${calIcon}<span>${esc(T("calendarLabel", "Save the Date"))}</span>`;
    box.appendChild(btn);
    const apple = /iPad|iPhone|iPod|Macintosh/.test(navigator.userAgent);
    if (!apple || !Number.isFinite(start.getTime()) || !window.Blob || !window.URL || !URL.createObjectURL) return;
    const st = d => d.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
    const ix = s => String(s || "").replace(/\\/g, "\\\\").replace(/\r?\n/g, "\\n").replace(/([,;])/g, "\\$1");
    const fold = l => { let out = "", s = l; while (s.length > 74) { out += s.slice(0, 74) + "\r\n "; s = s.slice(74); } return out + s; };
    const title = cal.title || `${T("eventName", "Wedding")} of ${T("name1", "")} & ${T("name2", "")}`;
    const desc = [line, cal.location].filter(Boolean).join("\n");
    // 11:00 AM in Pakistan (UTC+5) on the event day, and the same time the day before
    const hhmm = String(C.reminderTime || "11:00").split(":").map(Number);
    const dayOf = new Date(start.getTime() + 5 * 3600e3); dayOf.setUTCHours(hhmm[0] - 5, hhmm[1] || 0, 0, 0);
    const dayBefore = new Date(dayOf.getTime() - 24 * 3600e3);
    const alarm = (when, text) => ["BEGIN:VALARM", "ACTION:DISPLAY", `TRIGGER;VALUE=DATE-TIME:${st(when)}`, `DESCRIPTION:${ix(text)}`, "END:VALARM"];
    const ics = [
      "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Wedding Invitation//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
      "BEGIN:VEVENT",
      `UID:${T("eventName", "wedding").toLowerCase()}-${st(start)}@invitation`, `DTSTAMP:${st(new Date())}`,
      `DTSTART:${st(start)}`, `DTEND:${st(end)}`,
      `SUMMARY:${ix(title)}`, `LOCATION:${ix(cal.location)}`, `DESCRIPTION:${ix(desc)}`,
      ...alarm(dayBefore, "Tomorrow: " + title + " (" + line + ")"),
      ...alarm(dayOf, "Today: " + title + " (" + line + ")"),
      "END:VEVENT", "END:VCALENDAR", ""
    ].map(fold).join("\r\n");
    btn.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar;charset=utf-8" }));
    btn.removeAttribute("target"); btn.download = T("eventName", "wedding").toLowerCase() + ".ics";
  }
  buildActions();

  // ---------- keep the line thresholds right ----------
  const remeasure = () => { thresholds = null; render(); };
  window.addEventListener("resize", remeasure);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(remeasure);
  render();
})();
