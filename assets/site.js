/* Pass Your Louisiana Contractor Exam: shelf (multi-item cart), 3D book orbit on the home page,
   filters, practice test and contact form. All page text is in the served HTML; this only adds behaviour. */
(function () {
  "use strict";
  var d = document, RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (id) { return d.getElementById(id); };
  var fmtP = function (p) { return "$" + Number(p).toFixed(2); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); };
  var norm = function (s) { return String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); };
  var CART = "https://1examprep.com/cart/";
  var ROOT = d.body.dataset.root || "/";
  var rel = function (u) { return u && u.charAt(0) === "/" && u.charAt(1) !== "/" ? ROOT + u.slice(1) : u; };

  /* ---------- shelf: kept in this browser, checked out as one cart link ---------- */
  var shelf = [];
  try { shelf = JSON.parse(localStorage.getItem("la-shelf") || "[]"); } catch (e) { shelf = []; }
  function save() { try { localStorage.setItem("la-shelf", JSON.stringify(shelf)); } catch (e) {} }
  function onShelf(v) { return shelf.some(function (x) { return x.v === v; }); }
  function renderShelf() {
    var n = $("shelfN"); if (!n) return;
    n.textContent = shelf.length;
    var ul = $("shelfItems"), msg = $("shelfMsg"), co = $("checkout");
    ul.innerHTML = shelf.map(function (x, i) {
      return '<li><span class="th" style="width:22px;height:30px;border-radius:2px 3px 3px 2px;flex:none;background:' + esc(x.c || "#1f3a5f") + '"></span><a href="' + esc(rel(x.u)) + '">' + esc(x.t) + '</a><b>' + fmtP(x.p) + '</b><button type="button" data-i="' + i + '" aria-label="Remove">&times;</button></li>';
    }).join("");
    var tot = shelf.reduce(function (s, x) { return s + Number(x.p); }, 0);
    msg.textContent = shelf.length ? shelf.length + " item" + (shelf.length > 1 ? "s" : "") + " · " + fmtP(tot) : "Your shelf is empty. Add a package and check out here.";
    co.href = shelf.length ? CART + shelf.map(function (x) { return x.v + ":1"; }).join(",") : "https://1examprep.com/cart";
    co.textContent = shelf.length ? "Check out (" + shelf.length + (shelf.length > 1 ? " items)" : " item)") : "Go to cart";
    d.querySelectorAll("[data-add]").forEach(function (b) { var on = onShelf(b.dataset.v); b.classList.toggle("done", on); b.textContent = on ? "On your shelf ✓" : "Add to shelf"; });
  }
  function addShelf(item, fromEl) {
    if (onShelf(item.v)) return;
    shelf.push(item); save();
    var pill = $("shelfBtn");
    if (fromEl && pill && !RM && fromEl.getBoundingClientRect) {
      var r = fromEl.getBoundingClientRect(), tg = pill.getBoundingClientRect(), f = d.createElement("div");
      f.className = "fly"; f.style.background = item.c || "#1f3a5f";
      f.style.left = (r.left + r.width / 2 - 30) + "px"; f.style.top = (r.top + r.height / 2 - 40) + "px"; d.body.appendChild(f);
      var dx = tg.left + tg.width / 2 - (r.left + r.width / 2), dy = tg.top + tg.height / 2 - (r.top + r.height / 2);
      f.animate([{transform: "translate(0,0) rotate(0) scale(1)"}, {transform: "translate(" + dx * .5 + "px," + (dy - 160) + "px) rotate(-120deg) scale(.6)"}, {transform: "translate(" + dx + "px," + dy + "px) rotate(-240deg) scale(.08)"}], {duration: 900, easing: "cubic-bezier(.16,1,.3,1)"}).onfinish = function () { f.remove(); pill.classList.add("bump"); setTimeout(function () { pill.classList.remove("bump"); }, 260); };
    }
    renderShelf(); toast("Added to your shelf");
  }
  d.addEventListener("click", function (e) {
    var a = e.target.closest("[data-add]");
    if (a) { e.preventDefault(); addShelf({v: a.dataset.v, t: a.dataset.t, p: a.dataset.p, c: a.dataset.c, u: a.dataset.u}, a); return; }
    var rm = e.target.closest("#shelfItems button");
    if (rm) { shelf.splice(+rm.dataset.i, 1); save(); renderShelf(); return; }
    if (e.target.closest("#shelfBtn")) { var dd = $("shelfDD"); dd.classList.toggle("on"); $("shelfBtn").setAttribute("aria-expanded", dd.classList.contains("on")); return; }
    if (!e.target.closest(".shelfdd") && $("shelfDD")) $("shelfDD").classList.remove("on");
    if (e.target.closest(".menu")) { var nv = d.querySelector(".nav"); nv.classList.toggle("open"); e.target.closest(".menu").setAttribute("aria-expanded", nv.classList.contains("open")); }
  });
  var tt; function toast(m) { var el = $("toast"); if (!el) return; el.textContent = m; el.classList.add("on"); clearTimeout(tt); tt = setTimeout(function () { el.classList.remove("on"); }, 1600); }
  renderShelf();

  /* ---------- package type chips ---------- */
  var chips = [].slice.call(d.querySelectorAll(".chip[data-filter]"));
  chips.forEach(function (ch) {
    ch.addEventListener("click", function () {
      var f = ch.dataset.filter;
      chips.forEach(function (c) { c.classList.toggle("on", c === ch); });
      d.querySelectorAll(".pcard").forEach(function (p) { p.classList.toggle("hide", !(f === "all" || p.dataset.type === f)); });
    });
  });

  /* ---------- license finder on /licenses/ ---------- */
  var lf = $("lfind");
  if (lf) {
    var q0 = new URLSearchParams(location.search).get("q"); if (q0) lf.value = q0;
    var run = function () { var q = norm(lf.value.trim()); d.querySelectorAll(".lgroup").forEach(function (g) { var any = false; g.querySelectorAll("li").forEach(function (li) { var hit = !q || norm(li.textContent).indexOf(q) >= 0; li.hidden = !hit; any = any || hit; }); g.hidden = !any; }); };
    lf.addEventListener("input", run); run();
  }

  /* ---------- practice test ---------- */
  var btn = $("grade");
  if (btn) {
    btn.addEventListener("click", function () {
      var right = 0, qs = d.querySelectorAll("li.q");
      qs.forEach(function (li) {
        var ans = li.dataset.a, pick = li.querySelector("input:checked");
        li.querySelectorAll("label").forEach(function (l) { var v = l.querySelector("input").value; l.classList.toggle("right", v === ans); l.classList.toggle("wrong", !!pick && pick.value === v && v !== ans); });
        if (pick && pick.value === ans) right++;
        li.classList.add("done");
      });
      $("score").textContent = "You scored " + right + " of " + qs.length + " (" + Math.round(right / qs.length * 100) + "%).";
    });
  }

  /* ---------- contact form: iframe and script added here so the served HTML has neither ---------- */
  var fe = d.querySelector(".form-embed");
  if (fe) {
    var id = fe.dataset.formId, fr = d.createElement("iframe");
    fr.src = "https://app.1examprep.com/widget/form/" + id; fr.id = "inline-" + id; fr.title = fe.dataset.formName;
    fr.style.cssText = "width:100%;height:" + fe.dataset.height + "px;border:none;border-radius:8px";
    var at = {"data-layout": "{'id':'INLINE'}", "data-trigger-type": "alwaysShow", "data-trigger-value": "", "data-activation-type": "alwaysActivated", "data-activation-value": "", "data-deactivation-type": "neverDeactivate", "data-deactivation-value": "", "data-form-name": fe.dataset.formName, "data-height": fe.dataset.height, "data-layout-iframe-id": "inline-" + id, "data-form-id": id};
    Object.keys(at).forEach(function (k) { fr.setAttribute(k, at[k]); });
    fe.innerHTML = ""; fe.appendChild(fr);
    var sc = d.createElement("script"); sc.src = "https://app.1examprep.com/js/form_embed.js"; sc.async = true; d.body.appendChild(sc);
  }

  /* ---------- dashboard tracker (siteKey in site-config.json, written into the body data attribute) ---------- */
  var sk = d.body.dataset.siteKey, du = d.body.dataset.dash;
  if (sk && du) { try { navigator.sendBeacon(du + "/t/" + sk, JSON.stringify({p: location.pathname, r: d.referrer})); } catch (e) {} }

  /* ---------- home: 3D book orbit ---------- */
  var hero = $("hero"), stage = $("stage");
  if (!hero || !stage) return;
  var TILT = [-16, 12, -8, 15, -13, 9, -18, 11, -6, 17, -12, 7];
  var K = {x: 120, y: 120, z: 140, rx: 160, ry: 160, rz: 120, s: 170, o: 90, open: 110};
  var C = {x: 17, y: 17, z: 20, rx: 18, ry: 18, rz: 15, s: 21, o: 19, open: 20};
  var KEYS = Object.keys(K);
  var W = 0, H = 0, BW = 0, BH = 0, mobile = false, mx = .5, my = .5, pmx = -1e4, pmy = -1e4;
  var phase = 0, phaseV = 0, layout = RM ? "grid" : "orbit", focus = -1, hover = -1, drag = null, spin = null, filterCat = null, filterQ = "", t0 = performance.now();
  var books = [].slice.call(d.querySelectorAll("#books li")).map(function (li, i) {
    var c = li.dataset.c.split(","), a = li.querySelector("a");
    var b = {i: i, title: a.textContent, url: a.getAttribute("href").replace(/^(\.\.\/)+|^\.\//, "/"), note: li.querySelector("span").textContent, v: li.dataset.v, price: li.dataset.price, cat: li.dataset.cat, fmt: li.dataset.fmt, exam: li.dataset.exam, ship: li.dataset.ship, img: li.dataset.img,
      cover: c[0], spine: c[1], endp: c[2], fg: c[3], acc: c[4], tilt: TILT[i % 12], seed: Math.sin(i * 91.7) * .5 + .5, p: {}, v_: {}, tg: {}, active: true, released: RM, openT: 0};
    KEYS.forEach(function (k) { b.p[k] = 0; b.v_[k] = 0; b.tg[k] = 0; }); b.p.s = .15;
    return b;
  });
  books.forEach(function (b) {
    var el = d.createElement("div"); el.className = "book"; el.tabIndex = 0; el.setAttribute("role", "button"); el.setAttribute("aria-label", b.title + ", " + fmtP(b.price));
    el.style.setProperty("--fg", b.fg); el.style.setProperty("--acc", b.acc);
    el.innerHTML = '<div class="face front"><div class="cv" style="background:' + b.cover + '"><div class="st"><span>Louisiana</span><span>' + esc(b.fmt.replace(/^(Online exam prep course)$/, "Course").replace(/^Online practice questions$/, "Questions").replace(/^Highlighted and tabbed books$/, "Tabbed").replace(/^Book package$/, "Books").replace(/^Study guide$/, "Guide")) + '</span></div><div class="mot m' + (b.i % 4) + '"></div><div class="tt">' + esc(b.exam) + '</div><div class="ft">' + esc(b.cat) + '</div></div><div class="inside" style="background:' + b.endp + '"></div></div>' +
      '<div class="face page1"><div class="k">' + esc(b.cat) + '</div><div class="t">' + esc(b.exam) + '</div><div class="n">' + esc(b.note) + '</div><div class="p">' + fmtP(b.price) + '</div></div>' +
      '<div class="face back" style="background:' + b.spine + '"></div><div class="face spine" style="background-color:' + b.spine + '"></div><div class="face fore"></div><div class="face topf"></div><div class="face botf"></div>';
    var sh = d.createElement("div"); sh.className = "shadow"; stage.appendChild(sh); stage.appendChild(el);
    b.el = el; b.sh = sh; b.cvEl = el.querySelector(".cv");
    el.addEventListener("pointerenter", function () { if (!drag) hover = b.i; });
    el.addEventListener("pointerleave", function () { if (hover === b.i) hover = -1; });
    el.addEventListener("pointerdown", function (e) { if (focus >= 0 && focus !== b.i) { closeFocus(); return; } if (focus === b.i) return; e.stopPropagation(); el.setPointerCapture(e.pointerId); drag = {b: b, id: e.pointerId, sx: e.clientX, sy: e.clientY, lx: e.clientX, ly: e.clientY, vx: 0, vy: 0, moved: 0}; });
    el.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openFocus(b.i); } });
  });
  var cats = []; books.forEach(function (b) { if (cats.indexOf(b.cat) < 0) cats.push(b.cat); });
  $("hchips").innerHTML = cats.map(function (c) { return '<button class="chip" type="button" data-c="' + esc(c) + '">' + esc(c) + '<span>' + books.filter(function (b) { return b.cat === c; }).length + '</span></button>'; }).join("");
  $("hchips").addEventListener("click", function (e) { var bt = e.target.closest(".chip"); if (!bt) return; filterCat = filterCat === bt.dataset.c ? null : bt.dataset.c; d.querySelectorAll("#hchips .chip").forEach(function (x) { x.classList.toggle("on", x.dataset.c === filterCat); }); applyFilter(); });
  function applyFilter() { var q = norm(filterQ.trim()); books.forEach(function (b) { b.active = (!filterCat || b.cat === filterCat) && (!q || norm(b.title + " " + b.cat + " " + b.exam + " " + b.fmt).indexOf(q) >= 0); }); kick(.6); }
  var ring = [], ringLen = 0;
  function size() {
    var r = hero.getBoundingClientRect(); W = r.width; H = r.height; mobile = W < 760;
    BW = mobile ? Math.min(W * .26, 120) : Math.max(130, Math.min(W * .128, 230)); BH = BW * 1.327;
    var rs = d.documentElement.style; rs.setProperty("--w", BW + "px"); rs.setProperty("--h", BH + "px"); rs.setProperty("--d", BW * .085 + "px");
    var a = (mobile ? .5 : .42) * W, bb = (mobile ? .42 : .43) * H, cx = W / 2, cy = .53 * H, N = 720, L = 0, px, py; ring = [];
    for (var k = 0; k <= N; k++) { var t = k / N * Math.PI * 2, co = Math.cos(t), si = Math.sin(t), x = cx + a * Math.sign(co) * Math.pow(Math.abs(co), .5), y = cy + bb * Math.sign(si) * Math.pow(Math.abs(si), .5); if (k) L += Math.hypot(x - px, y - py); ring.push({x: x, y: y, L: L}); px = x; py = y; }
    ringLen = L;
  }
  function ringAt(u) { u = ((u % 1) + 1) % 1; var target = u * ringLen, lo = 0, hi = ring.length - 1; while (lo < hi) { var m = (lo + hi) >> 1; if (ring[m].L < target) lo = m + 1; else hi = m; } var p1 = ring[Math.max(0, lo - 1)], p2 = ring[lo], f = p2.L === p1.L ? 0 : (target - p1.L) / (p2.L - p1.L); return {x: p1.x + (p2.x - p1.x) * f, y: p1.y + (p2.y - p1.y) * f}; }
  function kick(m) { books.forEach(function (b) { b.v_.rz += (Math.random() - .5) * 160 * m; b.v_.z += Math.random() * 300 * m; }); }
  function targets(t) {
    var act = books.filter(function (b) { return b.active; }), n = act.length;
    books.forEach(function (b) {
      var g = b.tg, dep = .6 + b.seed * .8;
      if (!b.active) { g.x = b.p.x; g.y = H + 1.2 * BH; g.z = 0; g.rz = b.tilt + 90; g.rx = 0; g.ry = 0; g.s = .8; g.o = 0; g.open = 0; return; }
      var k = act.indexOf(b);
      if (focus >= 0) {
        if (b.i === focus) { var s = Math.min(1.6, .56 * H / BH); g.s = s; g.x = mobile ? W / 2 : Math.max(BW * s * 1.5 + 30, .53 * W - BW * s / 2 - 24); g.y = mobile ? .34 * H : .5 * H; g.z = 120; g.rz = 0; g.rx = (my - .5) * -4; g.ry = -12 + (mx - .5) * 8; g.o = 1; g.open = b.openT; return; }
        var ang = Math.atan2(b.p.y - H / 2, b.p.x - W / 2); g.x = W / 2 + Math.cos(ang) * .87 * W; g.y = H / 2 + Math.sin(ang) * .87 * H; g.z = -200; g.s = .7; g.o = 0; g.open = 0; return;
      }
      if (layout === "grid") {
        var cols = mobile ? 3 : 6, sc = Math.min(.72, .23 * H / BH), gw = BW * sc * 1.25, gh = BH * sc * 1.15, rows = Math.ceil(n / cols), r = Math.floor(k / cols), c = k % cols, inRow = Math.min(cols, n - r * cols);
        g.x = W / 2 + (c - (inRow - 1) / 2) * gw + (mx - .5) * -10 * dep; g.y = .69 * H + (r - (rows - 1) / 2) * gh + (my - .5) * -8 * dep; g.z = 0; g.s = sc; g.rz = b.tilt * .2; g.rx = (my - .5) * -10; g.ry = (mx - .5) * 14; g.o = 1; g.open = 0;
      } else {
        var pt = ringAt(phase / (Math.PI * 2) + k / n), x = pt.x, y = pt.y, s2 = 1, dx = Math.abs(x - W / 2);
        if (y < H * .5 && dx < .2 * W) { var f = 1 - dx / (.2 * W), e = f * f * (3 - 2 * f); y -= e * (.17 * H + .35 * BH); s2 -= .25 * e; }
        x += (mx - .5) * -38 * dep; y += (my - .5) * -26 * dep; if (!RM) y += Math.sin(t * .7 + b.i * 1.7) * 5;
        var rz = b.tilt + (RM ? 0 : Math.sin(t * .5 + b.i) * 2.5), ddx = x - pmx, ddy = y - pmy, dist = Math.hypot(ddx, ddy), R = 1.25 * BW;
        if (dist < R && dist > 0 && hover !== b.i) { var push = (1 - dist / R) * .35 * BW; x += ddx / dist * push; y += ddy / dist * push; }
        g.x = x; g.y = y; g.z = 0; g.s = s2; g.rz = rz; g.rx = (my - .5) * -16; g.ry = (mx - .5) * 22; g.o = 1; g.open = 0;
        if (hover === b.i) { g.z = 70; g.s = s2 * 1.07; g.rz = rz * .45; g.open = .06; }
      }
    });
  }
  function step(dt) { books.forEach(function (b) { if (!b.released) { b.p.x = W / 2; b.p.y = .5 * H; b.p.s = .15; b.p.o = 0; return; } if (drag && drag.b === b) return; KEYS.forEach(function (k) { var a = K[k] * (b.tg[k] - b.p[k]) - C[k] * b.v_[k]; b.v_[k] += a * dt; b.p[k] += b.v_[k] * dt; }); }); }
  function render() {
    books.slice().sort(function (a, b) { return a.p.z - b.p.z; }).forEach(function (b, n) {
      var p = b.p, o = Math.max(0, Math.min(1, p.o));
      b.el.style.transform = "translate3d(" + (p.x - BW / 2) + "px," + (p.y - BH / 2) + "px," + p.z + "px) rotateZ(" + p.rz + "deg) rotateX(" + p.rx + "deg) rotateY(" + p.ry + "deg) scale(" + p.s + ")";
      b.el.style.opacity = o > .985 ? "" : o.toFixed(3); b.el.style.zIndex = 10 + n; b.el.style.setProperty("--open", Math.max(0, p.open)); b.el.style.pointerEvents = o < .3 ? "none" : "auto";
      b.cvEl.style.setProperty("--gx", (p.ry * 3) + "px");
      var lift = Math.max(0, p.z) / 140; b.sh.style.transform = "translate3d(" + (p.x - BW / 2) + "px," + (p.y + BH * p.s * .42 + lift * 30) + "px,-1px) scale(" + p.s * (1 + lift * .3) + "," + p.s + ")"; b.sh.style.opacity = Math.max(0, o * (1 - lift * .55));
    });
  }
  var last = performance.now(), visible = true;
  function loop(now) {
    var dt = Math.min(.033, (now - last) / 1000), t = (now - t0) / 1000; last = now;
    if (visible) {
      if (!drag && !RM && focus < 0 && layout === "orbit") phase += (.035 + phaseV) * dt;
      phaseV *= .93;
      books.forEach(function (b) { if (!b.released && t > .25 + b.i * .07) b.released = true; });
      targets(t); for (var s = 0; s < 4; s++) step(dt / 4); render();
    }
    requestAnimationFrame(loop);
  }
  addEventListener("pointermove", function (e) {
    var r = hero.getBoundingClientRect(); mx = (e.clientX - r.left) / W; my = (e.clientY - r.top) / H; pmx = e.clientX - r.left; pmy = e.clientY - r.top;
    var tip = $("tip");
    if (hover >= 0 && !drag && focus < 0) { var b = books[hover]; tip.innerHTML = "<b>" + esc(b.exam) + "</b> <span>· " + esc(b.fmt) + " · " + fmtP(b.price) + "</span>"; tip.style.left = e.clientX + "px"; tip.style.top = e.clientY + "px"; tip.classList.add("on"); } else tip.classList.remove("on");
    if (drag && e.pointerId === drag.id) { var dx = e.clientX - drag.lx, dy = e.clientY - drag.ly; drag.vx = dx; drag.vy = dy; drag.lx = e.clientX; drag.ly = e.clientY; drag.moved = Math.max(drag.moved, Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy)); var p = drag.b.p; p.x = pmx; p.y = pmy; p.z = 110; p.s = 1.1; p.rz = drag.b.tilt + dx * 2.2; p.ry = dx * 3; p.rx = -dy * 3; p.o = 1; }
    if (spin && e.pointerId === spin.id) { phaseV += (e.clientX - spin.lx) * .0004; spin.lx = e.clientX; }
  });
  var TOASTS = ["Back on the shelf.", "Study break over.", "It always comes back."];
  addEventListener("pointerup", function (e) {
    if (drag && e.pointerId === drag.id) { var b = drag.b; if (drag.moved < 6) { drag = null; openFocus(b.i); return; } b.v_.x = drag.vx * 60; b.v_.y = drag.vy * 60; drag = null; toast(TOASTS[Math.floor(Math.random() * 3)]); }
    if (spin && e.pointerId === spin.id) spin = null;
  });
  stage.addEventListener("pointerdown", function (e) { if (e.target === stage) { if (focus >= 0) { closeFocus(); return; } spin = {id: e.pointerId, lx: e.clientX}; } });
  function openFocus(i) {
    focus = i; var b = books[i]; $("tip").classList.remove("on"); d.body.classList.add("focus", "lock"); hover = -1; b.openT = 0;
    $("pK").textContent = b.cat + " · " + b.exam; $("pT").textContent = b.title; $("pB").textContent = "For the Louisiana " + b.exam + " exam";
    $("pF").textContent = b.fmt; $("pP").textContent = fmtP(b.price); $("pS").textContent = b.ship; $("pN").textContent = b.note;
    $("pBuy").href = CART + b.v + ":1"; $("pBuy").textContent = "Buy now · " + fmtP(b.price); $("pMore").href = rel(b.url); var pi = $("pImg"); if (b.img) { pi.src = b.img; pi.alt = b.title; pi.hidden = false; } else { pi.hidden = true; }
    var add = $("pAdd"); add.dataset.v = b.v; add.dataset.t = b.title; add.dataset.p = b.price; add.dataset.c = b.cover; add.dataset.u = b.url; renderShelf();
    clearTimeout(b._ot); b._ot = setTimeout(function () { if (focus === i) b.openT = .92; }, 650);
  }
  function closeFocus() { if (focus < 0) return; books[focus].openT = 0; focus = -1; d.body.classList.remove("focus", "lock"); kick(.4); }
  function nav(dd) { var act = books.filter(function (b) { return b.active; }); if (focus < 0 || !act.length) return; var k = act.findIndex(function (b) { return b.i === focus; }); k = (k + dd + act.length) % act.length; books[focus].openT = 0; openFocus(act[k].i); }
  $("fClose").onclick = closeFocus; $("fPrev").onclick = function () { nav(-1); }; $("fNext").onclick = function () { nav(1); };
  $("pRead").onclick = function () { var b = books[focus]; b.openT = b.openT > .5 ? .08 : .92; };
  function setLayout(l) { layout = l; d.body.classList.toggle("grid", l === "grid"); $("swOrbit").classList.toggle("on", l === "orbit"); $("swGrid").classList.toggle("on", l === "grid"); $("ctaL").textContent = l === "grid" ? "Back to orbit" : "View the shelf"; kick(1); }
  $("cta").onclick = function () { setLayout(layout === "grid" ? "orbit" : "grid"); }; $("swOrbit").onclick = function () { setLayout("orbit"); }; $("swGrid").onclick = function () { setLayout("grid"); };
  if (RM) d.body.classList.add("grid");
  var mi = 0, miniI = $("miniI");
  function setMini() { var b = books[mi % books.length]; miniI.style.backgroundColor = b.cover; miniI.style.color = b.acc; }
  setMini();
  if (!RM) setInterval(function () { miniI.style.transform = "rotate(-9deg) rotateY(90deg)"; setTimeout(function () { mi++; setMini(); miniI.style.transform = "rotate(-9deg) rotateY(0)"; }, 300); }, 2600);
  $("mini").onclick = function () { books.forEach(function (b) { b.tilt = (Math.random() - .5) * 36; b.v_.rz += (Math.random() - .5) * 400; b.v_.z += 300; }); phaseV += .02; toast("Shelf shuffled"); };
  /* search: featured books open in place; anything else links to the license finder */
  var q = $("q"), res = $("results"), sel = 0, LIC = JSON.parse($("licdata").textContent);
  function hl(s, qq) { var n = norm(s), k = n.indexOf(norm(qq)); return k < 0 ? esc(s) : esc(s.slice(0, k)) + "<mark>" + esc(s.slice(k, k + qq.length)) + "</mark>" + esc(s.slice(k + qq.length)); }
  function doSearch() {
    filterQ = q.value; applyFilter(); var qq = q.value.trim(); if (!qq) { res.classList.remove("on"); return; }
    var hb = books.filter(function (b) { return b.active; }), hl2 = LIC.filter(function (l) { return norm(l[0]).indexOf(norm(qq)) >= 0; }).slice(0, 6); sel = 0;
    var html = hb.map(function (b) { return '<button type="button" data-i="' + b.i + '"><span class="th" style="background:' + b.cover + '"></span><span>' + hl(b.exam, qq) + "<small>" + esc(b.fmt) + " · " + fmtP(b.price) + "</small></span></button>"; }).join("") +
      hl2.map(function (l) { return '<a href="' + esc(rel(l[1])) + '"><span class="th" style="background:' + esc(l[2]) + '"></span><span>' + hl(l[0], qq) + "<small>License page · " + esc(l[3]) + "</small></span></a>"; }).join("");
    res.innerHTML = html || '<div class="empty">No match for “' + esc(qq) + '”. <a href="' + rel("/licenses/") + '">Browse all licenses</a></div>';
    var first = res.querySelector("a,button"); if (first) first.classList.add("sel"); res.classList.add("on");
  }
  q.addEventListener("input", doSearch);
  q.addEventListener("keydown", function (e) {
    var bs = [].slice.call(res.querySelectorAll("a,button"));
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + bs.length) % Math.max(1, bs.length); bs.forEach(function (b, k) { b.classList.toggle("sel", k === sel); }); }
    if (e.key === "Enter" && bs[sel]) { e.preventDefault(); bs[sel].click(); }
    if (e.key === "Escape") { q.value = ""; doSearch(); q.blur(); }
  });
  res.addEventListener("click", function (e) { var bt = e.target.closest("button"); if (bt) { res.classList.remove("on"); openFocus(+bt.dataset.i); } });
  d.addEventListener("click", function (e) { if (!e.target.closest(".search")) res.classList.remove("on"); });
  addEventListener("keydown", function (e) {
    if (e.key === "/" && d.activeElement !== q && !/input|textarea/i.test(d.activeElement.tagName)) { e.preventDefault(); q.focus(); }
    if (focus >= 0) { if (e.key === "Escape") closeFocus(); if (e.key === "ArrowRight") nav(1); if (e.key === "ArrowLeft") nav(-1); }
  });
  new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }).observe(hero);
  addEventListener("resize", size); size();
  books.forEach(function (b) { b.p.x = W / 2; b.p.y = H * .5; });
  requestAnimationFrame(loop);
})();
