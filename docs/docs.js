'use strict';
const byId = id => document.getElementById(id);
const search = byId('search'), statusFilter = byId('status');
const normalize = value => value.toLowerCase().replace(/[_-]/g, ' ').trim();
let limit = 12;
function render() {
  const query = normalize(search.value);
  const matches = catalog.filter(([id, family, status]) =>
    (!statusFilter.value || status === statusFilter.value) &&
    normalize([id, family, id === 'document_extract' ? 'invoice receipt' : ''].join(' ')).includes(query));
  byId('results').replaceChildren();
  for (const [id, family, status] of matches.slice(0, limit)) {
    const row = document.createElement('a'), name = document.createElement('b'), label = document.createElement('span');
    row.href = '../market/operation.html?id=' + encodeURIComponent(id);
    name.textContent = id;
    label.textContent = family + ' · ' + status;
    row.append(name, label);
    byId('results').append(row);
  }
  byId('total').textContent = matches.length ? 'Showing ' + Math.min(limit, matches.length) + ' of ' + matches.length : 'No matches. Try a shorter name or reset.';
  byId('more').hidden = matches.length <= limit;
}
function restart() { limit = 12; render(); }
search.addEventListener('input', restart);
statusFilter.addEventListener('change', restart);
byId('clear').onclick = () => { search.value = statusFilter.value = ''; restart(); search.focus(); };
byId('more').onclick = () => {
  const firstNew = limit;
  limit += 24;
  render();
  byId('results').children[firstNew]?.focus();
};
document.querySelectorAll('pre').forEach(block => {
  const button = document.createElement('button');
  button.textContent = 'Copy';
  button.onclick = async () => {
    try { await navigator.clipboard.writeText(block.innerText); button.textContent = 'Copied'; }
    catch { const range = document.createRange(); range.selectNodeContents(block); const selection = window.getSelection(); selection.removeAllRanges(); selection.addRange(range); button.textContent = 'Selected — copy manually'; }
    setTimeout(() => { button.textContent = 'Copy'; }, 2500);
  };
  block.after(button);
});
function indicate() {
  const active = [...document.querySelectorAll('main section')].filter(s => s.getBoundingClientRect().top < innerHeight * .35).pop();
  for (const link of document.querySelectorAll('nav a')) {
    if (active && link.hash === '#' + active.id) link.setAttribute('aria-current','location');
    else link.removeAttribute('aria-current');
  }
}
window.addEventListener('scroll', indicate, {passive:true});
indicate();
render();
