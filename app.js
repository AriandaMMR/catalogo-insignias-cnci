const catalog = document.querySelector('#catalog');
const search = document.querySelector('#search');
const count = document.querySelector('#count');
const availableOnly = document.querySelector('#availableOnly');

let data = [];

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;'
}[c]));

function copyText(b) {
  // Copia únicamente la descripción, sin incluir el título.
  const text = b.description;

  navigator.clipboard.writeText(text).then(() => {
    const el = document.querySelector(`[data-copy="${b.id}"]`);

    if (el) {
      el.textContent = '¡Copiado!';
      setTimeout(() => el.textContent = 'Copiar texto', 1400);
    }
  }).catch(() => {
    alert('No se pudo copiar automáticamente.');
  });
}

function render() {
  const q = search.value.trim().toLocaleLowerCase('es');

  const filtered = data.filter(s => {
    const match = [
      s.code,
      s.name,
      ...s.badges.map(b => b.title)
    ].join(' ').toLocaleLowerCase('es').includes(q);

    return match && (
      !availableOnly.checked || s.badges.some(b => b.image)
    );
  });

  count.textContent = `${filtered.length} de ${data.length} materias`;

  if (!filtered.length) {
    catalog.innerHTML = `
      <div class="empty">
        No encontramos resultados. Prueba con otro nombre o identificador.
      </div>
    `;
    return;
  }

  catalog.innerHTML = filtered.map(s => {
    const ready = s.badges.filter(b => b.image).length;
    const work = s.status === 'En elaboración';

    return `
      <article class="subject">
        <div class="subject-head">
          <div>
            <div class="subject-code">
              ${esc(s.code)} · ${ready}/3 insignias disponibles
            </div>
            <h2>${esc(s.name)}</h2>
          </div>

          <span class="state ${work ? 'work' : ''}">
            ${work ? 'En elaboración' : 'Activa'}
          </span>
        </div>

        <div class="badges">
          ${s.badges.map(b => `
            <section class="badge-card">
              <div class="type">${esc(b.type)}</div>
              <h3>${esc(b.title)}</h3>

              ${b.image ? `
                <img
                  class="preview"
                  src="${esc(b.image)}"
                  alt="${esc(b.title)}"
                  loading="lazy"
                >
              ` : `
                <div
                  class="preview"
                  style="display:grid;place-items:center;color:#8791a3;font-size:13px"
                >
                  ${work ? 'Insignia en elaboración' : 'Imagen pendiente'}
                </div>
              `}

              <p class="desc">${esc(b.description)}</p>

              <div class="actions">
                ${b.image ? `
                  <a
                    class="btn primary"
                    href="${esc(b.image)}"
                    download
                  >
                    Descargar PNG
                  </a>

                  <button
                    class="btn secondary"
                    data-copy="${esc(b.id)}"
                  >
                    Copiar texto
                  </button>
                ` : `
                  <span class="btn disabled">No disponible aún</span>
                `}
              </div>
            </section>
          `).join('')}
        </div>

        ${ready ? `
          <div class="zipline">
            <a
              class="btn orange"
              href="descargas/${esc(s.code)}.zip"
              download
            >
              Descargar insignias disponibles (${ready}) ↓
            </a>
          </div>
        ` : ''}
      </article>
    `;
  }).join('');

  filtered.forEach(s => {
    s.badges.forEach(b => {
      const btn = document.querySelector(`[data-copy="${b.id}"]`);

      if (btn) {
        btn.addEventListener('click', () => copyText(b));
      }
    });
  });
}

fetch('data/catalogo.json')
  .then(r => r.json())
  .then(d => {
    data = d;
    render();
  })
  .catch(() => {
    catalog.innerHTML = `
      <div class="empty">
        No se pudo cargar el catálogo. Verifica que el sitio se haya
        publicado con la carpeta completa.
      </div>
    `;
  });

search.addEventListener('input', render);
availableOnly.addEventListener('change', render);