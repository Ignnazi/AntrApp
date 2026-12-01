(function () {
  const formulario = document.getElementById('formulario-evaluacion');
  if (!formulario) return;

  const cuerpo = document.getElementById('resultados-cuerpo');
  const alertas = document.getElementById('alertas');
  const insignia = document.getElementById('insignia-ecuacion');
  const botonGuardar = document.getElementById('boton-guardar');
  const CIRCUNFERENCIA = 2 * Math.PI * 50;

  const NOMBRES = {
    faulkner: 'Faulkner',
    durnin_womersley: 'Durnin-Womersley',
    ninguna: 'Sin ecuación',
  };

  function valorNumero(id) {
    const elemento = document.getElementById(id);
    if (!elemento || elemento.value.trim() === '') return null;
    const numero = Number(elemento.value);
    return Number.isFinite(numero) ? numero : null;
  }

  function leerDatos() {
    const pliegues = [];
    document.querySelectorAll('[data-sitio]').forEach((casilla) => {
      if (!casilla.checked) return;
      const sitio = casilla.dataset.sitio;
      const entrada = document.querySelector(`[data-valor="${sitio}"]`);
      if (!entrada || entrada.value.trim() === '') return;
      const valor = Number(entrada.value);
      if (Number.isFinite(valor)) pliegues.push({ sitio, valor_mm: valor });
    });

    const id = document.getElementById('evaluado_id').value;

    return {
      evaluado_id: id ? Number(id) : null,
      rut_id: document.getElementById('rut_id').value.trim(),
      nombre_completo: document.getElementById('nombre_completo').value.trim(),
      fecha_nacimiento: document.getElementById('fecha_nacimiento').value || null,
      sexo: document.getElementById('sexo').value,
      peso_kg: valorNumero('peso_kg'),
      talla_m: valorNumero('talla_m'),
      perimetro_cintura_cm: valorNumero('perimetro_cintura_cm'),
      perimetro_cadera_cm: valorNumero('perimetro_cadera_cm'),
      perimetro_brazo_cm: valorNumero('perimetro_brazo_cm'),
      ecuacion: document.getElementById('ecuacion').value,
      observaciones: document.getElementById('observaciones').value.trim(),
      pliegues,
    };
  }

  function campoDe(alerta) {
    if (alerta.campo.startsWith('pliegue.')) {
      const sitio = alerta.campo.slice(8);
      return document.querySelector(`[data-valor="${sitio}"]`);
    }
    return document.getElementById(alerta.campo);
  }

  function marcarCampos(lista) {
    document.querySelectorAll('.fuera').forEach((elemento) => {
      elemento.classList.remove('fuera');
    });
    lista.forEach((alerta) => {
      const campo = campoDe(alerta);
      if (campo) campo.classList.add('fuera');
    });
  }

  function mostrarAlertas(lista) {
    marcarCampos(lista);

    if (!lista.length) {
      alertas.hidden = true;
      alertas.innerHTML = '';
      return;
    }

    alertas.hidden = false;
    alertas.innerHTML =
      '<strong>Datos fuera de rango biológico</strong><ul>' +
      lista.map((a) => `<li>${a.mensaje}</li>`).join('') +
      '</ul>';
  }

  function indicador(nombre, valor, sufijo, clase, estado) {
    const claseEstado = estado === 'alerta' ? 'alerta' : estado === 'ok' ? 'ok' : '';
    return `
      <div class="indicador">
        <div class="indicador-fila">
          <span class="indicador-nombre">${nombre}</span>
          <span class="indicador-valor">${valor}<span class="tenue">${sufijo || ''}</span></span>
        </div>
        <div class="indicador-clase ${claseEstado}">${clase}</div>
      </div>`;
  }

  function anillo(porcentaje, kgGrasa, kgMagra) {
    const valor = Math.min(Math.max(Number(porcentaje), 0), 100);
    const recorrido = (valor / 100) * CIRCUNFERENCIA;
    return `
      <div class="composicion">
        <div class="anillo">
          <svg class="anillo-svg" viewBox="0 0 120 120" aria-hidden="true">
            <circle class="anillo-pista" cx="60" cy="60" r="50"/>
            <circle class="anillo-trazo" cx="60" cy="60" r="50"
                    style="stroke-dasharray:${recorrido.toFixed(1)} ${CIRCUNFERENCIA.toFixed(1)}"/>
          </svg>
          <div class="anillo-centro">
            <div class="anillo-valor">${AntrApp.numero(valor)}<span>%</span></div>
            <div class="anillo-etiqueta">masa grasa</div>
          </div>
        </div>
        <div class="composicion-leyenda">
          <span><i class="punto grasa"></i>Grasa ${AntrApp.numero(kgGrasa)} kg</span>
          <span><i class="punto magra"></i>Magra ${AntrApp.numero(kgMagra)} kg</span>
        </div>
      </div>`;
  }

  function renderizar(datos) {
    if (!datos.valido) {
      mostrarAlertas(datos.alertas || []);
      insignia.textContent = '—';
      cuerpo.innerHTML =
        '<p class="tenue">El cálculo está bloqueado hasta corregir los datos marcados.</p>';
      return;
    }

    mostrarAlertas([]);
    const r = datos.resultado;
    insignia.textContent = NOMBRES[r.formula_utilizada] || r.formula_utilizada;

    const composicion =
      r.pct_masa_grasa !== null && r.pct_masa_grasa !== undefined
        ? anillo(r.pct_masa_grasa, r.kg_masa_grasa, r.kg_masa_libre_grasa)
        : '';

    const advertencias = (r.advertencias || []).length
      ? `<div class="alertas">${r.advertencias.map((a) => `<div>${a}</div>`).join('')}</div>`
      : '';

    const recomendaciones = (datos.recomendaciones || []).length
      ? `<ul class="recomendaciones-lista">${datos.recomendaciones
          .map((texto) => `<li>${texto}</li>`)
          .join('')}</ul>`
      : '';

    cuerpo.innerHTML =
      composicion +
      indicador('IMC', AntrApp.numero(r.imc), ' kg/m²', r.clasificacion_imc) +
      indicador('Índice cintura-cadera', AntrApp.numero(r.icc, 3), '', r.clasificacion_icc,
        r.clasificacion_icc === 'Riesgo elevado' ? 'alerta' : 'ok') +
      indicador('Masa grasa', AntrApp.numero(r.pct_masa_grasa), ' %', r.clasificacion_grasa) +
      advertencias +
      recomendaciones +
      '<div class="acciones-guardar" id="acciones-guardar"></div>';
  }

  const calcular = AntrApp.retrasar(async () => {
    const datos = leerDatos();
    const vacio =
      datos.peso_kg === null &&
      datos.talla_m === null &&
      datos.pliegues.length === 0;
    if (vacio) return;

    const respuesta = await AntrApp.publicar('/api/calcular', datos);
    if (!respuesta.ok) return;
    renderizar(respuesta.datos);
  }, 280);

  async function guardar() {
    const datos = leerDatos();
    botonGuardar.disabled = true;
    botonGuardar.textContent = 'Guardando…';

    const respuesta = await AntrApp.publicar('/api/evaluaciones', datos);

    botonGuardar.disabled = false;
    botonGuardar.textContent = 'Guardar evaluación';

    if (!respuesta.ok) {
      AntrApp.avisar(respuesta.datos.detail || 'No se pudo guardar la evaluación', 'error');
      return;
    }
    if (!respuesta.datos.valido) {
      renderizar(respuesta.datos);
      AntrApp.avisar('Hay datos fuera de rango', 'error');
      return;
    }

    document.getElementById('evaluado_id').value = respuesta.datos.evaluado_id;
    renderizar(respuesta.datos);

    const contenedor = document.getElementById('acciones-guardar');
    if (contenedor) {
      contenedor.innerHTML = `
        <a class="boton primario" href="/api/evaluaciones/${respuesta.datos.evaluacion_id}/pdf">
          Descargar reporte PDF
        </a>
        <a class="boton" href="/historial/${respuesta.datos.evaluado_id}">Ver ficha del evaluado</a>`;
    }

    AntrApp.avisar('Evaluación guardada correctamente', 'ok');
  }

  formulario.addEventListener('input', calcular);
  formulario.addEventListener('change', calcular);

  document.querySelectorAll('[data-valor]').forEach((entrada) => {
    entrada.addEventListener('input', () => {
      const casilla = document.querySelector(`[data-sitio="${entrada.dataset.valor}"]`);
      if (casilla && entrada.value.trim() !== '') casilla.checked = true;
    });
  });

  document.querySelectorAll('[data-sitio]').forEach((casilla) => {
    casilla.addEventListener('change', () => {
      const entrada = document.querySelector(`[data-valor="${casilla.dataset.sitio}"]`);
      if (entrada && !casilla.checked) entrada.value = '';
    });
  });

  botonGuardar.addEventListener('click', guardar);
})();
