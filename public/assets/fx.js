/* ==========================================================================
   ABS Débouchage — micro-interactions (refonte du 20/12/2026)
   Tout est facultatif : sans ce script, le site fonctionne pareil.
   Les mouvements sont des ressorts : ça bouge, puis ça se pose.
   Coupé si le visiteur demande moins d'animations (prefers-reduced-motion).
   ========================================================================== */
(function () {
  "use strict";
  var d = document, w = window;
  var mm = function (q) { return w.matchMedia ? w.matchMedia(q).matches : false; };
  var reduce = mm("(prefers-reduced-motion: reduce)");
  var fine = mm("(hover: hover) and (pointer: fine)");
  var clamp = function (x, a, b) { return Math.max(a, Math.min(b, x)); };

  /* ---- ressort + boucle d'animation (s'arrête quand tout est posé) ---- */
  function Spring(v, k, c) { this.v = v; this.t = v; this.vel = 0; this.k = k || 170; this.c = c || 20; }
  Spring.prototype.step = function (dt) {
    if (reduce) { this.v = this.t; this.vel = 0; return; }
    var n = Math.ceil(dt * 240), h = dt / n;
    for (var i = 0; i < n; i++) { var f = -this.k * (this.v - this.t) - this.c * this.vel; this.vel += f * h; this.v += this.vel * h; }
  };
  Spring.prototype.moving = function () { return Math.abs(this.v - this.t) > 0.002 || Math.abs(this.vel) > 0.002; };
  var tickers = [], running = false, last = 0;
  function loop(now) {
    var dt = Math.min(0.05, last ? (now - last) / 1000 : 1 / 60); last = now;
    var busy = false;
    for (var i = 0; i < tickers.length; i++) if (tickers[i](dt)) busy = true;
    if (busy) requestAnimationFrame(loop); else { running = false; last = 0; }
  }
  function wake() { if (!running) { running = true; requestAnimationFrame(loop); } }
  function anyMoving(list) { for (var i = 0; i < list.length; i++) if (list[i].moving()) return true; return false; }

  /* ======================================================================
     1. Décor en relief du haut de page + bulle qui se balance selon la vitesse
     ====================================================================== */
  var h3 = d.querySelector("[data-h3d]");
  if (h3 && fine && !reduce) {
    var scene = h3.querySelector(".h3d-scene"), tag = h3.querySelector("[data-swing]");
    var area = h3.closest(".hero") || d.body;
    var RX = new Spring(7, 70, 13), RY = new Spring(-16, 70, 13), PX = new Spring(0, 70, 13), PY = new Spring(0, 70, 13);
    var TX = new Spring(0, 120, 15), TY = new Spring(0, 120, 15), TR = new Spring(0, 55, 4.5);
    /* 21/12 : reflet qui suit la souris + fond photo en parallaxe (sens inverse) */
    var GX = new Spring(50, 60, 12), GY = new Spring(40, 60, 12);
    var bg = area.querySelector(".hv-photo img");
    var home = function () { return [h3.clientWidth * 0.66, -14]; };
    var hp = home(); TX.v = TX.t = hp[0]; TY.v = TY.t = hp[1];
    area.addEventListener("pointermove", function (e) {
      var r = h3.getBoundingClientRect();
      var nx = clamp((e.clientX - (r.left + r.width / 2)) / (w.innerWidth / 2), -1, 1);
      var ny = clamp((e.clientY - (r.top + r.height / 2)) / (w.innerHeight / 2), -1, 1);
      RY.t = -16 + nx * 17; RX.t = 7 - ny * 11; PX.t = -nx * 26; PY.t = -ny * 22;
      GX.t = 50 + nx * 45; GY.t = 40 + ny * 40;
      var h = home(); TX.t = h[0] + nx * 70; TY.t = h[1] + ny * 12;
      wake();
    });
    area.addEventListener("pointerleave", function () {
      RX.t = 7; RY.t = -16; PX.t = PY.t = 0; GX.t = 50; GY.t = 40; var h = home(); TX.t = h[0]; TY.t = h[1]; wake();
    });
    var all3 = [RX, RY, PX, PY, TX, TY, GX, GY, TR];
    tickers.push(function (dt) {
      for (var i = 0; i < 8; i++) all3[i].step(dt);
      scene.style.setProperty("--gx", GX.v.toFixed(1) + "%"); scene.style.setProperty("--gy", GY.v.toFixed(1) + "%");
      if (bg) bg.style.setProperty("transform", "scale(1.06) translate(" + (PX.v * 0.45).toFixed(1) + "px," + (PY.v * 0.35).toFixed(1) + "px)", "important");
      TR.t = clamp(TX.vel * 0.06, -38, 38); TR.step(dt);
      scene.style.transform = "rotateX(" + RX.v.toFixed(2) + "deg) rotateY(" + RY.v.toFixed(2) + "deg)";
      scene.style.setProperty("--px", PX.v.toFixed(1) + "px"); scene.style.setProperty("--py", PY.v.toFixed(1) + "px");
            if (tag) tag.style.transform = "translate(" + TX.v.toFixed(1) + "px," + TY.v.toFixed(1) + "px) translateX(-50%) rotate(" + TR.v.toFixed(2) + "deg)";
      return anyMoving(all3);
    });
    wake();
  } else if (h3) {
    var tg = h3.querySelector("[data-swing]"); if (tg) tg.style.transform = "translate(" + (h3.clientWidth * 0.66) + "px,-14px) translateX(-50%)";
  }

  /* ======================================================================
     2. Boutons d'appel magnétiques (souris seulement)
     ====================================================================== */
  if (fine && !reduce) {
    var mags = [];
    d.querySelectorAll(".btn-call, .btn-lg.btn-glass").forEach(function (b) {
      if (b.closest(".tbar")) return;
      var inner = d.createElement("span"); inner.className = "mag-in";
      while (b.firstChild) inner.appendChild(b.firstChild); b.appendChild(inner);
      mags.push({ b: b, i: inner, x: new Spring(0, 200, 14), y: new Spring(0, 200, 14), ix: new Spring(0, 200, 14), iy: new Spring(0, 200, 14) });
    });
    if (mags.length) {
      d.addEventListener("pointermove", function (e) {
        mags.forEach(function (m) {
          var r = m.b.getBoundingClientRect();
          if (r.bottom < 0 || r.top > w.innerHeight) return;
          var cx = r.left + r.width / 2 - m.x.v, cy = r.top + r.height / 2 - m.y.v, dx = e.clientX - cx, dy = e.clientY - cy;
          var near = Math.abs(dx) < r.width / 2 + 60 && Math.abs(dy) < r.height / 2 + 50;
          m.x.t = near ? dx * 0.22 : 0; m.y.t = near ? dy * 0.3 : 0; m.ix.t = near ? dx * 0.12 : 0; m.iy.t = near ? dy * 0.16 : 0;
        });
        wake();
      }, { passive: true });
      tickers.push(function (dt) {
        var busy = false;
        mags.forEach(function (m) {
          m.x.step(dt); m.y.step(dt); m.ix.step(dt); m.iy.step(dt);
          m.b.style.translate = m.x.v.toFixed(2) + "px " + m.y.v.toFixed(2) + "px";
          m.i.style.transform = "translate(" + m.ix.v.toFixed(2) + "px," + m.iy.v.toFixed(2) + "px)";
          if (m.x.moving() || m.y.moving() || m.ix.moving() || m.iy.moving()) busy = true;
        });
        return busy;
      });
    }
  }

  /* ======================================================================
     3. Menus qui sortent du bouton cliqué (Services + menu mobile)
     ====================================================================== */
  function popFrom(menu, btn) {
    if (reduce || !menu.animate) return;
    var mr = menu.getBoundingClientRect(), br = btn.getBoundingClientRect();
    if (!mr.width) return;
    menu.style.transformOrigin = (br.left + br.width / 2 - mr.left) + "px " + (br.top + br.height / 2 - mr.top) + "px";
    menu.animate([{ transform: "scale(.12)", opacity: 0 }, { transform: "scale(1)", opacity: 1 }], { duration: 440, easing: "cubic-bezier(.2,1.2,.35,1)" });
    var kids = menu.querySelectorAll(":scope > a, :scope > .dd > button, :scope > span");
    Array.prototype.forEach.call(kids, function (k, i) {
      if (i > 14) return;
      k.animate([{ opacity: 0, transform: "translateY(-6px)" }, { opacity: 1, transform: "none" }], { duration: 300, delay: 70 + i * 28, easing: "ease-out", fill: "backwards" });
    });
  }
  d.querySelectorAll(".dd > button").forEach(function (b) {
    b.addEventListener("click", function () {
      setTimeout(function () { var dd = b.parentNode; if (dd.classList.contains("open")) popFrom(dd.querySelector(".dd-menu"), b); }, 0);
    });
  });
  var burger = d.querySelector(".burger"), nav = d.querySelector(".nav");
  if (burger && nav) burger.addEventListener("click", function () {
    setTimeout(function () { if (nav.classList.contains("open")) popFrom(nav, burger); }, 0);
  });

  /* ======================================================================
     4. Onglet glissant sur les provinces : l'avant part, l'arrière rattrape
     ====================================================================== */
  var prov = d.querySelector(".zn-prov");
  if (prov) {
    var pbtn = prov.querySelectorAll("button[data-zp]");
    var ind = d.createElement("span"); ind.className = "zp-ind"; ind.setAttribute("aria-hidden", "true"); ind.style.opacity = "0";
    prov.insertBefore(ind, prov.firstChild); prov.classList.add("has-ind");
    var PL = new Spring(0), PR = new Spring(0), PT = new Spring(0, 260, 26), PH = new Spring(0, 260, 26), shown = false, lastX = 0;
    function target(b) {
      var pr = prov.getBoundingClientRect(), r = b.getBoundingClientRect();
      return [r.left - pr.left, r.right - pr.left, r.top - pr.top, r.height];
    }
    function moveTo(b, instant) {
      var t = target(b);
      if (instant || !shown) { PL.v = PL.t = t[0]; PR.v = PR.t = t[1]; PT.v = PT.t = t[2]; PH.v = PH.t = t[3]; PL.vel = PR.vel = 0; }
      else {
        var right = t[0] > lastX;
        (right ? PR : PL).k = 480; (right ? PR : PL).c = 42;
        (right ? PL : PR).k = 140; (right ? PL : PR).c = 19;
        PL.t = t[0]; PR.t = t[1]; PT.t = t[2]; PH.t = t[3];
      }
      lastX = t[0]; shown = true; ind.style.opacity = "1"; wake();
    }
    function sync(instant) {
      var on = prov.querySelector("button[aria-pressed='true']");
      if (on) moveTo(on, instant); else { ind.style.opacity = "0"; shown = false; }
    }
    if (w.MutationObserver) new MutationObserver(function () { sync(false); }).observe(prov, { attributes: true, subtree: true, attributeFilter: ["aria-pressed"] });
    w.addEventListener("resize", function () { sync(true); });
    var provS = [PL, PR, PT, PH];
    tickers.push(function (dt) {
      provS.forEach(function (s) { s.step(dt); });
      ind.style.transform = "translate(" + PL.v.toFixed(1) + "px," + PT.v.toFixed(1) + "px)";
      ind.style.width = Math.max(0, PR.v - PL.v).toFixed(1) + "px"; ind.style.height = PH.v.toFixed(1) + "px";
      return anyMoving(provS);
    });
    sync(true);
  }

  /* ======================================================================
     5. Avis Google : la lumière du chargement fait apparaître le contenu
     ====================================================================== */
  var rev = d.querySelector(".gm-rev");
  if (rev && "IntersectionObserver" in w && !reduce) {
    rev.classList.add("rl");
    var played = false;
    var io = new IntersectionObserver(function (en) {
      if (!en[0].isIntersecting || played) return; played = true; io.disconnect();
      rev.classList.add("rl-on"); rev.style.setProperty("--x", "-30%"); rev.style.setProperty("--b", "-30%");
      var t0 = performance.now(), ease = function (p) { return p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2; };
      (function step(now) {
        var t = (now - t0) / 1000, p1 = clamp(t / 0.8, 0, 1), p2 = clamp((t - 0.8) / 1.0, 0, 1);
        var b = t < 0.8 ? -30 + 160 * ease(p1) : -30 + 160 * ease(p2);
        rev.style.setProperty("--b", b + "%"); rev.style.setProperty("--x", (t < 0.8 ? -30 : b) + "%");
        if (t < 1.8) requestAnimationFrame(step); else rev.classList.remove("rl-on");
      })(t0);
      setTimeout(function () { rev.classList.remove("rl-on"); }, 3000);
    }, { threshold: 0.35 });
    io.observe(rev);
  }

  /* ======================================================================
     6. Cœur liquide sur « Laisser un avis » : il se remplit comme un verre
     ====================================================================== */
  d.querySelectorAll("[data-lheart]").forEach(function (a) {
    var w1 = a.querySelector(".lh-w1"), w2 = a.querySelector(".lh-w2"); if (!w1) return;
    var LV = new Spring(64, 55, 7), SL = new Spring(0, 38, 3), ph = 0, full = false;
    var wave = function (lv, p, amp, tilt) {
      var s = "M-4 64 L-4 " + lv.toFixed(2);
      for (var x = -4; x <= 68; x += 4) s += " L" + x + " " + (lv + amp * Math.sin(x * 0.17 + p) + (x - 32) * tilt).toFixed(2);
      return s + " L68 64Z";
    };
    var draw = function () {
      var amp = 1.2 + Math.min(5, Math.abs(LV.vel) * 0.05);
      w1.setAttribute("d", wave(LV.v, ph, amp, SL.v * 0.03)); w2.setAttribute("d", wave(LV.v - 1.5, ph * 0.8 + 2, amp * 1.2, -SL.v * 0.02));
    };
    draw();
    if (fine) {
      a.addEventListener("pointerenter", function () { if (!full) { LV.t = 34; SL.vel += 3; wake(); } });
      a.addEventListener("pointerleave", function () { if (!full) { LV.t = 64; SL.vel -= 3; wake(); } });
    }
    a.addEventListener("click", function () { full = true; LV.t = -6; SL.vel += 5; wake(); });
    tickers.push(function (dt) {
      ph += dt * 4; LV.step(dt); SL.step(dt); draw();
      return LV.moving() || SL.moving() || (LV.v < 62 && LV.v > -4);
    });
  });

  /* ======================================================================
     7. Loupe qui se déroule en champ « Votre commune ? »
     ====================================================================== */
  var hs = d.querySelector("[data-hsearch]");
  if (hs) {
    var hico = hs.querySelector(".hs-ico"), hin = hs.querySelector("input"), hform = hs.querySelector("form"), hx = hs.querySelector(".hs-x");
    var dl = d.querySelector("datalist[id^='zn-list']"); if (dl) hin.setAttribute("list", dl.id);
    var hopen = function () { hs.classList.add("open"); hico.setAttribute("aria-expanded", "true"); setTimeout(function () { hin.focus(); }, reduce ? 0 : 320); };
    var hclose = function () { hs.classList.remove("open"); hico.setAttribute("aria-expanded", "false"); hin.value = ""; };
    var zoneAsk = function (v) {
      var zf = d.querySelector("[data-zform]"), zi = zf && zf.querySelector("[data-zcp-in]");
      if (!zi) return false;
      zi.value = v; var z = d.getElementById("zones"); if (z) z.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
      if (zf.requestSubmit) zf.requestSubmit(); else zf.dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
      return true;
    };
    hico.addEventListener("click", function () { if (!hs.classList.contains("open")) hopen(); else if (hin.value.trim()) hform.requestSubmit ? hform.requestSubmit() : hform.dispatchEvent(new Event("submit", { cancelable: true })); else hin.focus(); });
    hx.addEventListener("click", function () { hclose(); hico.focus(); });
    hin.addEventListener("keydown", function (e) { if (e.key === "Escape") { hclose(); hico.focus(); } });
    hform.addEventListener("submit", function (e) {
      e.preventDefault(); var v = hin.value.trim(); if (!v) return;
      hclose(); hin.blur();
      if (!zoneAsk(v)) { try { sessionStorage.setItem("abs-zq", v); } catch (er) {} w.location.href = hs.getAttribute("data-home") + "#zones"; }
    });
    d.addEventListener("pointerdown", function (e) { if (hs.classList.contains("open") && !hs.contains(e.target) && !hin.value) hclose(); });
    var pending = null; try { pending = sessionStorage.getItem("abs-zq"); if (pending) sessionStorage.removeItem("abs-zq"); } catch (er) {}
    if (pending) setTimeout(function () { zoneAsk(pending); }, 400);
  }

  /* ======================================================================
     8. Interrupteur FR/NL : il s'écrase quand on appuie, bascule, se pose
     ====================================================================== */
  d.querySelectorAll("[data-lsw]").forEach(function (sw) {
    var th = sw.querySelector(".ls-t"), la = sw.querySelector(".ls-a"), lb = sw.querySelector(".ls-b");
    var nl = lb.classList.contains("on"), P = new Spring(nl ? 1 : 0, 240, 22), Q = new Spring(0, 420, 26), go = false;
    var W = 84, PAD = 4, BASE = 38;
    var draw = function () {
      var stretch = Math.min(14, Math.abs(P.vel) * 4.5), tw = BASE + 9 * Q.v + stretch, thh = 32 - 5 * Q.v;
      th.style.width = tw + "px"; th.style.height = thh + "px"; th.style.top = (20 - thh / 2) + "px";
      th.style.left = (PAD + clamp(P.v, 0, 1) * (W - 2 * PAD - tw)) + "px";
    };
    draw();
    sw.addEventListener("pointerdown", function () { Q.t = 1; wake(); });
    ["pointerup", "pointercancel", "pointerleave"].forEach(function (t) { sw.addEventListener(t, function () { if (!go) { Q.t = 0; wake(); } }); });
    sw.addEventListener("click", function (e) {
      if (reduce || go) return;
      e.preventDefault(); go = true; Q.t = 0; P.t = nl ? 0 : 1; la.classList.toggle("on", nl); lb.classList.toggle("on", !nl); wake();
      var href = sw.getAttribute("href"); setTimeout(function () { w.location.href = href; }, 380);
    });
    tickers.push(function (dt) { P.step(dt); Q.step(dt); draw(); return P.moving() || Q.moving(); });
  });

  /* ======================================================================
     9. Formulaire : maintenir pour tout effacer (lâcher trop tôt : ça se vide)
     ====================================================================== */
  d.querySelectorAll("[data-hold]").forEach(function (b) {
    var lab = b.querySelector(".rq-hold-l"), DEF = lab.getAttribute("data-holdlbl"), GO = lab.getAttribute("data-holdgo"), EARLY = lab.getAttribute("data-holdearly");
    var p = 0, holding = false, done = false, S = new Spring(1, 420, 22);
    var start = function () { if (done) return; holding = true; S.t = 0.96; lab.textContent = GO; wake(); };
    var end = function () { if (!holding) return; holding = false; S.t = 1; if (!done) lab.textContent = p > 0.03 ? EARLY : DEF; wake(); };
    b.addEventListener("pointerdown", function (e) { try { b.setPointerCapture(e.pointerId); } catch (er) {} start(); });
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(function (t) { b.addEventListener(t, end); });
    b.addEventListener("keydown", function (e) { if ((e.key === " " || e.key === "Enter") && !e.repeat) { e.preventDefault(); start(); } });
    b.addEventListener("keyup", function (e) { if (e.key === " " || e.key === "Enter") end(); });
    b.addEventListener("contextmenu", function (e) { e.preventDefault(); });
    tickers.push(function (dt) {
      if (!done) {
        p = holding ? Math.min(1, p + dt / 1.3) : Math.max(0, p - dt / 0.45);
        if (!holding && p === 0 && lab.textContent !== DEF && lab.textContent !== EARLY) lab.textContent = DEF;
        if (!holding && p === 0 && lab.textContent === EARLY) setTimeout(function () { if (!holding && p === 0) lab.textContent = DEF; }, 600);
        if (p >= 1) {
          done = true; holding = false;
          try { sessionStorage.removeItem("abs-demande-fr"); sessionStorage.removeItem("abs-demande-nl"); } catch (er) {}
          w.location.hash = "diagnostic"; setTimeout(function () { w.location.reload(); }, 250);
        }
      }
      S.step(dt); b.style.setProperty("--p", p.toFixed(3)); b.style.transform = "scale(" + S.v.toFixed(4) + ")";
      return holding || p > 0 || S.moving();
    });
  });
})();
