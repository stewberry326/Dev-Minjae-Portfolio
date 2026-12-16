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

const notes = document.querySelector('.work-notes');
if (notes && matchMedia('(max-width: 760px)').matches && location.hash !== '#approach') {
  notes.open = false;
}

const contents = document.querySelector('.case-sidebar nav');
if (contents) {
  const links = [...contents.querySelectorAll('a')];
  const sections = links.map(link => document.querySelector(link.hash));
  const markSection = () => {
    const index = sections.findLastIndex(section => section.getBoundingClientRect().top <= 120);
    links.forEach((link, i) => {
      if (i === index) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  };
  markSection();
  window.addEventListener('scroll', markSection, { passive: true });
  window.addEventListener('resize', markSection);
}

const demo = document.querySelector('[data-demo]');
if (demo) {
  const english = document.documentElement.lang === 'en';
  const entry = demo.querySelector('[data-message]');
  const message = entry.textContent;
  const speak = demo.querySelector('[data-speak]');
  const replay = demo.querySelector('[data-replay]');
  const status = demo.querySelector('[role="status"]');
  const initialStatus = status.textContent;
  const historyRow = demo.querySelector('.sample-history');
  const unavailable = english
    ? 'Audio is unavailable here. You can still try the replay controls.'
    : '이 환경에서는 음성이 나오지 않아요. 다시 듣기 동작은 확인할 수 있습니다.';

  function play() {
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) {
      status.textContent = unavailable;
      return;
    }
    const speech = new SpeechSynthesisUtterance(message);
    speech.lang = english ? 'en-US' : 'ko-KR';
    speech.onstart = () => {
      status.textContent = english ? 'Reading aloud…' : '읽는 중…';
    };
    speech.onend = () => {
      status.textContent = english ? 'Replay the message without typing again.' : '다시 입력할 필요 없이 같은 문장을 들려줄 수 있어요.';
    };
    speech.onerror = event => {
      if (!['canceled', 'interrupted'].includes(event.error)) status.textContent = unavailable;
    };
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(speech);
  }

  speak.hidden = false;
  speak.addEventListener('click', () => {
    entry.textContent = english ? 'The text field clears after playback.' : '재생하면 입력창이 비워집니다.';
    historyRow.hidden = false;
    speak.hidden = true;
    replay.focus({ preventScroll: true });
    play();
  });
  replay.addEventListener('click', play);
  demo.querySelector('[data-reset]').addEventListener('click', () => {
    window.speechSynthesis?.cancel();
    entry.textContent = message;
    historyRow.hidden = true;
    speak.hidden = false;
    status.textContent = initialStatus;
    speak.focus({ preventScroll: true });
  });
  window.addEventListener('pagehide', () => window.speechSynthesis?.cancel());
}
