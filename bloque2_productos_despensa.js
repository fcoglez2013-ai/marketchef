(function () {
  var st = document.createElement("style");
  st.textContent =
    "h1 .mc-carrito-amarillo{font-size:1em!important;line-height:1!important;vertical-align:baseline!important;display:inline!important;filter:brightness(0) saturate(100%) invert(14%) sepia(55%) saturate(2600%) hue-rotate(202deg) brightness(86%) contrast(102%)!important;}" +
    ".mc-carrito-amarillo{display:inline-block;filter:sepia(1) saturate(6) hue-rotate(5deg) brightness(1.08);}";
  document.head.appendChild(st);

  var mutando = false, ultimoValor = "", timer = null, obs = null;

  function estilizarSelectsProductos() {
    document.querySelectorAll("select").forEach(function (sel) {
      if (sel.dataset.b2ProdOk === "1") return;
      var t = Array.from(sel.options).map(function (o) { return (o.textContent || "").trim().toLowerCase(); });
      if (t.some(function (x) { return x.includes("mercadona") || x.includes("alcampo") || x.includes("carrefour") || x.includes("todos los super"); })) {
        sel.style.cssText += ";background-color:#dcfce7;border-color:#86efac;color:#14532d;font-weight:600;";
        sel.dataset.b2ProdOk = "1";
      }
      if (t.some(function (x) { return x.includes("orden") || x.includes("defecto") || x.includes("precio"); })) {
        sel.style.cssText += ";background-color:#e5e7eb;border-color:#9ca3af;color:#1f2937;font-weight:600;";
        sel.dataset.b2ProdOk = "1";
      }
    });
  }

  function configurarSelectsDespensa() {
    var selTipo = null, selOrigen = null;
    document.querySelectorAll("select").forEach(function (sel) {
      var t = Array.from(sel.options).map(function (o) { return (o.textContent || "").trim().toLowerCase(); });
      if (sel.dataset.b2Tipo === "1" || (t.some(function (x) { return (x.includes("perecedero") || x.includes("fresco")); }) && t.some(function (x) { return x.includes("congelado"); }) && t.some(function (x) { return (x.includes("resto") || x.includes("despensa")); }))) {
        selTipo = sel;
        if (sel.dataset.b2Tipo !== "1") {
          sel.style.cssText += ";background-color:#dcfce7;border-color:#86efac;color:#14532d;font-weight:600;";
          var opt = document.createElement("option");
          opt.value = "";
          opt.textContent = "Selecciona tipo";
          sel.insertBefore(opt, sel.firstChild);
          sel.value = "";
          sel.dataset.b2Tipo = "1";
        }
      }
      if (sel.dataset.b2Origen === "1" || (t.some(function (x) { return x.includes("regalo") || x.includes("ticket"); }) && t.some(function (x) { return x.includes("casa"); }))) {
        selOrigen = sel;
        if (sel.dataset.b2Origen !== "1") {
          sel.style.cssText += ";background-color:#e5e7eb;border-color:#9ca3af;color:#1f2937;font-weight:600;";
          sel.innerHTML = "";
          [{ v: "", t: "Selecciona ticket o casa" }, { v: "En casa", t: "En casa" }, { v: "Ticket compra", t: "Ticket compra" }].forEach(function (it) {
            var o = document.createElement("option");
            o.value = it.v;
            o.textContent = it.t;
            sel.appendChild(o);
          });
          sel.value = "";
          sel.dataset.b2Origen = "1";
        }
      }
    });
    var btn = Array.from(document.querySelectorAll("button")).find(function (b) { return /Guardar despensa|Añadir.*despensa/i.test((b.textContent || "").trim()); });
    if (btn && btn.dataset.b2Val !== "1") {
      btn.addEventListener("click", function (ev) {
        if (selTipo && !selTipo.value) { ev.preventDefault(); ev.stopImmediatePropagation(); alert("Selecciona tipo: Fresco, Congelado o Despensa."); selTipo.focus(); return; }
        if (selOrigen && !selOrigen.value) { ev.preventDefault(); ev.stopImmediatePropagation(); alert("Selecciona ticket o casa: En casa o Ticket compra."); selOrigen.focus(); }
      }, true);
      btn.dataset.b2Val = "1";
    }
  }
  function configurarFiltroDespensa() {
    var inp = Array.from(document.querySelectorAll("input")).find(function (i) { return /filtrar despensa|buscar en despensa/i.test(i.placeholder || ""); });
    if (!inp || inp.dataset.b2Filtro === "1") return;
    var limpiando = false;
    function recargar(conFoco) {
      if (limpiando) return;
      limpiando = true;
      inp.value = "";
      if (typeof window.renderizarDespensa === "function") window.renderizarDespensa();
      if (conFoco) inp.focus();
      setTimeout(function () { limpiando = false; }, 30);
    }
    inp.addEventListener("search", function () { if (!inp.value) recargar(false); });
    inp.addEventListener("keyup", function (e) { if (e.key === "Escape") recargar(false); });
    var cont = inp.parentElement;
    if (cont) {
      var hayX = false;
      cont.querySelectorAll("button, span").forEach(function (el) {
        var tx = (el.textContent || "").trim().toLowerCase();
        if (tx === "×" || tx === "✕" || tx === "x") {
          hayX = true;
          el.addEventListener("click", function (ev) { ev.preventDefault(); recargar(true); }, true);
        }
      });
      if (!hayX) {
        var bx = document.createElement("button");
        bx.type = "button";
        bx.textContent = "✕";
        bx.title = "Limpiar filtro";
        bx.style.cssText = "border:none;background:transparent;font-size:15px;cursor:pointer;padding:0 6px;color:#475569;";
        bx.addEventListener("click", function () { recargar(true); });
        inp.insertAdjacentElement("afterend", bx);
      }
    }
    inp.dataset.b2Filtro = "1";
  }

  function pintarCarritos(raiz) {
    if (!raiz || !raiz.textContent || raiz.textContent.indexOf("🛒") === -1) return;
    var w = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT, null, false), n, lista = [];
    while ((n = w.nextNode())) {
      var p = n.parentElement;
      if (!p || p.closest("script,style,textarea,.mc-carrito-amarillo")) continue;
      if (n.nodeValue && n.nodeValue.indexOf("🛒") !== -1) lista.push(n);
    }
    lista.forEach(function (nd) {
      var partes = nd.nodeValue.split("🛒"), frag = document.createDocumentFragment();
      partes.forEach(function (txt, i) {
        if (txt) frag.appendChild(document.createTextNode(txt));
        if (i < partes.length - 1) { var sp = document.createElement("span"); sp.className = "mc-carrito-amarillo"; sp.textContent = "🛒"; frag.appendChild(sp); }
      });
      if (nd.parentNode) nd.parentNode.replaceChild(frag, nd);
    });
  }

  function envolverFunciones() {
    if (typeof window.renderizarDespensa === "function" && !window.renderizarDespensa._envuelta) {
      var orig = window.renderizarDespensa;
      var nueva = function () {
        var inp = Array.from(document.querySelectorAll("input")).find(function (i) { return /filtrar despensa|buscar en despensa/i.test(i.placeholder || ""); });
        var actual = inp ? (inp.value || "").trim() : "";
        if (ultimoValor.length > 0 && actual === "") {
          document.querySelectorAll("details[open]").forEach(function (d) { d.open = false; });
          ["zonasDespensaAbiertas", "_zonasDespensaAbiertas", "despensaExpandida", "zonasAbiertas"].forEach(function (k) { if (window[k] && typeof window[k] === "object") window[k] = {}; });
        }
        ultimoValor = actual;
        var r = orig.apply(this, arguments);
        if (actual === "") document.querySelectorAll("details[open]").forEach(function (d) { d.open = false; });
        return r;
      };
      nueva._envuelta = true;
      window.renderizarDespensa = nueva;
    }
    if (typeof window.limpiarInputManteniendoResultados === "function" && !window.limpiarInputManteniendoResultados._despV10) {
      var origL = window.limpiarInputManteniendoResultados;
      var env = function (id) {
        var r = origL.apply(this, arguments);
        if (id === "buscadorDespensa") setTimeout(function () {
          var c = document.getElementById("listaDespensa");
          if (c) c.querySelectorAll("button").forEach(function (b) { if ((b.textContent || "").trim() === "Ocultar") b.click(); });
        }, 0);
        return r;
      };
      env._despV10 = true;
      window.limpiarInputManteniendoResultados = env;
    }
  }

  function ejecutar() {
    if (mutando) return;
    mutando = true;
    if (obs) obs.disconnect();
    try { estilizarSelectsProductos(); configurarSelectsDespensa(); configurarFiltroDespensa(); envolverFunciones(); if (document.body) pintarCarritos(document.body); }
    finally { if (obs && document.body) obs.observe(document.body, { childList: true, subtree: true }); mutando = false; }
  }

  obs = new MutationObserver(function () { if (!mutando) { clearTimeout(timer); timer = setTimeout(ejecutar, 250); } });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ejecutar); else ejecutar();
})();

(function () {
  var nombresPestanas = [
    "recetas",
    "productos",
    "mis recetas",
    "mis carritos",
    "despensa",
    "ayuda"
  ];
  var ultimaPestana = null;

  function esBotonPestana(el) {
    if (!el || el.tagName !== "BUTTON") return false;
    var texto = (el.textContent || "").replace(/\d+/g, "").trim().toLowerCase();
    return nombresPestanas.indexOf(texto) !== -1;
  }

  function detectarPestanaActiva() {
    if (ultimaPestana && document.body.contains(ultimaPestana)) {
      return ultimaPestana;
    }
    var botones = Array.from(document.querySelectorAll("button")).filter(esBotonPestana);
    var activa = botones.find(function (b) {
      var bg = getComputedStyle(b).backgroundColor || "";
      return (
        b.getAttribute("aria-selected") === "true" ||
        b.classList.contains("active") ||
        (bg && bg !== "rgba(0, 0, 0, 0)" && bg !== "rgb(255, 255, 255)" && bg !== "rgb(241, 245, 249)")
      );
    });
    return activa || botones[0] || null;
  }

  document.addEventListener(
    "click",
    function (ev) {
      var btn = ev.target && ev.target.closest ? ev.target.closest("button") : null;
      if (btn && btn.id !== "mcBtnIrArriba" && esBotonPestana(btn)) {
        ultimaPestana = btn;
      }
    },
    true
  );

  function insertarBotonIrArriba() {
    if (document.getElementById("mcBtnIrArriba")) return true;

    var btnVer = Array.from(document.querySelectorAll("button")).find(function (b) {
      var texto = (b.textContent || "").trim();
      var fila = b.parentElement;
      return (
        /ver$/i.test(texto) &&
        fila &&
        /carrito activo/i.test(fila.textContent || "")
      );
    });
    if (!btnVer || !btnVer.parentElement) return false;

    var fila = btnVer.parentElement;
    var btn = document.createElement("button");
    btn.id = "mcBtnIrArriba";
    btn.type = "button";
    btn.textContent = "↑ Ir arriba";
    btn.title = "Volver a la pestaña activa";
    btn.style.cssText =
      "margin-left:12px;padding:6px 12px;border-radius:8px;border:none;" +
      "background:#1d4ed8;color:#ffffff;font-weight:600;font-size:13px;cursor:pointer;" +
      "white-space:nowrap;align-self:center;flex-shrink:0;";

    btn.addEventListener("click", function () {
      var destino = detectarPestanaActiva();
      window.scrollTo({ top: 0, behavior: "smooth" });
      setTimeout(function () {
        if (!destino) return;
        if (!destino.hasAttribute("tabindex")) {
          destino.setAttribute("tabindex", "-1");
        }
        destino.focus({ preventScroll: true });
        var sombraPrev = destino.style.boxShadow;
        destino.style.boxShadow = "0 0 0 3px #2563eb";
        setTimeout(function () {
          destino.style.boxShadow = sombraPrev;
        }, 1000);
      }, 350);
    });

    fila.appendChild(btn);
    return true;
  }

  var intentos = 0;
  var reloj = setInterval(function () {
    intentos++;
    if (insertarBotonIrArriba() || intentos >= 20) {
      clearInterval(reloj);
    }
  }, 250);
})();
(function () {
  var esMovil = window.matchMedia && window.matchMedia("(max-width: 900px)").matches;
  if (!esMovil) return;

  var hostPdf = "fcoglez2013-ai" + "." + "github" + "." + "io";
  var pdfPublico = "https://" + hostPdf + "/marketchef/ayuda.pdf?v=20261219e";
  var hostVisor = "docs" + "." + "google" + "." + "com";
  var urlVisorWeb = "https://" + hostVisor + "/gview?embedded=1&url=" + encodeURIComponent(pdfPublico);

  function ajustarAyudaMovil() {
    var enlace = document.getElementById("enlaceAyudaPdf");
    if (enlace && enlace.dataset.mcVisorOk !== "1") {
      enlace.href = urlVisorWeb;
      enlace.dataset.mcVisorOk = "1";
    }
    var visor = document.getElementById("visorAyudaPdf");
    if (visor && visor.dataset.mcVisorOk !== "1") {
      visor.src = urlVisorWeb;
      visor.dataset.mcVisorOk = "1";
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ajustarAyudaMovil);
  } else {
    ajustarAyudaMovil();
  }
})();
