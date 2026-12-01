const AntrApp = (() => {
  let temporizadorAviso = null;

  async function peticion(url, opciones = {}) {
    const respuesta = await fetch(url, {
      headers: { 'Content-Type': 'application/json' },
      ...opciones,
    });
    let datos = {};
    try {
      datos = await respuesta.json();
    } catch {
      datos = {};
    }
    return { ok: respuesta.ok, estado: respuesta.status, datos };
  }

  function publicar(url, cuerpo) {
    return peticion(url, { method: 'POST', body: JSON.stringify(cuerpo) });
  }

  function avisar(mensaje, tipo = 'ok') {
    const elemento = document.getElementById('aviso');
    if (!elemento) return;
    elemento.textContent = mensaje;
    elemento.className = `aviso ${tipo}`;
    elemento.hidden = false;
    clearTimeout(temporizadorAviso);
    temporizadorAviso = setTimeout(() => {
      elemento.hidden = true;
    }, 3800);
  }

  function numero(valor, decimales = 1) {
    if (valor === null || valor === undefined || valor === '') return '—';
    const n = Number(valor);
    if (!Number.isFinite(n)) return '—';
    return n.toFixed(decimales);
  }

  function retrasar(fn, espera = 260) {
    let temporizador;
    return (...args) => {
      clearTimeout(temporizador);
      temporizador = setTimeout(() => fn(...args), espera);
    };
  }

  return { peticion, publicar, avisar, numero, retrasar };
})();
