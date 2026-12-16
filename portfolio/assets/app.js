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
