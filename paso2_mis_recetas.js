window._mrCategoriasAbiertas = window._mrCategoriasAbiertas || {};
window._mrEditandoId = null;

function _mrNotaA5(val) {
  const n = Number(val) || 0;
  if (n > 5) return Math.max(1, Math.min(5, Math.round(n / 2)));
  if (n >= 1) return Math.round(n);
  return 5;
}

function _mrNormalizarSelectNotaFormulario() {
  const lista = typeof misRecetas !== "undefined" && Array.isArray(misRecetas)
    ? misRecetas
    : (Array.isArray(window.misRecetas) ? window.misRecetas : []);
  const receta = lista.find(x => String(x.id) === String(window._mrEditandoId));

  document.querySelectorAll("select").forEach(sel => {
    const opciones = Array.from(sel.options);
    const esNota = opciones.some(o => {
      const t = o.textContent || "";
      return /\/\s*(5|10)/.test(t) || /⭐|★/.test(t);
    });
    if (!esNota) return;
    if (sel.closest("#contenedorMisRecetas")) return;
    const idEdit = String(window._mrEditandoId || "NUEVA");
    if (sel.dataset.mrNotaListaId === idEdit && sel.options.length === 5 && sel.options[0].value === "5") {
      return;
    }
    sel.dataset.mrNotaListaId = idEdit;

    const opcionSel = sel.selectedIndex >= 0 ? sel.options[sel.selectedIndex] : null;
    const textoSel = opcionSel ? (opcionSel.textContent || "") : "";
    const matchNum = textoSel.match(/(\d+)/);
    const bruto = receta && receta.nota != null
      ? receta.nota
      : (Number(sel.value) || (matchNum ? Number(matchNum[1]) : 5));
    const valorActual = _mrNotaA5(bruto);

    sel.innerHTML = [5, 4, 3, 2, 1]
      .map(n => `<option value="${n}">⭐ ${n}/5</option>`)
      .join("");
    const idx = [5, 4, 3, 2, 1].indexOf(valorActual);
    sel.selectedIndex = idx >= 0 ? idx : 0;
    sel.value = String(valorActual);
    sel.style.flex = "0 0 auto";
    sel.style.width = "auto";
    sel.style.minWidth = "96px";
    sel.style.fontSize = "12px";
    sel.style.padding = "2px 4px";
    sel.style.lineHeight = "1.2";

    const inpRaciones = sel.previousElementSibling;
    if (
      inpRaciones &&
      inpRaciones.tagName === "INPUT" &&
      inpRaciones.dataset.mrPersOk !== "1"
    ) {
      const wrap = document.createElement("span");
      wrap.style.cssText =
        "display:inline-flex;align-items:center;gap:4px;flex:0 0 auto;white-space:nowrap;";
      inpRaciones.parentNode.insertBefore(wrap, inpRaciones);
      wrap.appendChild(inpRaciones);
      inpRaciones.style.width = "44px";
      inpRaciones.style.textAlign = "center";
      inpRaciones.style.paddingLeft = "4px";
      inpRaciones.style.paddingRight = "4px";
      const lbl = document.createElement("span");
      lbl.textContent = "pers.";
      lbl.style.cssText = "font-size:12px;color:#475569;font-weight:600;";
      wrap.appendChild(lbl);
      inpRaciones.dataset.mrPersOk = "1";
    }
  });

  document.querySelectorAll("button").forEach(b => {
    if (/^Cancelar$/i.test((b.textContent || "").trim()) && b.offsetParent !== null) {
      b.style.backgroundColor = "#facc15";
      b.style.borderColor = "#eab308";
      b.style.color = "#1f2937";
      b.style.fontWeight = "700";
    }
  });
}

function _mrToggleCategoria(cat) {
  window._mrCategoriasAbiertas[cat] = !window._mrCategoriasAbiertas[cat];
  renderizarMisRecetas();
}

function _mrFormularioAbierto() {
  const btn = Array.from(document.querySelectorAll("button"))
    .find(b => /Guardar receta/i.test(b.textContent || ""));
  return Boolean(btn && btn.offsetParent !== null);
}

function _mrScrollModalArriba() {
  const modal = document.getElementById("modalReceta");
  const body = document.getElementById("modalRecetaBody");
  if (modal) modal.scrollTop = 0;
  if (body) {
    body.scrollTop = 0;
    body.innerHTML = body.innerHTML.replace(
      /(\d+(?:[.,]\d+)?)\s*\/\s*10/g,
      (_, num) => _mrNotaA5(parseFloat(num.replace(",", "."))) + "/5"
    );
  }
}

if (typeof window.abrirFormularioMiReceta === "function") {
  const _prevAbrirForm = window._origAbrirFormularioMiReceta || window.abrirFormularioMiReceta;
  window._origAbrirFormularioMiReceta = _prevAbrirForm;
  window.abrirFormularioMiReceta = function (id) {
    window._mrEditandoId = id != null ? id : null;
    const res = _prevAbrirForm.apply(this, arguments);
    [0, 50, 150, 300].forEach(ms => setTimeout(_mrNormalizarSelectNotaFormulario, ms));
    return res;
  };
}

if (typeof window.abrirModalReceta === "function" && !window._origAbrirModalReceta) {
  window._origAbrirModalReceta = window.abrirModalReceta;
  window.abrirModalReceta = function () {
    const res = window._origAbrirModalReceta.apply(this, arguments);
    setTimeout(_mrScrollModalArriba, 0);
    return res;
  };
}

if (typeof window.abrirModalMiReceta === "function" && !window._origAbrirModalMiReceta) {
  window._origAbrirModalMiReceta = window.abrirModalMiReceta;
  window.abrirModalMiReceta = function () {
    const res = window._origAbrirModalMiReceta.apply(this, arguments);
    setTimeout(_mrScrollModalArriba, 0);
    return res;
  };
}

if (typeof window.cocinarMiReceta === "function" && !window._origCocinarMiReceta) {
  window._origCocinarMiReceta = window.cocinarMiReceta;
  window.cocinarMiReceta = function (id) {
    const r = (typeof misRecetas !== "undefined" ? misRecetas : []).find(m => m.id === id);
    if (!r) return;
    const modal = document.getElementById("modalReceta");
    const body = document.getElementById("modalRecetaBody");
    if (!modal || !body) {
      window._origCocinarMiReceta.call(this, id);
      return;
    }

    const esc = s => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    const fmtPaso = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    const ingsHtml = (r.ingredientes || []).map(ing => {
      const txt = typeof ing === "string" ? ing : (ing.original || ing.producto_busqueda || "");
      return `<li>${esc(txt)}</li>`;
    }).join("") || "<li>Sin ingredientes registrados</li>";

    const pasosRaw = r.pasos || r.preparacion || "";
    const pasosArr = Array.isArray(pasosRaw)
      ? pasosRaw.filter(Boolean)
      : String(pasosRaw).split(/\n+/).map(s => s.trim()).filter(Boolean);
    const pasosHtml = pasosArr.length
      ? `<ol style="padding-left:20px;margin:6px 0 0 0;line-height:1.5;">${pasosArr.map(p => `<li style="margin-bottom:6px;">${fmtPaso(p)}</li>`).join("")}</ol>`
      : `<p style="color:#64748b;font-size:13px;margin:6px 0 0 0;">Sin pasos detallados.</p>`;

    const urlOrigen = r.url || r.url_origen || "";
    const enlaceOrigen = urlOrigen
      ? `<a href="${esc(urlOrigen)}" target="_blank" rel="noopener noreferrer" class="btn-add" style="display:block;text-align:center;text-decoration:none;color:#0056b3;border-color:#bfdbfe;background:#eff6ff;margin:10px 0;">🌐 Ver receta en Directo al Paladar ↗</a>`
      : "";

    body.innerHTML = `
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #e2e8f0;">
        <button type="button" id="btnModalCocinarSi" class="btn-azul" style="flex:1;margin-top:0;padding:8px 10px;background:#0056b3;color:#ffffff;font-weight:700;font-size:13px;">🍲 Cocinar Sí</button>
        <button type="button" id="btnModalCocinarNo" style="flex:1;padding:8px 10px;background:#facc15;color:#1e293b;border:1px solid #eab308;border-radius:8px;font-weight:700;font-size:13px;cursor:pointer;">Cocinar No</button>
        <button type="button" onclick="cerrarModalReceta()" style="border:none;background:none;font-size:20px;cursor:pointer;line-height:1;padding:2px 4px;flex-shrink:0;" title="Cerrar">✕</button>
      </div>
      <div style="margin-bottom:8px;">
        <span style="display:inline-block;background:#eef4ff;color:#1e3a8a;font-size:11px;font-weight:700;padding:2px 8px;border-radius:999px;margin-bottom:4px;">${esc(r.categoria || "Varios")}</span>
        <h2 style="font-size:17px;line-height:1.3;margin:0;color:#0f172a;">${esc(r.titulo)}</h2>
      </div>
      ${enlaceOrigen}
      <h3 style="font-size:14px;color:#0056b3;margin:12px 0 4px 0;">🛒 Ingredientes</h3>
      <ul style="padding-left:18px;margin:0 0 12px 0;font-size:13.5px;line-height:1.45;">${ingsHtml}</ul>
      <h3 style="font-size:14px;color:#0056b3;margin:10px 0 4px 0;">👩‍🍳 Preparación</h3>
      <div style="font-size:13.5px;color:#1e293b;">${pasosHtml}</div>
    `;

    modal.classList.add("open");
    modal.scrollTop = 0;
    body.scrollTop = 0;

    document.getElementById("btnModalCocinarNo").onclick = () => {
      cerrarModalReceta();
    };
    document.getElementById("btnModalCocinarSi").onclick = () => {
      const lanzarDescuento = () => {
        cerrarModalReceta();
        window._origCocinarMiReceta.call(window, id);
      };
      if (typeof window.mcConfirmar === "function") {
        window.mcConfirmar("¿Quieres cocinar esta receta y descontar sus ingredientes de la despensa?", lanzarDescuento);
      } else {
        lanzarDescuento();
      }
    };
  };
}

function renderizarMisRecetas() {
  const cont = document.getElementById("contenedorMisRecetas");
  const totalEl = document.getElementById("totalMisRecetas");
  const badgeEl = document.getElementById("badgeMisRecetas");
  if (totalEl) totalEl.textContent = misRecetas.length;
  if (badgeEl) badgeEl.textContent = misRecetas.length;
  if (!cont) return;

  if (_mrFormularioAbierto()) {
    cont.style.display = "none";
    _mrNormalizarSelectNotaFormulario();
    return;
  }

  cont.style.display = "flex";
  cont.style.flexDirection = "column";
  cont.style.gap = "8px";
  cont.style.width = "100%";
  cont.style.maxWidth = "100%";
  cont.style.boxSizing = "border-box";

  if (misRecetas.length === 0) {
    cont.innerHTML = "<p style='color:#64748b; font-size:13px;'>Aún no tienes recetas guardadas.</p>";
    return;
  }

  const grupos = {};
  misRecetas.forEach(r => {
    const cat = (r.categoria || "Varios").trim() || "Varios";
    if (!grupos[cat]) grupos[cat] = [];
    grupos[cat].push(r);
  });

  const categorias = Object.keys(grupos).sort((a, b) => a.localeCompare(b, "es", { sensitivity: "base" }));
  cont.innerHTML = categorias.map(cat => {
    const lista = [...grupos[cat]].sort((a, b) => (a.titulo || "").localeCompare(b.titulo || "", "es", { sensitivity: "base" }));
    const abiertaCat = !!window._mrCategoriasAbiertas[cat];
    const filas = abiertaCat ? lista.map(r => {
      const nota5 = _mrNotaA5(r.nota);
      const opciones = [5, 4, 3, 2, 1]
        .map(n => `<option value="${n}" ${nota5 === n ? "selected" : ""}>⭐ ${n}/5</option>`)
        .join("");
      return `<div style="width:100%;box-sizing:border-box;background:#fff;border:1px solid #dbe4f0;border-radius:10px;padding:7px 10px;display:flex;align-items:center;gap:5px;min-width:0;overflow:hidden;">` +
        `<div onclick="abrirModalMiReceta(${r.id})" style="flex:1 1 auto;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer;font-weight:600;font-size:13.5px;color:#0f172a;">${r.titulo}</div>` +
        `<button class="btn-add" style="flex:0 0 auto;width:auto;padding:4px 6px;font-size:11px;" onclick="abrirFormularioMiReceta(${r.id})" title="Editar">✏️</button>` +
        `<button class="btn-add" style="flex:0 0 auto;width:auto;padding:4px 6px;font-size:11px;color:#dc2626;" onclick="eliminarMiReceta(${r.id})" title="Eliminar">🗑️</button>` +
        `<button class="btn-azul" style="flex:0 0 auto;width:auto;padding:4px 6px;font-size:11px;background:#d97706;" onclick="cocinarMiReceta(${r.id})" title="Cocinar">🍲</button>` +
        `<select onchange="cambiarNotaMiReceta(${r.id}, this.value)" style="flex:0 0 auto;padding:2px 4px;font-size:11px;font-weight:700;border-radius:6px;background:#fef9c3;border:1px solid #eab308;">${opciones}</select>` +
      `</div>`;
    }).join("") : "";

    const catEsc = cat.replace(/\\/g, "\\\\").replace(/'/g, "\\'");
    return `<div style="width:100%;box-sizing:border-box;">` +
      `<button type="button" onclick="_mrToggleCategoria('${catEsc}')" style="width:100%;box-sizing:border-box;display:flex;justify-content:space-between;align-items:center;padding:10px 14px;border:1px solid #cfe0ff;border-radius:10px;background:#eef4ff;color:#1e3a8a;font-weight:700;font-size:14px;cursor:pointer;">` +
      `<span>${cat} (${lista.length})</span><span style="flex-shrink:0;margin-left:8px;">${abiertaCat ? "▲" : "▼"}</span></button>` +
      (abiertaCat ? `<div style="display:flex;flex-direction:column;gap:6px;margin-top:6px;width:100%;box-sizing:border-box;">${filas}</div>` : "") +
    `</div>`;
  }).join("");
}

document.addEventListener("click", function (ev) {
  const tab = ev.target.closest("button, a");
  if (tab && /Mis recetas/i.test(tab.textContent || "") && tab.id !== "btnGuardarMiReceta") {
    window._mrCategoriasAbiertas = {};
    const btnCancelar = Array.from(document.querySelectorAll("button"))
      .find(b => /Cancelar/i.test(b.textContent || "") && b.offsetParent !== null);
    if (btnCancelar) btnCancelar.click();
    setTimeout(renderizarMisRecetas, 30);
    return;
  }
  setTimeout(function () {
    _mrNormalizarSelectNotaFormulario();
    renderizarMisRecetas();
  }, 40);
});
