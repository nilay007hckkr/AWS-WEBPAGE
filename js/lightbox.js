// Photo viewer: tap an event photo (or press Enter on its strip) and it grows into a full-screen view. Loaded after the page by js/main.js.
// The native <dialog> gives focus, Esc and Android Back; no history entries, so one Back still leaves the page.
(() => {
  if (!window.HTMLDialogElement) return; // Safari < 15.4: no viewer, the strips still work
  const root = document.documentElement;
  document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: 'css/lightbox.css' }));
  const dlg = document.createElement('dialog'), big = new Image(), cap = document.createElement('p'), x = document.createElement('button');
  dlg.className = 'lightbox'; dlg.setAttribute('aria-labelledby', 'lb-cap');
  big.alt = ''; cap.id = 'lb-cap'; // the caption carries the alt text, so it is read once
  x.type = 'button'; x.className = 'pill round'; x.textContent = '✕'; x.setAttribute('aria-label', 'Close photo');
  dlg.append(big, cap, x); document.body.append(dlg);
  let from = null; // the print it opened from

  // the two elements swap the name, so the browser morphs one into the other; no motion: it just happens
  function morph(a, b, change) {
    if (!document.startViewTransition || root.classList.contains('still') || matchMedia('(prefers-reduced-motion: reduce)').matches) return change();
    a.style.viewTransitionName = 'photo';
    document.startViewTransition(() => { a.style.viewTransitionName = ''; b.style.viewTransitionName = 'photo'; change(); })
      .finished.finally(() => { b.style.viewTransitionName = ''; });
  }
  function open(print) {
    const img = print.querySelector('img');
    from = print;
    big.style.setProperty('--r', img.offsetWidth / img.offsetHeight);
    big.src = img.currentSrc; cap.textContent = img.alt; // the print's own file is already decoded: no empty frame
    if (img.srcset) { // then the sharp file, once decoded off to the side (not inside the transition: it would hold the screen still)
      const hi = new Image(); hi.sizes = '100vw'; hi.srcset = img.srcset;
      hi.decode().then(() => { if (from === print) big.src = hi.currentSrc; }, () => { }); // not dlg.open: a cached file decodes before showModal
    }
    document.dispatchEvent(new CustomEvent('viewer', { detail: true })); // the strips hold still behind it (js/main.js)
    morph(print, big, () => dlg.showModal());
  }
  // turning the phone while it was open can leave the print off screen: bring it back (the window only; the rail must not scroll)
  const back = () => { const r = from.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) scrollBy({ top: r.top - (innerHeight - r.height) / 2, behavior: 'instant' }); };
  const close = () => dlg.open && morph(big, from, () => { dlg.close(); back(); });
  dlg.addEventListener('close', () => { back(); document.dispatchEvent(new CustomEvent('viewer', { detail: false })); }); // every way it closes (Esc and Android Back close it natively, without close()); the strips turn on
  x.addEventListener('click', close);
  dlg.addEventListener('click', e => { if (e.target === dlg) close(); }); // a tap beside the photo

  document.querySelectorAll('.rail').forEach(rail => {
    // a tap, not a drag: main.js captures the pointer on the rail, so only pointerdown still knows which print was touched
    let down = null;
    rail.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, t: e.timeStamp, print: e.target.closest('.print') }; });
    rail.addEventListener('pointercancel', () => { down = null; }); // the page scrolled instead
    rail.addEventListener('click', e => {
      if (down?.print && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 10 && e.timeStamp - down.t < 500) open(down.print);
      down = null;
    });
    const middle = () => {
      const box = rail.getBoundingClientRect(), off = el => { const r = el.getBoundingClientRect(); return Math.abs(r.left + r.width / 2 - box.left - box.width / 2); };
      return [...rail.children].reduce((a, b) => off(b) < off(a) ? b : a);
    };
    // Enter on key down (cancelled, so its keypress cannot press Close), Space on key up, like a button
    rail.addEventListener('keydown', e => { if (e.key === ' ') e.preventDefault(); else if (e.key === 'Enter' && !e.repeat) { e.preventDefault(); open(middle()); } });
    rail.addEventListener('keyup', e => { if (e.key === ' ') open(middle()); });
    rail.setAttribute('aria-label', rail.getAttribute('aria-label') + '. Press Enter to see the middle photo full screen');
  });
})();
