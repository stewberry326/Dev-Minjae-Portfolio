const filterGroup = document.querySelector('.filters');
if (filterGroup) {
  filterGroup.hidden = false;
  const buttons = [...filterGroup.querySelectorAll('button')];
  const cards = [...document.querySelectorAll('.project-card')];
  filterGroup.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-filter]');
    if (!button) return;
    const category = button.dataset.filter;
    buttons.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
    cards.forEach((card) => { card.hidden = category !== 'all' && card.dataset.category !== category; });
    document.querySelector('#filter-status').textContent = `${button.textContent}: 프로젝트 ${cards.filter((card) => !card.hidden).length}개`;
  });
}
const printButton = document.querySelector('.print-button');
if (printButton) {
  printButton.hidden = false;
  printButton.addEventListener('click', () => window.print());
}
