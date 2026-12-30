'use strict';
const form = document.querySelector('form');
const input = form.querySelector('input');
const output = form.querySelector('output');
const items = [...document.querySelectorAll('#faq details, [data-offer]')];
const normalize = text => text.normalize('NFKC').toLowerCase();
function filter(query) {
  let visible = 0;
  for (const item of items) {
    item.hidden = !normalize(item.textContent).includes(normalize(query.trim()));
    if (!item.hidden) visible++;
  }
  output.textContent = visible ? visible + ' / ' + items.length : output.dataset.empty;
}
function move(id) {
  const item = items.find(node => node.id === id);
  if (!item) return;
  if (item.hidden) form.reset();
  if (item.matches('details')) item.open = true;
  item.scrollIntoView();
}
function updateLinks(id) {
  document.querySelectorAll('#langs a').forEach(a => { a.hash = id; });
}
function follow() {
  const id = location.hash.slice(1);
  if (id === 'langs') return;
  updateLinks(items.some(node => node.id === id) ? id : '');
  move(id);
}
for (const row of document.querySelectorAll('#faq details')) {
  row.addEventListener('toggle', () => { if (row.open) updateLinks(row.id); });
}
form.hidden = false;
form.addEventListener('submit', e => e.preventDefault());
form.addEventListener('reset', () => filter(''));
input.addEventListener('input', () => filter(input.value));
window.addEventListener('hashchange', follow);
filter('');
follow();
