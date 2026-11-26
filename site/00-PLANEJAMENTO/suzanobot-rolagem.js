(() => {
  'use strict';
  const columns = document.querySelector('.columns');
  const assistant = document.querySelector('.sideinfo > .assistant-area');
  if (!columns || !assistant) return;

  const desktop = window.matchMedia('(min-width: 851px)');
  let scheduled = false;
  let observedVideo = null;
  const sizes = new ResizeObserver(schedule);
  sizes.observe(columns);
  sizes.observe(assistant);

  function schedule() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(update);
  }

  function update() {
    scheduled = false;
    const video = document.querySelector('.support-card .video-wrap');
    if (video !== observedVideo) {
      if (observedVideo) sizes.unobserve(observedVideo);
      observedVideo = video;
      if (video) sizes.observe(video);
    }
    if (!desktop.matches || !video) {
      assistant.style.removeProperty('--suzanobot-deslocamento');
      return;
    }

    const previous = parseFloat(assistant.style.getPropertyValue('--suzanobot-deslocamento')) || 0;
    const card = assistant.getBoundingClientRect();
    const target = video.getBoundingClientRect();
    const initialCenter = card.top + card.height / 2 - previous;
    const videoCenter = target.top + target.height / 2;
    const visibleCenter = window.innerHeight / 2;
    const offset = Math.max(0, Math.min(videoCenter, visibleCenter) - initialCenter);
    assistant.style.setProperty('--suzanobot-deslocamento', `${offset}px`);
  }

  new MutationObserver(schedule).observe(columns, { childList: true, subtree: true });
  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', schedule, { passive: true });
  schedule();
})();
