(function () {
  function estilizarSelectsProductos() {
    document.querySelectorAll("select").forEach(function (sel) {
      const textos = Array.from(sel.options).map(function (o) {
        return (o.textContent || "").trim().toLowerCase();
      });
      const esSuper = textos.some(function (t) {
        return t.includes("mercadona") || t.includes("alcampo") || t.includes("carrefour") || t.includes("todos los super");
      });
      if (esSuper) {
        sel.style.backgroundColor = "#dcfce7";
        sel.style.borderColor = "#86efac";
        sel.style.color = "#14532d";
        sel.style.fontWeight = "600";
      }
      const esOrden = textos.some(function (t) {
        return t.includes("orden") || t.includes("defecto") || t.includes("precio");
      });
      if (esOrden) {
        sel.style.backgroundColor = "#e5e7eb";
        sel.style.borderColor = "#9ca3af";
        sel.style.color = "#1f2937";
        sel.style.fontWeight = "600";
      }
    });
  }

  function configurarSelectsDespensa() {
    let selTipo = null;
    let selOrigen = null;

    document.querySelectorAll("select").forEach(function (sel) {
      const textos = Array.from(sel.options).map(function (o) {
        return (o.textContent || "").trim().toLowerCase();
      });

      const esTipo = textos.some(function (t) { return t.includes("perecedero"); }) &&
                     textos.some(function (t) { return t.includes("congelado"); }) &&
                     textos.some(function (t) { return t.includes("resto"); });
      if (esTipo) {
        selTipo = sel;
        sel.style.backgroundColor = "#dcfce7";
        sel.style.borderColor = "#86efac";
        sel.style.color = "#14532d";
        sel.style.fontWeight = "600";
        if (sel.dataset.b2Tipo !== "1") {
          const opt = document.createElement("option");
          opt.value = "";
          opt.textContent = "Selecciona tipo";
          sel.insertBefore(opt, sel.firstChild);
          sel.value = "";
          sel.dataset.b2Tipo = "1";
        }
      }

      const esOrigen = textos.some(function (t) { return t.includes("regalo") || t.includes("ticket"); }) &&
                       textos.some(function (t) { return t.includes("casa"); });
      if (esOrigen) {
        selOrigen = sel;
        sel.style.backgroundColor = "#e5e7eb";
        sel.style.borderColor = "#9ca3af";
        sel.style.color = "#1f2937";
        sel.style.fontWeight = "600";
        if (sel.dataset.b2Origen !== "1") {
          sel.innerHTML = "";
          [
            { v: "", t: "Selecciona ticket o casa" },
            { v: "En casa", t: "En casa" },
            { v: "Ticket compra", t: "Ticket compra" }
          ].forEach(function (item) {
            const opt = document.createElement("option");
            opt.value = item.v;
            opt.textContent = item.t;
            sel.appendChild(opt);
          });
          sel.value = "";
          sel.dataset.b2Origen = "1";
        }
      }
    });

    const btnGuardar = Array.from(document.querySelectorAll("button")).find(function (b) {
      return /Guardar despensa|Añadir.*despensa/i.test((b.textContent || "").trim());
    });
    if (btnGuardar && btnGuardar.dataset.b2Val !== "1") {
      btnGuardar.addEventListener("click", function (ev) {
        if (selTipo && !selTipo.value) {
          ev.preventDefault();
          ev.stopImmediatePropagation();
          alert("Selecciona tipo: Perecedero, Congelado o Resto.");
          selTipo.focus();
          return;
        }
        if (selOrigen && !selOrigen.value) {
          ev.preventDefault();
          ev.stopImmediatePropagation();
          alert("Selecciona ticket o casa: En casa o Ticket compra.");
          selOrigen.focus();
        }
      }, true);
      btnGuardar.dataset.b2Val = "1";
    }
  }

  function configurarFiltroDespensa() {
    const inp = Array.from(document.querySelectorAll("input")).find(function (i) {
      return /filtrar despensa/i.test(i.placeholder || "");
    });
    if (!inp || inp.dataset.b2Filtro === "1") return;

    function recargarListaDespensa() {
      inp.value = "";
      ["input", "keyup", "change", "search"].forEach(function (ev) {
        inp.dispatchEvent(new Event(ev, { bubbles: true }));
      });
      if (typeof window.renderizarDespensa === "function") {
        window.renderizarDespensa();
      }
      inp.focus();
    }

    inp.addEventListener("search", function () {
      if (!inp.value) recargarListaDespensa();
    });

    const cont = inp.parentElement;
    if (cont) {
      let encontroX = false;
      cont.querySelectorAll("button, span").forEach(function (el) {
        const t = (el.textContent || "").trim().toLowerCase();
        if (t === "×" || t === "✕" || t === "x") {
          encontroX = true;
          el.addEventListener("click", function (ev) {
            ev.preventDefault();
            recargarListaDespensa();
          }, true);
        }
      });
      if (!encontroX) {
        const btnX = document.createElement("button");
        btnX.type = "button";
        btnX.textContent = "✕";
        btnX.title = "Limpiar filtro";
        btnX.style.cssText = "border:none;background:transparent;font-size:15px;cursor:pointer;padding:0 6px;color:#475569;";
        btnX.addEventListener("click", recargarListaDespensa);
        inp.insertAdjacentElement("afterend", btnX);
      }
    }

    inp.dataset.b2Filtro = "1";
  }

  let timer = null;
  function aplicar() {
    clearTimeout(timer);
    timer = setTimeout(function () {
      estilizarSelectsProductos();
      configurarSelectsDespensa();
      configurarFiltroDespensa();
    }, 50);
  }

  document.addEventListener("DOMContentLoaded", aplicar);
  document.addEventListener("click", aplicar);
  new MutationObserver(aplicar).observe(document.documentElement, { childList: true, subtree: true });
})();

(function(){var st=document.createElement("style");st.textContent="h1 .mc-carrito-amarillo{font-size:1em!important;line-height:1!important;vertical-align:baseline!important;display:inline!important;filter:brightness(0) saturate(100%) invert(14%) sepia(55%) saturate(2600%) hue-rotate(202deg) brightness(86%) contrast(102%)!important;}.mc-carrito-amarillo{display:inline-block;filter:sepia(1) saturate(6) hue-rotate(5deg) brightness(1.08);}";document.head.appendChild(st);function pintarCarritos(raiz){var w=document.createTreeWalker(raiz||document.body,NodeFilter.SHOW_TEXT,null,false),n,lista=[];while((n=w.nextNode())){var p=n.parentElement;if(!p||p.closest("script,style,textarea,.mc-carrito-amarillo"))continue;if(n.nodeValue&&n.nodeValue.indexOf("🛒")!==-1)lista.push(n);}lista.forEach(function(nd){var partes=nd.nodeValue.split("🛒"),frag=document.createDocumentFragment();partes.forEach(function(txt,i){if(txt)frag.appendChild(document.createTextNode(txt));if(i<partes.length-1){var sp=document.createElement("span");sp.className="mc-carrito-amarillo";sp.textContent="🛒";frag.appendChild(sp);}});if(nd.parentNode)nd.parentNode.replaceChild(frag,nd);});}setInterval(function(){if(document.body)pintarCarritos(document.body);},1500);})();

(function(){function engancharXPC(){var inp=Array.from(document.querySelectorAll("input")).find(function(i){return /filtrar despensa/i.test(i.placeholder||"");});if(!inp||inp.dataset.xPcOk==="1")return;function repintar(){setTimeout(function(){if(inp.value.trim()===""){inp.dispatchEvent(new Event("input",{bubbles:true}));inp.dispatchEvent(new Event("change",{bubbles:true}));if(typeof window.renderizarDespensa==="function")window.renderizarDespensa();}},10);}inp.addEventListener("input",function(){if(inp.value==="")repintar();});inp.addEventListener("search",repintar);inp.addEventListener("mouseup",function(){setTimeout(function(){if(inp.value==="")repintar();},20);});inp.addEventListener("keyup",function(e){if(e.key==="Escape"){inp.value="";repintar();}});inp.dataset.xPcOk="1";}engancharXPC();setInterval(engancharXPC,1000);})();


(function(){var ultimoValor="";function cerrarZonasDOM(){document.querySelectorAll("details[open]").forEach(function(d){d.open=false;});["zonasDespensaAbiertas","_zonasDespensaAbiertas","despensaExpandida","zonasAbiertas"].forEach(function(k){if(window[k]&&typeof window[k]==="object")window[k]={};});}function envolver(){if(typeof window.renderizarDespensa!=="function"||window.renderizarDespensa._envuelta)return;var orig=window.renderizarDespensa;var nueva=function(){var inp=Array.from(document.querySelectorAll("input")).find(function(i){return /filtrar despensa/i.test(i.placeholder||"");});var actual=inp?(inp.value||"").trim():"";if(ultimoValor.length>0&&actual===""){cerrarZonasDOM();}ultimoValor=actual;var r=orig.apply(this,arguments);if(actual===""){document.querySelectorAll("details[open]").forEach(function(d){d.open=false;});}return r;};nueva._envuelta=true;window.renderizarDespensa=nueva;}envolver();setInterval(envolver,1000);})();


(function(){function pulsarOcultar(){var cont=document.getElementById("listaDespensa");if(!cont)return;cont.querySelectorAll("button").forEach(function(b){if((b.textContent||"").trim()==="Ocultar")b.click();});}function enganchar(){if(typeof window.limpiarInputManteniendoResultados!=="function"||window.limpiarInputManteniendoResultados._despV10)return;var orig=window.limpiarInputManteniendoResultados;var env=function(id){var r=orig.apply(this,arguments);if(id==="buscadorDespensa"){setTimeout(pulsarOcultar,0);}return r;};env._despV10=true;window.limpiarInputManteniendoResultados=env;}enganchar();setInterval(enganchar,1000);})();
