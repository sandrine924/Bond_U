/* bondU offline layer: connectivity pill, IndexedDB outbox, sync on reconnect. */

// ---------- tiny IndexedDB wrapper ----------
const dbOpen = () => new Promise((resolve, reject) => {
  const r = indexedDB.open('bondu', 1);
  r.onupgradeneeded = () => {
    const d = r.result;
    if (!d.objectStoreNames.contains('outbox')) {
      d.createObjectStore('outbox', { keyPath: 'id', autoIncrement: true });
    }
    if (!d.objectStoreNames.contains('content')) {
      d.createObjectStore('content');
    }
  };
  r.onsuccess = () => resolve(r.result);
  r.onerror = () => reject(r.error);
});

const idb = {
  async all(store) {
    const d = await dbOpen();
    return new Promise((res) => {
      const q = d.transaction(store).objectStore(store).getAll();
      q.onsuccess = () => res(q.result || []);
      q.onerror = () => res([]);
    });
  },
  async add(store, value) {
    const d = await dbOpen();
    return new Promise((res) => {
      const t = d.transaction(store, 'readwrite');
      t.objectStore(store).add(value);
      t.oncomplete = res;
    });
  },
  async put(store, value, key) {
    const d = await dbOpen();
    return new Promise((res) => {
      const t = d.transaction(store, 'readwrite');
      t.objectStore(store).put(value, key);
      t.oncomplete = res;
    });
  },
  async clear(store) {
    const d = await dbOpen();
    return new Promise((res) => {
      const t = d.transaction(store, 'readwrite');
      t.objectStore(store).clear();
      t.oncomplete = res;
    });
  },
};

// ---------- connection pill + sync bar ----------
async function renderConn() {
  const pill = document.getElementById('conn');
  if (pill) {
    pill.textContent = navigator.onLine ? '● Online' : '● Offline';
    pill.className = 'tag ' + (navigator.onLine ? 'ok' : '');
  }
  const bar = document.getElementById('syncbar');
  if (!bar) return;
  const queued = await idb.all('outbox');
  if (!navigator.onLine || queued.length) {
    bar.hidden = false;
    bar.textContent = !navigator.onLine
      ? `Offline — progress saved locally${queued.length ? ` · ${queued.length} item(s) to sync` : ''}`
      : `Syncing ${queued.length} item(s)…`;
  } else {
    bar.hidden = true;
  }
}

window.addEventListener('online', () => { renderConn(); flushOutbox(); });
window.addEventListener('offline', () => renderConn());

// ---------- intercept offline-capable POST forms ----------
document.addEventListener('submit', async (e) => {
  const form = e.target;
  if (!form.matches('form[data-offline]')) return;
  e.preventDefault();

  const data = Object.fromEntries(new FormData(form).entries());
  const kind = form.dataset.offline;
  const course = form.dataset.course;

  // Build payload the API expects
  let payload;
  if (kind === 'module_done') {
    payload = { kind, course, order: parseInt(form.dataset.order, 10) };
  } else if (kind === 'exam_attempt') {
    // answers are named q<pk>; strip prefix to match services.submit_exam
    const answers = {};
    for (const [k, v] of Object.entries(data)) {
      if (k.startsWith('q')) answers[k] = v;
    }
    payload = { kind, course, answers };
  } else {
    return;
  }

  if (navigator.onLine) {
    // Try the real endpoint first (live scoring)
    try {
      const csrf = form.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
      const res = await fetch(form.action, {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrf,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });
      if (res.ok || res.redirected) {
        // Server accepted — reload to show fresh state
        location.href = res.url || form.action;
        return;
      }
    } catch (_) {
      // fall through to queue
    }
  }

  // Offline (or online attempt failed) → queue locally and optimistically update UI
  await idb.add('outbox', payload);

  if (kind === 'module_done') {
    const btn = form.querySelector('button');
    if (btn) {
      btn.textContent = 'Saved locally ✓';
      btn.disabled = true;
    }
  } else if (kind === 'exam_attempt') {
    form.insertAdjacentHTML(
      'afterend',
      '<p class="tag">Answer saved — will be scored when back online.</p>'
    );
    form.querySelectorAll('button, input').forEach((el) => (el.disabled = true));
  }
  renderConn();
});

// ---------- flush outbox when back online ----------
async function flushOutbox() {
  if (!navigator.onLine) return;
  const items = await idb.all('outbox');
  if (!items.length) return;

  const csrf = document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
  try {
    const res = await fetch('/learn/api/sync/', {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrf,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ outbox: items }),
    });
    if (!res.ok) return;
    const out = await res.json();
    if (out.accepted + out.rejected >= items.length) {
      await idb.clear('outbox');
      renderConn();
      if (location.pathname.startsWith('/learn/')) location.reload();
    }
  } catch (_) {
    // still offline, leave items queued
  }
}

// ---------- cache content on load ----------
async function cacheContent() {
  if (!navigator.onLine) return;
  try {
    const res = await fetch('/learn/api/content/');
    if (!res.ok) return;               // 302 → login; don't cache
    const data = await res.json();
    await idb.put('content', data, 'dump');
    localStorage.setItem('bondu_content_ver', String(data.version));
    const foot = document.getElementById('cachever');
    if (foot) foot.textContent = 'Content cached: ' + new Date().toLocaleDateString();
  } catch (_) {}
}

// ---------- kiosk mode via ?kiosk=1 ----------
if (new URLSearchParams(location.search).get('kiosk')) {
  document.body.classList.add('kiosk');
}

// ---------- register SW and bootstrap ----------
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/static/js/sw.js').catch(() => {});
}
renderConn();
cacheContent();