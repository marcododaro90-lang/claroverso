(function () {
  const track = document.getElementById('home-blog-track');
  if (!track) return;
  const previous = document.querySelector('[data-blog-scroll="-1"]');
  const next = document.querySelector('[data-blog-scroll="1"]');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  function updateButtons() {
    previous.disabled = track.scrollLeft <= 2;
    next.disabled = track.scrollLeft >= track.scrollWidth - track.clientWidth - 2;
  }
  function move(direction) {
    const cards = [...track.children];
    const step = cards.length > 1 ? cards[1].offsetLeft - cards[0].offsetLeft : track.clientWidth;
    track.scrollBy({left: direction * step, behavior: motion.matches ? 'auto' : 'smooth'});
  }
  previous.addEventListener('click', () => move(-1));
  next.addEventListener('click', () => move(1));
  track.addEventListener('scroll', updateButtons, {passive: true});
  window.addEventListener('resize', updateButtons);
  updateButtons();
}());
