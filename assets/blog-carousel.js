(function () {
  const track = document.getElementById('home-blog-track');
  if (!track) return;
  const previous = document.querySelector('[data-blog-scroll="-1"]');
  const next = document.querySelector('[data-blog-scroll="1"]');
  const mobile = window.matchMedia('(max-width: 760px)');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const cards = Array.from(track.children);
  const pause = document.createElement('button');
  pause.type = 'button';
  pause.className = 'cv-blog-pause';
  previous.after(pause);
  let paused = motion.matches;
  let visible = false;
  let touching = false;
  let timer;
  function activeIndex() {
    return cards.reduce((closest, card, index) => {
      const offset = card.offsetLeft - cards[0].offsetLeft;
      const previousOffset = cards[closest].offsetLeft - cards[0].offsetLeft;
      return Math.abs(offset - track.scrollLeft) < Math.abs(previousOffset - track.scrollLeft) ? index : closest;
    }, 0);
  }
  function goTo(index) {
    if (!cards.length) return;
    const target = (index + cards.length) % cards.length;
    const left = cards[target].offsetLeft - cards[0].offsetLeft;
    track.scrollTo({left, behavior: motion.matches || Math.abs(target - activeIndex()) > 1 ? 'auto' : 'smooth'});
  }
  function updateControls() {
    previous.disabled = cards.length < 2;
    next.disabled = cards.length < 2;
    pause.textContent = paused ? 'Riproduci' : 'Pausa';
    pause.setAttribute('aria-label', paused ? 'Avvia scorrimento automatico' : 'Metti in pausa lo scorrimento automatico');
  }
  function schedule() {
    clearInterval(timer);
    if (mobile.matches && visible && !paused && !touching && !document.hidden && cards.length > 1) {
      timer = setInterval(() => {
        if (!track.contains(document.activeElement)) goTo(activeIndex() + 1);
      }, 5000);
    }
  }
  function move(direction) {
    goTo(activeIndex() + direction);
    schedule();
  }
  previous.addEventListener('click', () => move(-1));
  next.addEventListener('click', () => move(1));
  pause.addEventListener('click', () => { paused = !paused; updateControls(); schedule(); });
  track.addEventListener('touchstart', () => { touching = true; schedule(); }, {passive: true});
  function endTouch() { touching = false; schedule(); }
  track.addEventListener('touchend', endTouch, {passive: true});
  track.addEventListener('touchcancel', endTouch, {passive: true});
  mobile.addEventListener('change', schedule);
  motion.addEventListener('change', () => { paused = motion.matches; updateControls(); schedule(); });
  document.addEventListener('visibilitychange', schedule);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => { visible = entries[0].isIntersecting; schedule(); }, {threshold: 0.35}).observe(track);
  } else {
    visible = true;
  }
  updateControls();
  schedule();
}());
