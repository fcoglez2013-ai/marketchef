import shutil

ruta = r"web\index.html"
shutil.copyfile(ruta, ruta + ".bak_hoy")

with open(ruta, "r", encoding="utf-8") as f:
    html = f.read()

svg_bloc = (
    "<svg width='14' height='14' viewBox='0 0 24 24' "
    "style='vertical-align:-2px;margin-right:4px;flex-shrink:0;'>"
    "<rect x='3' y='2' width='13' height='19' rx='2' fill='#ffffff' stroke='#1e293b' stroke-width='1.8'/>"
    "<line x1='6' y1='7' x2='13' y2='7' stroke='#64748b' stroke-width='1.5' stroke-linecap='round'/>"
    "<line x1='6' y1='11' x2='11' y2='11' stroke='#64748b' stroke-width='1.5' stroke-linecap='round'/>"
    "<path d='M19.5 6.5 L22 9 L14 17 L10.5 18 L11.5 14.5 Z' fill='#0f172a' stroke='#000000' stroke-width='1.2' stroke-linejoin='round'/>"
    "</svg>"
)

svg_bloc_orig = (
    "<svg width='14' height='14' viewBox='0 0 24 24' "
    "style='vertical-align:-2px;margin-left:3px;flex-shrink:0;'>"
    "<rect x='3' y='2' width='13' height='19' rx='2' fill='#ffffff' stroke='#1e293b' stroke-width='1.8'/>"
    "<line x1='6' y1='7' x2='13' y2='7' stroke='#64748b' stroke-width='1.5' stroke-linecap='round'/>"
    "<line x1='6' y1='11' x2='11' y2='11' stroke='#64748b' stroke-width='1.5' stroke-linecap='round'/>"
    "<path d='M19.5 6.5 L22 9 L14 17 L10.5 18 L11.5 14.5 Z' fill='#0f172a' stroke='#000000' stroke-width='1.2' stroke-linejoin='round'/>"
    "</svg>"
)

# 1. Icono bloc+boli delante en pestaña y título
html = html.replace(
    f'data-tab="mis-recetas">Mis recetas {svg_bloc_orig}',
    f'data-tab="mis-recetas">{svg_bloc} Mis recetas'
)
html = html.replace(
    f'>Mis recetas {svg_bloc_orig} (<span id="totalMisRecetas">',
    f'>{svg_bloc} Mis recetas (<span id="totalMisRecetas">'
)

# 2. Botón "A favorita"
html = html.replace(
    f'>Mis{svg_bloc_orig}</button>',
    f'>{svg_bloc} A favorita</button>'
)
html = html.replace(
    '>⭐ Favorita</button>',
    f'>{svg_bloc} A favorita</button>'
)

# 3. Botón "Añadir resto ingredientes"
html = html.replace('🛒 Añadir faltantes</button>', '🛒 Añadir resto ingredientes</button>')
html = html.replace('🛒 Añadir los que me faltan</button>', '🛒 Añadir resto ingredientes</button>')

with open(ruta, "w", encoding="utf-8") as f:
    f.write(html)

print("✅ Parte 1 aplicada correctamente.")
ruta = r"web\index.html"

with open(ruta, "r", encoding="utf-8") as f:
    html = f.read()

ini = html.find("    function renderizarMisRecetas() {")
fin = html.find("    function calcularRelevancia(")
assert ini != -1 and fin != -1, "No se encontró el bloque renderizarMisRecetas"

svg_sarten = (
    "<svg width='15' height='15' viewBox='0 0 24 24' "
    "style='vertical-align:-3px;margin-right:4px;flex-shrink:0;'>"
    "<circle cx='9.5' cy='12.5' r='6.5' fill='#334155' stroke='#ffffff' stroke-width='1.5'/>"
    "<line x1='15' y1='12.5' x2='22' y2='12.5' stroke='#ffffff' stroke-width='2.2' stroke-linecap='round'/>"
    "<path d='M7 5 L12 5 L10.5 9.5 L8.5 9.5 Z' fill='#fbbf24'/>"
    "<line x1='9.5' y1='2' x2='9.5' y2='5' stroke='#fbbf24' stroke-width='1.8' stroke-linecap='round'/>"
    "</svg>"
)

nuevo_bloque = f"""    window._misRecetasAbiertas = window._misRecetasAbiertas || {{}};

    function toggleDetalleMiReceta(id) {{
        window._misRecetasAbiertas[id] = !window._misRecetasAbiertas[id];
        renderizarMisRecetas();
    }}

    function cocinarMiReceta(id) {{
        const r = misRecetas.find(m => m.id === id);
        if (!r) return;
        const descontados = [];
        const noEncontrados = [];

        (r.ingredientes || []).forEach(ing => {{
            const titulo = limpiarNombreIngrediente(ing.producto_busqueda || ing.original);
            const enCasa = buscarEnDespensa(titulo);
            if (!enCasa) {{
                noEncontrados.push(titulo);
                return;
            }}
            const idx = despensa.indexOf(enCasa);
            if (idx === -1) return;

            let resta = 1;
            const mCant = String(ing.original || "").match(/(\\d+(?:[.,]\\d+)?)\\s*(g|gr|kg|ml|l|ud|unidades?)?\\b/i);
            if (mCant) {{
                const num = parseFloat(mCant[1].replace(",", "."));
                const uIng = (mCant[2] || "").toLowerCase();
                if ((enCasa.unidad === "g" && (uIng === "g" || uIng === "gr")) || (enCasa.unidad === "ml" && uIng === "ml")) {{
                    resta = num;
                }} else if (enCasa.unidad === "kg" && (uIng === "g" || uIng === "gr")) {{
                    resta = +(num / 1000).toFixed(2);
                }} else if (enCasa.unidad === "L" && uIng === "ml") {{
                    resta = +(num / 1000).toFixed(2);
                }} else if (enCasa.unidad === "ud" && (!uIng || uIng.startsWith("ud") || uIng.startsWith("unidad"))) {{
                    resta = Math.max(1, Math.round(num));
                }}
            }}

            const anterior = enCasa.cantidad;
            enCasa.cantidad = Math.max(0, +(enCasa.cantidad - resta).toFixed(2));
            if (enCasa.cantidad <= 0) {{
                despensa.splice(idx, 1);
                descontados.push(`${{enCasa.nombre}} (agotado)`);
            }} else {{
                descontados.push(`${{enCasa.nombre}} (${{anterior}} → ${{enCasa.cantidad}} ${{enCasa.unidad}})`);
            }}
        }});

        guardarDespensa();
        let msg = `🍳 ¡"${{r.titulo}}" cocinada!\\n\\n`;
        msg += descontados.length > 0
            ? `✅ Descontado de tu despensa:\\n• ${{descontados.join("\\n• ")}}`
            : `ℹ️ Ningún ingrediente de esta receta estaba registrado en tu despensa.`;
        if (noEncontrados.length > 0) {{
            msg += `\\n\\n⚠️ No estaban en despensa: ${{noEncontrados.join(", ")}}`;
        }}
        alert(msg);
    }}

    function renderizarMisRecetas() {{
        const cont = document.getElementById("contenedorMisRecetas");
        const totalEl = document.getElementById("totalMisRecetas");
        const badgeEl = document.getElementById("badgeMisRecetas");
        if (totalEl) totalEl.textContent = misRecetas.length;
        if (badgeEl) badgeEl.textContent = misRecetas.length;
        if (!cont) return;

        if (misRecetas.length === 0) {{
            cont.innerHTML = "<p style='color:#64748b; font-size:13px;'>Aún no tienes recetas guardadas. Pulsa <strong>A favorita</strong> en cualquier receta del catálogo o crea una nueva arriba.</p>";
            return;
        }}

        const ordenadas = [...misRecetas].sort((a, b) => (b.nota || 0) - (a.nota || 0));
        cont.innerHTML = ordenadas.map(r => {{
            const abierta = !!window._misRecetasAbiertas[r.id];
            const listaCorta = (r.ingredientes || []).slice(0, 5).map(i => i.original).join(", ");
            const opcionesNota = [10,9,8,7,6,5,4,3,2,1].map(n => `<option value="${{n}}" ${{Number(r.nota) === n ? "selected" : ""}}>⭐ ${{n}}/10</option>`).join("");
            return `
                <div class="card" style="padding:11px 13px;">
                    <div>
                        <div class="card-top">
                            <span class="badge-cat">${{r.categoria || "Varios"}}</span>
                            <select onchange="cambiarNotaMiReceta(${{r.id}}, this.value)" style="padding:2px 6px; font-size:11.5px; font-weight:700; border-radius:6px; background:#fef9c3; border:1px solid #eab308;">${{opcionesNota}}</select>
                        </div>
                        <div class="nombre" onclick="toggleDetalleMiReceta(${{r.id}})" title="Pulsa para desplegar / ocultar opciones" style="cursor:pointer; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin:7px 0 2px 0; color:#0f172a;">
                            ${{abierta ? "▾" : "▸"}} ${{r.titulo}}
                        </div>
                        ${{abierta ? `
                            <div style="font-size:12px; color:#475569; line-height:1.4; margin-top:6px; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden;">
                                ${{(r.ingredientes || []).length}} ing.: ${{listaCorta}}
                            </div>
                            <div class="btn-row" style="margin-top:10px;">
                                <button class="btn-add" onclick="abrirModalMiReceta(${{r.id}})">👁 Ver</button>
                                <button class="btn-add" style="width:auto; padding:8px;" onclick="abrirFormularioMiReceta(${{r.id}})" title="Editar">✏️</button>
                                <button class="btn-add" style="width:auto; padding:8px; color:#dc2626;" onclick="eliminarMiReceta(${{r.id}})" title="Eliminar">🗑️</button>
                                <button class="btn-azul" style="background:#ea580c; display:inline-flex; align-items:center; justify-content:center;" onclick="cocinarMiReceta(${{r.id}})">{svg_sarten} Cocinar</button>
                            </div>
                        ` : ""}}
                    </div>
                </div>
            `;
        }}).join("");
    }}

"""

html = html[:ini] + nuevo_bloque + html[fin:]

with open(ruta, "w", encoding="utf-8") as f:
    f.write(html)

print("✅ Parte 2 aplicada correctamente.")
