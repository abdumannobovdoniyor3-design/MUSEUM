const form = document.getElementById('museumForm');
const creator = document.getElementById('creator');
const viewer = document.getElementById('viewer');
const statusEl = document.getElementById('status');
const chars = {bear:'🐻', person:'🧑', girl:'👩'};
const themes = {winter:'winter',newyear:'newyear',history:'history',simple:'simple',friendly:'friendly'};

function showMuseum(data) {
  creator.classList.add('hidden'); viewer.classList.remove('hidden');
  document.getElementById('viewTitle').textContent = data.title;
  document.getElementById('viewRecipient').textContent = data.recipient;
  document.getElementById('viewCharacter').textContent = chars[data.character] || '🐻';
  document.getElementById('viewMessage').textContent = data.message;
  const mediaBox = document.getElementById('viewMedia'); mediaBox.innerHTML = '';
  (data.media || []).forEach(item => {
    const el = document.createElement(item.kind === 'video' ? 'video' : 'img');
    el.src = item.url;
    if (item.kind === 'video') { el.controls = true; el.playsInline = true; }
    else el.alt = 'Muzey xotirasi';
    mediaBox.appendChild(el);
  });
  document.body.dataset.theme = data.theme || 'simple';
  document.getElementById('share').dataset.url = location.href;
}
form.addEventListener('submit', async e => {
  e.preventDefault(); const button = form.querySelector('button[type=submit]');
  button.disabled = true; statusEl.textContent = 'Muzey tayyorlanmoqda...';
  try {
    const fd = new FormData(form);
    const response = await fetch('/api/museums', {method:'POST',body:fd});
    if (!response.ok) throw new Error('Server xatosi. Qayta urinib ko‘ring.');
    const result = await response.json();
    location.href = result.url;
  } catch(err) { statusEl.textContent = err.message; button.disabled = false; }
});
async function loadMuseum(id) {
  try {
    const r = await fetch('/api/museums/' + encodeURIComponent(id));
    if (!r.ok) throw new Error('Bu muzey topilmadi.');
    showMuseum(await r.json());
  } catch(e) { creator.classList.remove('hidden'); statusEl.textContent = e.message; }
}
const match = location.pathname.match(/^\/m\/([a-f0-9]+)$/);
if (match) loadMuseum(match[1]);
document.getElementById('back').addEventListener('click', () => {
  history.pushState({},'', '/'); viewer.classList.add('hidden'); creator.classList.remove('hidden');
});
document.getElementById('share').addEventListener('click', async () => {
  const url = location.href;
  try { await navigator.clipboard.writeText(url); document.getElementById('shareStatus').textContent = 'Havola nusxalandi. Uni Telegram orqali yuborishingiz mumkin.'; }
  catch { document.getElementById('shareStatus').textContent = url; }
});
