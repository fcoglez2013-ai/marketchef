(function () {
  var manifest = null;
  var cachePorSuper = {};
  var catalogoCompleto = null;
  var cargando = false;

  function esSelectSuper(sel) {
    if (!sel || sel.tagName !== "SELECT") return false;
    var textos = Array.from(sel.options).map(function (o) {
      return (o.textContent || "").trim().toLowerCase();
    });
    return textos.some(function (t) {
      return t.includes("mercadona") || t.includes("alcampo") || t.includes("carrefour");
    });
  }

  async function asegurarManifest() {
    if (manifest) return manifest;
    var res = await fetch("datos_super/manifest.json?v=20261218");
    if (!res.ok) throw new Error("No se pudo leer datos_super/manifest.json");
    manifest = await res.json();
    return manifest;
  }

  async function manejarCambioSuper(sel) {
    if (cargando || typeof window.__mcSetProductos !== "function") return;
    if (!catalogoCompleto) {
      var actual = window.__mcGetProductos();
      if (Array.isArray(actual) && actual.length > 0) {
        catalogoCompleto = actual;
      }
    }
    if (!catalogoCompleto) return;

    var opcion = sel.options[sel.selectedIndex];
    var valor = (sel.value || "").trim();
    var etiqueta = opcion ? (opcion.textContent || "").trim() : "";
    var esTodos = !valor || /^todos/i.test(valor) || /^todos/i.test(etiqueta);

    if (esTodos) {
      window.__mcSetProductos(catalogoCompleto);
      return;
    }

    try {
      cargando = true;
      var mf = await asegurarManifest();
      var clave = Object.keys(mf).find(function (k) {
        return k.toLowerCase() === valor.toLowerCase() || k.toLowerCase() === etiqueta.toLowerCase();
      });
      if (!clave) return;

      if (!cachePorSuper[clave]) {
        var res = await fetch(mf[clave].archivo + "?v=20261218");
        if (!res.ok) return;
        cachePorSuper[clave] = await res.json();
      }
      window.__mcSetProductos(cachePorSuper[clave]);
    } catch (e) {
      window.__mcSetProductos(catalogoCompleto);
    } finally {
      cargando = false;
    }
  }

  function enlazarSelect() {
    document.querySelectorAll("select").forEach(function (sel) {
      if (!esSelectSuper(sel) || sel.dataset.cargaSuperOk === "2") return;
      sel.addEventListener("change", function () {
        manejarCambioSuper(sel);
      });
      sel.dataset.cargaSuperOk = "2";
    });
  }

  document.addEventListener("DOMContentLoaded", enlazarSelect);
  document.addEventListener("click", function () {
    setTimeout(enlazarSelect, 80);
  });
})();
