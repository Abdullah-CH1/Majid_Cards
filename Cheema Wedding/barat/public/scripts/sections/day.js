// ============================================================
//  "The Day": order of the day between embossed ivory drapes.
//  The drapes are drawn in SVG to fit the page; the timeline is
//  built from INVITE.schedule and draws itself as you scroll.
// ============================================================
(function () {
  "use strict";
  var C = window.INVITE || {};
  var mount = document.getElementById("dayMount");
  var sec = document.getElementById("day");
  if (!mount || !sec) return;

  var NS = "http://www.w3.org/2000/svg";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var schedule = Array.isArray(C.schedule) && C.schedule.length ? C.schedule : [
    { label: "Nikkah", time: "1:00 PM", note: "The marriage ceremony" },
    { label: "Lunch", time: "2:00 PM", note: "Please stay and dine with us" }
  ];

  // ---------- tiny line icons (24 x 24, stroked) ----------
  var ICONS = {
    // two interlocking rings with a small stone
    rings: '<circle cx="9" cy="14.2" r="5.4"/><circle cx="15" cy="14.2" r="5.4"/><path d="M7.6 6.4 9 4.6l1.4 1.8L9 8.2z"/>',
    // crescent and star
    crescent: '<path d="M15.6 4.6a8 8 0 1 0 3.9 14.2A6.6 6.6 0 0 1 15.6 4.6z"/><path d="m18.2 7.4.55 1.3 1.4.1-1.08.9.35 1.37-1.22-.75-1.2.75.34-1.37-1.07-.9 1.4-.1z"/>',
    // plate with fork and knife
    dine: '<circle cx="12" cy="12.5" r="5.6"/><circle cx="12" cy="12.5" r="3.4"/><path d="M3.4 4.5v4.2c0 1 .7 1.6 1.4 1.6s1.4-.6 1.4-1.6V4.5M4.8 4.5V20"/><path d="M19.6 20V4.5c-1.5.8-2.2 2.8-2.2 5.2 0 1.4.6 2.2 2.2 2.4"/>',
    // a small teacup
    cup: '<path d="M5 9h11v4.5a5.5 5.5 0 0 1-11 0z"/><path d="M16 10.4h1.4a2.2 2.2 0 0 1 0 4.4H15.7"/><path d="M4 21h13"/><path d="M9 6.6c0-1 1-1.2 1-2.2M12 6.6c0-1 1-1.2 1-2.2"/>',
    // camera
    photo: '<rect x="3.5" y="7.5" width="17" height="11.5" rx="1.6"/><circle cx="12" cy="13.2" r="3.4"/><path d="M8.6 7.5 10 5h4l1.4 2.5"/>',
    // a leaf sprig (any other item)
    leaf: '<path d="M12 21V8.5"/><path d="M12 12.5C8.4 12.6 6.3 10.2 6.2 6.6c3.6 0 5.8 2.3 5.8 5.9z"/><path d="M12 16.4c3.6.1 5.7-2.3 5.8-5.9-3.6 0-5.8 2.3-5.8 5.9z"/><path d="M12 8.5c-1.6-1.4-1.6-3.6 0-5.2 1.6 1.6 1.6 3.8 0 5.2z"/>'
  };
  function iconFor(item) {
    if (item.icon && ICONS[item.icon]) return item.icon;
    var s = (item.label || "").toLowerCase();
    if (/nik(k)?a|nikah|ring|ceremony|wedding|shaadi/.test(s)) return "rings";
    if (/lunch|dinner|dine|meal|feast|walima|food|breakfast/.test(s)) return "dine";
    if (/tea|coffee|dessert|refresh|chai/.test(s)) return "cup";
    if (/photo|picture|portrait/.test(s)) return "photo";
    if (/rukhsat|prayer|dua|namaz|maghrib|asr/.test(s)) return "crescent";
    return "leaf";
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  // ---------- markup ----------
  var page = el("div", "day-page");
  var svg = document.createElementNS(NS, "svg");
  svg.setAttribute("class", "day-drapes");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  svg.setAttribute("preserveAspectRatio", "none");
  page.appendChild(svg);

  var inner = el("div", "day-inner");
  var head = el("header", "day-head");
  var title = el("h2", "day-title", C.dayTitle || "The Day");
  var sub = el("p", "day-sub", C.daySub || "A day to celebrate, from the Nikkah to lunch together");
  var rule = el("div", "day-rule");
  rule.setAttribute("aria-hidden", "true");
  rule.innerHTML = '<i></i><b></b><i></i>';
  head.appendChild(title); head.appendChild(sub); head.appendChild(rule);
  if (C.dateText) { var dt = el("p", "day-date", C.dateText); head.appendChild(dt); }
  inner.appendChild(head);

  var tl = el("div", "day-tl");
  tl.style.setProperty("--n", schedule.length);
  if (schedule.length >= 4) tl.classList.add("day-tl--long");
  var track = el("div", "day-line");
  track.setAttribute("aria-hidden", "true");
  var ink = el("div", "day-line-ink");
  track.appendChild(ink);
  tl.appendChild(track);
  var list = el("ol", "day-list");
  var items = schedule.map(function (it, i) {
    var li = el("li", "day-item");
    li.style.setProperty("--i", i);
    var left = el("div", "day-when");
    var ic = document.createElementNS(NS, "svg");
    ic.setAttribute("class", "day-icon");
    ic.setAttribute("viewBox", "0 0 24 24");
    ic.setAttribute("aria-hidden", "true");
    ic.innerHTML = ICONS[iconFor(it)];
    left.appendChild(ic);
    if (it.time) left.appendChild(el("p", "day-time", it.time));
    var mark = el("span", "day-mark");
    mark.setAttribute("aria-hidden", "true");
    var right = el("div", "day-what");
    var ev = el("h3", "day-event", it.label || "");
    // a long single word (e.g. "Photographs") is set a little smaller so it fits beside the line
    var longest = (it.label || "").split(/\s+/).reduce(function (m, w) { return Math.max(m, w.length); }, 0);
    if (longest > 8) ev.classList.add("day-event--long");
    right.appendChild(ev);
    if (it.note) right.appendChild(el("p", "day-note", it.note));
    li.appendChild(left); li.appendChild(mark); li.appendChild(right);
    list.appendChild(li);
    return li;
  });
  tl.appendChild(list);
  inner.appendChild(tl);

  page.appendChild(inner);
  mount.appendChild(page);

  // ---------- drapes ----------
  // Coordinates: the page is 100 wide and (100 * h / w) tall, so 1 unit = 1% of the column (= var(--u)).
  function f2(n) { return Math.round(n * 100) / 100; }
  function smooth(a, b, t) { t = Math.max(0, Math.min(1, (t - a) / (b - a))); return t * t * (3 - 2 * t); }

  function drape(H, side, uid) {
    // left drape geometry; the right one is the same shape mirrored (x -> 100 - x)
    var yT = Math.min(H * 0.56, H - 40);      // tie-back height
    var E0 = 24, ET = 8.6, EB = 15.5, O = -4; // inner edge at top / tie / bottom, outer edge (off screen)
    var N = 9;                                 // folds
    var mx = side === "l" ? function (x) { return x; } : function (x) { return 100 - x; };

    // fixed pseudo-random numbers so the folds are irregular but the same on every visit
    var seed = side === "l" ? 7 : 7;
    function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
    var F = [0], acc = 0, widths = [];
    for (var q = 0; q < N; q++) { var wq = 0.7 + rnd() * 0.75; widths.push(wq); acc += wq; }
    for (q = 0; q < N; q++) F.push(F[q] + widths[q] / acc);
    var depth = []; for (q = 0; q <= N; q++) depth.push(0.6 + rnd() * 0.55);

    function edge(y) {
      if (y <= yT) {
        var t = Math.max(0, y) / yT;
        return ET + (E0 - ET) * Math.pow(1 - Math.pow(t, 2.4), 0.55);
      }
      var u = (y - yT) / (H - yT);
      // below the tie the cloth swells out again, then falls straight with a slight flare at the hem
      return ET + (EB - ET) * Math.pow(Math.sin(Math.min(1, u * 1.6) * Math.PI / 2), 0.62) + 1.1 * smooth(0.55, 1, u);
    }
    // fold k (0..N, may be fractional) position at height y
    function frac(k) {
      var a = Math.floor(k), b = Math.min(N, a + 1), t = k - a;
      return F[Math.max(0, a)] * (1 - t) + F[b] * t;
    }
    function fold(k, y) {
      var e = edge(y), w = e - O, f = frac(k);
      // folds bunch towards the inner edge above the tie, and fan out evenly below it
      var g = Math.pow(f, 0.85 + 0.2 * smooth(yT - 6, yT + 30, y));
      var wob = Math.sin(k * 2.3 + y * 0.018) * 0.1 * w / N * (k > 0 && k < N ? 1 : 0);
      return O + g * w + wob;
    }
    var STEP = 3, ys = [];
    for (var y = -6; y < H + 6; y += STEP) ys.push(y);
    ys.push(H + 6);

    // a polygon around fold k, `wf` = width as a fraction of the local fold spacing, shifted by `sh` (fraction)
    function band(k, wf, sh, y0, y1) {
      var L = [], R = [];
      ys.forEach(function (y) {
        if (y < y0 || y > y1) return;
        var e = edge(y), sp = (e - O) / N;
        var c = fold(k, y) + sh * sp, hw = wf * sp / 2;
        L.push(f2(mx(c - hw)) + "," + f2(y));
        R.unshift(f2(mx(c + hw)) + "," + f2(y));
      });
      return '<polygon points="' + L.concat(R).join(" ") + '"/>';
    }
    // the curtain outline
    var outline = [];
    ys.forEach(function (y) { outline.push(f2(mx(edge(y))) + "," + f2(y)); });
    var outPts = f2(mx(O)) + "," + f2(H + 6) + " " + f2(mx(O)) + ",-6 " + outline.join(" ");
    function edgePath(dx) {
      return "M" + ys.map(function (y) { return f2(mx(edge(y)) + dx) + " " + f2(y); }).join(" L");
    }

    var id = "dp" + side + uid;
    var s = "";
    s += '<clipPath id="' + id + 'c"><polygon points="' + outPts + '"/></clipPath>';
    // soft cast shadow of the curtain on the paper (light from the top left)
    s += '<polygon class="dp-cast" points="' + outPts + '" filter="url(#dBlurL' + uid + ')" transform="translate(' + (side === "l" ? 1.1 : 0.35) + ' 1.2)"/>';
    s += '<g clip-path="url(#' + id + 'c)">';
    s += '<polygon class="dp-cloth" points="' + outPts + '"/>';
    // shading: the deep valleys between folds, then the soft lit ridges (offset to the upper left)
    s += '<g class="dp-valley" filter="url(#dBlurM' + uid + ')">';
    for (var k = 1; k <= N; k++) s += band(k - 0.5, 0.55, 0.16, -6, H + 6).replace("<polygon", '<polygon opacity="' + f2(depth[k] * 0.8) + '"');
    s += '</g>';
    s += '<g class="dp-ridge" filter="url(#dBlurM' + uid + ')">';
    for (k = 0; k < N; k++) s += band(k, 0.42, -0.1, -6, H + 6).replace("<polygon", '<polygon opacity="' + f2(Math.min(1, depth[k])) + '"');
    s += '</g>';
    // crisp hairline highlights on the crest of each fold
    s += '<g class="dp-crest" filter="url(#dBlurS' + uid + ')">';
    for (k = 1; k < N; k++) s += band(k, 0.07, -0.2, -6, H + 6);
    s += '</g>';
    // the fabric is pinched at the tie: darker just above and below it
    s += '<ellipse class="dp-pinch" cx="' + f2(mx(ET * 0.45)) + '" cy="' + f2(yT) + '" rx="' + (ET + 3) + '" ry="9" filter="url(#dBlurL' + uid + ')"/>';
    // the cloth blouses softly over the cord: a lit swell above it, a deep crease just under it
    s += '<ellipse class="dp-swell" cx="' + f2(mx(ET * 0.55)) + '" cy="' + f2(yT - 5) + '" rx="' + f2(ET * 0.9) + '" ry="4.6" filter="url(#dBlurL' + uid + ')"/>';
    s += '<ellipse class="dp-crease" cx="' + f2(mx(ET * 0.5)) + '" cy="' + f2(yT + 1.6) + '" rx="' + f2(ET + 1) + '" ry="1.5" filter="url(#dBlurM' + uid + ')"/>';
    // a soft shade along the turned inner edge (its hem) and a lit rim
    s += '<path class="dp-hem" d="' + edgePath(side === "l" ? -1.1 : 1.1) + '" filter="url(#dBlurS' + uid + ')"/>';
    s += '</g>';
    s += '<path class="dp-rim ' + (side === "l" ? "dp-rim-dark" : "dp-rim-lit") + '" d="' + edgePath(0) + '"/>';

    // tie-back: a twisted cord around the gathered fabric, a knot and a tassel
    var cy = yT, x1 = mx(-1), x2 = mx(ET + 1.4);
    var bend = 1.6;
    var cord = "M" + f2(x1) + " " + f2(cy - 0.6) + " Q" + f2((x1 + x2) / 2) + " " + f2(cy + bend) + " " + f2(x2) + " " + f2(cy - 0.2);
    s += '<g class="dp-tie" filter="url(#dEmb' + uid + ')">';
    s += '<path class="dp-cord" d="' + cord + '"/>';
    s += '<path class="dp-twist" d="' + cord + '"/>';
    var kx = x2, ky = cy - 0.2;
    // the knot, a short hanging cord and the tassel head, neck and skirt
    s += '<path class="dp-hang" d="M' + f2(kx) + ' ' + f2(ky) + ' C' + f2(kx + (side === "l" ? 0.8 : -0.8)) + ' ' + f2(ky + 3) + ' ' + f2(kx) + ' ' + f2(ky + 5) + ' ' + f2(kx) + ' ' + f2(ky + 7) + '"/>';
    s += '<circle class="dp-knot" cx="' + f2(kx) + '" cy="' + f2(ky) + '" r="1.55"/>';
    var tx = kx, ty = ky + 7;
    s += '<path class="dp-thead" d="M' + f2(tx - 1.2) + ' ' + f2(ty + 0.4) + ' C' + f2(tx - 1.3) + ' ' + f2(ty - 1.2) + ' ' + f2(tx + 1.3) + ' ' + f2(ty - 1.2) + ' ' + f2(tx + 1.2) + ' ' + f2(ty + 0.4) + ' C' + f2(tx + 2.1) + ' ' + f2(ty + 2) + ' ' + f2(tx + 1.9) + ' ' + f2(ty + 3.4) + ' ' + f2(tx + 1.5) + ' ' + f2(ty + 3.9) + ' L' + f2(tx - 1.5) + ' ' + f2(ty + 3.9) + ' C' + f2(tx - 1.9) + ' ' + f2(ty + 3.4) + ' ' + f2(tx - 2.1) + ' ' + f2(ty + 2) + ' ' + f2(tx - 1.2) + ' ' + f2(ty + 0.4) + 'Z"/>';
    s += '<rect class="dp-neck" x="' + f2(tx - 1.75) + '" y="' + f2(ty + 3.9) + '" width="3.5" height="1.1" rx="0.5"/>';
    var sk = "M" + f2(tx - 1.7) + " " + f2(ty + 5) + " C" + f2(tx - 2.3) + " " + f2(ty + 8) + " " + f2(tx - 3) + " " + f2(ty + 11) + " " + f2(tx - 3.1) + " " + f2(ty + 12.6) +
      " Q" + f2(tx) + " " + f2(ty + 13.5) + " " + f2(tx + 3.1) + " " + f2(ty + 12.6) +
      " C" + f2(tx + 3) + " " + f2(ty + 11) + " " + f2(tx + 2.3) + " " + f2(ty + 8) + " " + f2(tx + 1.7) + " " + f2(ty + 5) + "Z";
    s += '<path class="dp-skirt" d="' + sk + '"/>';
    s += '</g>';
    // the fine threads of the tassel skirt
    var th = "";
    for (var j = 0; j <= 12; j++) {
      var f = j / 12, xa = tx - 1.5 + 3 * f, xb = tx - 2.9 + 5.8 * f;
      th += "M" + f2(xa) + " " + f2(ty + 5.3) + " Q" + f2((xa + xb) / 2 + (f - 0.5) * 0.4) + " " + f2(ty + 9) + " " + f2(xb) + " " + f2(ty + 12.6 + Math.sin(f * Math.PI) * 0.6) + " ";
    }
    s += '<path class="dp-threads" d="' + th + '"/>';
    return s;
  }

  var uidN = 0, lastKey = "";
  function drawDrapes() {
    var w = page.clientWidth, h = page.clientHeight;
    if (!w || !h) return;
    var H = Math.round(100 * h / w * 10) / 10;
    var key = H + "";
    if (key === lastKey) return;
    lastKey = key;
    var uid = ++uidN;
    svg.setAttribute("viewBox", "0 0 100 " + H);
    var defs = '<defs>' +
      '<filter id="dBlurS' + uid + '" x="-50%" y="-5%" width="200%" height="110%"><feGaussianBlur stdDeviation=".22"/></filter>' +
      '<filter id="dBlurM' + uid + '" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation=".7"/></filter>' +
      '<filter id="dBlurL' + uid + '" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.4"/></filter>' +
      // raised, embossed look for the cord and tassel: lit on the upper left, shaded on the lower right
      '<filter id="dEmb' + uid + '" x="-40%" y="-40%" width="180%" height="180%">' +
        '<feGaussianBlur in="SourceAlpha" stdDeviation=".28" result="b"/>' +
        '<feOffset in="b" dx=".32" dy=".38" result="bo"/>' +
        '<feComposite in="SourceAlpha" in2="bo" operator="out" result="hiA"/>' +
        '<feFlood flood-color="#fffdf7" flood-opacity=".95"/><feComposite in2="hiA" operator="in" result="hi"/>' +
        '<feOffset in="b" dx="-.32" dy="-.38" result="bo2"/>' +
        '<feComposite in="SourceAlpha" in2="bo2" operator="out" result="shA"/>' +
        '<feFlood flood-color="#8a6e48" flood-opacity=".42"/><feComposite in2="shA" operator="in" result="sh"/>' +
        '<feGaussianBlur in="SourceAlpha" stdDeviation=".55" result="db"/><feOffset in="db" dx=".45" dy=".7" result="dbo"/>' +
        '<feFlood flood-color="#5a4426" flood-opacity=".22"/><feComposite in2="dbo" operator="in" result="drop"/>' +
        '<feMerge><feMergeNode in="drop"/><feMergeNode in="SourceGraphic"/><feMergeNode in="sh"/><feMergeNode in="hi"/></feMerge>' +
      '</filter>' +
      '</defs>';
    svg.innerHTML = defs + drape(H, "l", uid) + drape(H, "r", uid);
  }

  // ---------- scroll: the line draws itself, items arrive in turn ----------
  var shown = 0, ticking = false, headIn = false;
  function update() {
    ticking = false;
    var vh = window.innerHeight || document.documentElement.clientHeight;
    var hr = head.getBoundingClientRect();
    if (!headIn && hr.top < vh * 0.88) { headIn = true; page.classList.add("day-in"); }
    var r = tl.getBoundingClientRect();
    if (!r.height) return;
    // the tip of the line follows a point 70% of the way down the screen
    var p = (vh * 0.72 - r.top) / r.height;
    p = Math.max(0, Math.min(1, p));
    if (p > shown) {
      shown = p;
      ink.style.transform = "scaleY(" + shown.toFixed(4) + ")";
      var tlTop = r.top;
      items.forEach(function (li) {
        if (li.classList.contains("on")) return;
        var m = li.querySelector(".day-mark").getBoundingClientRect();
        if ((m.top + m.height / 2 - tlTop) / r.height <= shown + 0.001) li.classList.add("on");
      });
      if (shown >= 0.97) page.classList.add("day-done");
    }
    if (shown >= 1 && headIn) { window.removeEventListener("scroll", onScroll); }
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }

  function showAll() {
    page.classList.add("day-in", "day-done", "day-static");
    ink.style.transform = "none";
    items.forEach(function (li) { li.classList.add("on"); });
  }

  drawDrapes();
  var rt;
  window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { drawDrapes(); onScroll(); }, 120); });
  if ("ResizeObserver" in window) new ResizeObserver(function () { drawDrapes(); }).observe(page);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawDrapes);

  if (reduce) { showAll(); }
  else {
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }
})();
