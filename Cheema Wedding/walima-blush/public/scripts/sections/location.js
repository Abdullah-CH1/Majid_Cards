// location section: the engraved map card (opens Google Maps), "Get directions" and "Copy address"
(() => {
  const sec = document.getElementById("location");
  if (!sec) return;
  const C = window.INVITE || {};
  const $ = id => document.getElementById(id);
  const reduced = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  const venue = C.venue || "JFC Arena Hall";
  const place = C.place || "Sector E, DHA Phase II, Islamabad";
  const address = C.address || "JFC Arena Hall, Jacaranda Family Club, Sector E, DHA Phase II, Islamabad";
  const destination = C.mapsDestination || address;
  const dirLabel = C.directionsLabel || "Get directions";
  const copyLabel = C.copyAddressLabel || "Copy address";
  const copiedLabel = C.copiedLabel || "Address copied ✓";
  const tapLabel = C.mapTapLabel || "Tap to open in Maps";

  // wording (invite.js fills data-k first; these are only fallbacks for missing config)
  const fill = (sel, text) => sec.querySelectorAll(sel).forEach(el => { if (!el.textContent.trim()) el.textContent = text; });
  fill('[data-k="locationTitle"]', "Location");
  fill('[data-k="venue"]', venue);
  fill('[data-k="place"]', place);
  $("locKicker").textContent = C.howToReachLabel || "How to reach";
  $("locChipName").textContent = venue;
  $("locChipTap").textContent = tapLabel;
  const addrEl = $("locAddr");
  addrEl.textContent = address;

  // one Google Maps link for the button and the map card
  const dir = $("dirBtn");
  const href = dir.getAttribute("href") ||
    "https://www.google.com/maps/dir/?api=1&destination=" + encodeURIComponent(destination);
  dir.href = href;
  dir.setAttribute("aria-label", dirLabel + " to " + venue + " (opens Google Maps)");
  const ns = "http://www.w3.org/2000/svg";
  const navIco = document.createElementNS(ns, "svg");
  navIco.setAttribute("viewBox", "0 0 24 24");
  navIco.setAttribute("aria-hidden", "true");
  navIco.setAttribute("class", "loc-ico loc-ico-nav");
  const navPath = document.createElementNS(ns, "path");
  navPath.setAttribute("d", "M20.5 3.5 3.8 10.4c-.8.3-.7 1.4.1 1.6l6.6 1.5 1.5 6.6c.2.8 1.3.9 1.6.1z");
  navIco.appendChild(navPath);
  const shine = document.createElement("span");
  shine.className = "loc-shine";
  shine.setAttribute("aria-hidden", "true");
  const dirText = document.createElement("span");
  dirText.className = "loc-btn-label";
  dirText.textContent = dirLabel;
  dir.replaceChildren(shine, navIco, dirText);

  const map = $("locMap");
  map.href = href;
  map.setAttribute("aria-label", venue + ", " + place + ". " + tapLabel + " (opens Google Maps)");

  // the route draws itself once the map card is properly in view
  const route = sec.querySelector(".loc-route-reveal");
  if (route && route.getTotalLength) {
    const len = Math.ceil(route.getTotalLength()) + 2;
    route.style.setProperty("--len", len);
    route.classList.add("is-ready");          // only hidden once JS knows its length (no JS: the route just shows)
  }
  const draw = () => map.classList.add("is-drawn");
  if (reduced || !("IntersectionObserver" in window)) draw();
  else {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { setTimeout(draw, 250); io.disconnect(); }
    }), { threshold: 0.55 });
    io.observe(map);
  }

  // ---------- copy address ----------
  const btn = $("copyBtn");
  const label = $("copyLabel");
  const toast = $("locToast");
  label.textContent = copyLabel;
  btn.setAttribute("aria-label", copyLabel + ": " + address);
  let toastTimer = 0, labelTimer = 0;
  function showToast(msg, ms) {
    toast.textContent = msg;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), ms || 2400);
  }
  function legacyCopy(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    // 16px stops iOS zooming in; fixed + off to the side so the page does not jump
    ta.style.cssText = "position:fixed;top:0;left:-9999px;width:1px;height:1px;opacity:0;font-size:16px;";
    document.body.appendChild(ta);
    let ok = false;
    try {
      ta.select();
      ta.setSelectionRange(0, text.length);
      ok = document.execCommand("copy");
    } catch (e) { ok = false; }
    ta.remove();
    return ok;
  }
  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      try { await navigator.clipboard.writeText(text); return true; } catch (e) { /* fall through */ }
    }
    return legacyCopy(text);
  }
  btn.addEventListener("click", async () => {
    const ok = await copyText(address);
    clearTimeout(labelTimer);
    if (ok) {
      addrEl.classList.remove("is-manual");
      btn.classList.add("is-copied");
      label.textContent = copiedLabel;
      showToast(C.copiedToast || "Address copied — paste it in any maps app");
      labelTimer = setTimeout(() => { btn.classList.remove("is-copied"); label.textContent = copyLabel; }, 2600);
    } else {
      // could not copy: highlight and select the address so it can be copied by hand
      addrEl.classList.add("is-manual");
      try { window.getSelection().selectAllChildren(addrEl); } catch (e) { /* ignore */ }
      addrEl.scrollIntoView({ block: "center", behavior: reduced ? "auto" : "smooth" });
      showToast(C.copyFailToast || "Press and hold the address above to copy it", 4200);
    }
  });
})();
