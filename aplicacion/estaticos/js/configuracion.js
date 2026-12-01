(function () {
  const formulario = document.getElementById('formulario-config');
  if (!formulario) return;

  formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();

    const respuesta = await AntrApp.publicar('/api/config', {
      nombre_profesional: document.getElementById('nombre_profesional').value.trim(),
      titulo_rol: document.getElementById('titulo_rol').value.trim(),
      ecuacion_defecto: document.getElementById('ecuacion_defecto').value,
    });

    if (respuesta.ok) {
      AntrApp.avisar('Configuración guardada', 'ok');
    } else {
      AntrApp.avisar('No se pudo guardar la configuración', 'error');
    }
  });
})();
