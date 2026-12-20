// Site-wide behavior: mode toggle, easter eggs, overlays, console greeting. Ported from the sandbox.
const body = document.body;
const toast = document.getElementById('toast');
let toastTimer: number | undefined;
export const say = (m: string) => {
  if (!toast) return;
  toast.textContent = m;
  toast.classList.add('on');
  clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove('on'), 2600);
};
(window as any).bsbSay = say;

const toggleBtn = document.getElementById('toggle');
const syncToggle = () => toggleBtn?.setAttribute('aria-pressed', String(body.classList.contains('underlayer')));
syncToggle();
const flip = (quiet = false) => {
  body.classList.toggle('underlayer');
  const on = body.classList.contains('underlayer');
  try { localStorage.setItem('bsb-mode', on ? 'underlayer' : 'paper'); } catch (e) { /* storage blocked */ }
  syncToggle();
  window.dispatchEvent(new CustomEvent('bsb:mode', { detail: { underlayer: on } }));
  if (!quiet) say(on ? 'underlayer: the page, as data' : 'paper');
};
document.querySelectorAll<HTMLElement>('#toggle, [data-mode-toggle]').forEach((b) => b.addEventListener('click', () => flip()));

// mobile menu
const menu = document.getElementById('menu');
menu?.addEventListener('click', () => {
  const m = document.getElementById('mast');
  const open = !m?.classList.contains('open');
  m?.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
});

// overlays: focus trap, Esc to close, click outside to close
let lastFocus: Element | null = null;
const focusables = (el: HTMLElement) =>
  [...el.querySelectorAll<HTMLElement>('a[href],button,iframe,[tabindex]:not([tabindex="-1"])')].filter((x) => !x.hasAttribute('disabled'));
const openOverlay = (el: HTMLElement | null) => {
  if (!el || el.classList.contains('open')) return;
  lastFocus = document.activeElement;
  el.hidden = false;
  el.querySelectorAll<HTMLIFrameElement>('iframe[data-src]').forEach((f) => { if (!f.src) f.src = f.dataset.src!; });
  requestAnimationFrame(() => {
    el.classList.add('open');
    (el.querySelector<HTMLElement>('[data-close]') || focusables(el)[0])?.focus();
  });
};
const closeOverlay = (el: HTMLElement) => {
  if (!el.classList.contains('open')) return;
  el.classList.remove('open');
  window.setTimeout(() => { if (!el.classList.contains('open')) el.hidden = true; }, 450);
  (lastFocus as HTMLElement | null)?.focus?.();
};
const overlays = ['letter', 'voyager'].map((id) => document.getElementById(id)).filter(Boolean) as HTMLElement[];
overlays.forEach((el) => {
  el.addEventListener('click', (e) => {
    const t = e.target as HTMLElement;
    if (t === el || t.closest('[data-close]') || (el.id === 'letter' && !t.closest('a'))) closeOverlay(el);
  });
  el.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const f = focusables(el);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
});

// keyboard eggs; typing triggers ignore inputs and text areas
const typing = (e: KeyboardEvent) => {
  const t = e.target as HTMLElement;
  return !!t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable);
};
const seq = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
let ki = 0;
let buf = '';
addEventListener('keydown', (e) => {
  if (e.key === 'Escape') overlays.forEach(closeOverlay);
  if (typing(e)) return;
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  ki = k === seq[ki] ? ki + 1 : k === seq[0] ? 1 : 0;
  if (ki === seq.length) { ki = 0; flip(true); say('↑↑↓↓←→←→BA · welcome, fellow traveler'); }
  if (e.key.length !== 1) return;
  buf = (buf + k).slice(-7);
  if (buf === 'entropy') {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    document.querySelectorAll<HTMLElement>('h1, h2, h3').forEach((el) => {
      if (el.closest('.voyager, .letter')) return;
      if (!reduce) {
        el.style.transition = 'transform 1.6s';
        el.style.transform = `rotate(${(Math.random() - 0.5) * 4}deg) translate(${(Math.random() - 0.5) * 14}px,${(Math.random() - 0.5) * 8}px)`;
      }
      el.classList.add('scattered');
      window.setTimeout(() => { el.style.transform = ''; el.classList.remove('scattered'); }, 1800);
    });
    say('entropy increases. information restores order.');
  }
  if (buf === 'voyager') openOverlay(document.getElementById('voyager'));
});

// signature thrice opens a letter
let n = 0;
document.getElementById('sig')?.addEventListener('click', () => {
  n++;
  if (n % 3 === 0) openOverlay(document.getElementById('letter'));
  else say(`${3 - (n % 3)} more`);
});

// console greeting
console.log('%cHello, reader of source.', 'font: 28px "Cedarville Cursive", cursive; color:#24386b');
console.log('%cYou might enjoy /llms.txt, /cv.json, and every essay as Markdown. Agents welcome. Try ↑↑↓↓←→←→BA.', 'font: 12px "IBM Plex Mono", monospace; color:#6a6255');

// obfuscated mail links: the address is assembled from reversed parts only when used
document.querySelectorAll<HTMLAnchorElement>('a.mail[data-u]').forEach((a) => {
  const build = () => {
    const rev = (s: string) => [...s].reverse().join('');
    const addr = `${rev(a.dataset.u!)}@${rev(a.dataset.d!)}`;
    a.href = `mailto:${addr}${a.dataset.s ? `?subject=${encodeURIComponent(a.dataset.s)}` : ''}`;
  };
  ['mouseenter', 'focus', 'touchstart', 'click'].forEach((ev) => a.addEventListener(ev, build, { once: ev !== 'click', passive: true }));
});

// buttons that open an overlay directly (e.g. the golden record from /listening/)
document.querySelectorAll<HTMLElement>('[data-open]').forEach((b) => b.addEventListener('click', () => openOverlay(document.getElementById(b.dataset.open!))));

// margins: a different six facts on each visit
document.querySelectorAll<HTMLElement>('[data-facts]').forEach((box) => {
  const cards = [...box.children] as HTMLElement[];
  const k = Number(box.dataset.facts) || 6;
  const idx = cards.map((_, i) => i);
  for (let i = idx.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
  const keep = new Set(idx.slice(0, k));
  cards.forEach((c, i) => { c.hidden = !keep.has(i); });
});
