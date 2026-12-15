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
    const count = cards.filter((card) => !card.hidden).length;
    const message = document.documentElement.lang === 'en'
      ? `${count} ${count === 1 ? 'project' : 'projects'}`
      : `프로젝트 ${count}개`;
    document.querySelector('#filter-status').textContent = `${button.textContent}: ${message}`;
  });
}

const languageSwitch = document.querySelector('.language-switch');
if (languageSwitch) {
  const target = new URL(languageSwitch.href);
  const syncSection = () => {
    target.hash = window.location.hash;
    languageSwitch.href = target.href;
  };
  syncSection();
  window.addEventListener('hashchange', syncSection);
}
const printButton = document.querySelector('.print-button');
if (printButton) {
  printButton.hidden = false;
  printButton.addEventListener('click', () => window.print());
}
