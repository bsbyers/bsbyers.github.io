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

// entropy egg: typing "entropy" scatters the words on screen, more each time (three levels, then it starts over),
// and always puts them back. Transforms and opacity on the words; one filter on the page for blur and colour.
let entropyBusy = false;
const entropy = () => {
  if (entropyBusy) return;
  const msg = 'entropy increases. information restores order.';
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { say(msg); return; }
  entropyBusy = true;
  let lvl = 1;
  try { lvl = (Number(sessionStorage.getItem('bsb-entropy') || 0) % 3) + 1; sessionStorage.setItem('bsb-entropy', String(lvl)); } catch (e) { /* storage blocked */ }
  const main = document.querySelector<HTMLElement>('main') || document.body;
  const vh = innerHeight;
  const restore: (() => void)[] = [];
  const words: HTMLElement[] = [];
  const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => {
      const p = n.parentElement;
      if (!p || !n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
      if (p.closest('script,style,svg,canvas,textarea,input,select,pre,code,.sr-only,.sr-agent,[hidden],.toast')) return NodeFilter.FILTER_REJECT;
      const r = p.getBoundingClientRect();
      return r.bottom > -150 && r.top < vh + 150 ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
    },
  });
  const nodes: Text[] = [];
  for (let n = walker.nextNode(); n; n = walker.nextNode()) nodes.push(n as Text);
  for (const node of nodes) {
    const parts = node.nodeValue!.split(/(\s+)/);
    const frag = document.createDocumentFragment();
    const made: Node[] = [];
    for (const part of parts) {
      if (!part) continue;
      let el: Node;
      if (/^\s+$/.test(part)) el = document.createTextNode(part);
      else { const s = document.createElement('span'); s.className = 'ew'; s.textContent = part; words.push(s); el = s; }
      made.push(el); frag.appendChild(el);
    }
    node.replaceWith(frag);
    restore.push(() => { made[0].parentNode?.insertBefore(node, made[0]); made.forEach((m) => m.parentNode?.removeChild(m)); });
  }
  const R = (a: number) => (Math.random() * 2 - 1) * a;
  const anims: Animation[] = [];
  const dur = [0, 700, 1100, 1500][lvl];
  const target = (el: HTMLElement, scale: number) => (
    lvl === 1 ? `translate(${R(2) * scale}px,${R(2) * scale}px) rotate(${R(2)}deg)`
    : lvl === 2 ? `translate(${R(9) * scale}px,${R(6) * scale}px) rotate(${R(7)}deg)`
    : `translate(${R(70) * scale}px,${(20 + Math.random() * 110) * scale}px) rotate(${R(120)}deg)`);
  for (const w of words) {
    const split = (lvl === 2 && Math.random() < 0.15) || (lvl === 3 && Math.random() < 0.4);
    if (split && w.textContent!.length > 1 && w.textContent!.length < 18) {
      const letters = [...w.textContent!];
      w.textContent = '';
      letters.forEach((ch) => {
        const l = document.createElement('span'); l.className = 'el'; l.textContent = ch; w.appendChild(l);
        anims.push(l.animate([{ transform: 'none' }, { transform: `translate(${R(lvl === 3 ? 28 : 10)}px,${R(lvl === 3 ? 28 : 10)}px) rotate(${R(lvl === 3 ? 160 : 40)}deg)` }], { duration: dur, easing: 'cubic-bezier(.2,.7,.2,1)', fill: 'forwards' }));
      });
    }
    anims.push(w.animate([{ transform: 'none', opacity: 1 }, { transform: target(w, 1), opacity: lvl === 3 ? 0.35 + Math.random() * 0.5 : lvl === 2 ? 0.85 : 1 }], { duration: dur, easing: 'cubic-bezier(.3,.6,.2,1)', fill: 'forwards' }));
  }
  if (lvl > 1) anims.push(main.animate([{ filter: 'none' }, { filter: lvl === 2 ? 'blur(.6px)' : 'blur(.4px) hue-rotate(90deg) saturate(1.6)' }], { duration: dur, fill: 'forwards' }));
  say(msg);
  window.setTimeout(() => {
    anims.forEach((a) => { a.playbackRate = 1.15; a.reverse(); });
    Promise.all(anims.map((a) => a.finished.catch(() => null))).then(() => {
      anims.forEach((a) => a.cancel());
      words.forEach((w) => { if (w.querySelector('.el')) w.textContent = w.textContent; });
      restore.forEach((f) => f());
      main.normalize();
      entropyBusy = false;
    });
  }, dur + 250);
};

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
  if (ki === seq.length) {
    ki = 0; flip(true); say('↑↑↓↓←→←→BA · welcome, fellow traveler');
    // a brief cameo when the code switches to the underlayer
    const k = document.getElementById('konami');
    if (k && body.classList.contains('underlayer')) {
      if (!k.firstChild) { const img = new Image(220, 293); img.src = k.dataset.src!; img.alt = k.dataset.alt!; k.appendChild(img); }
      k.hidden = false;
      requestAnimationFrame(() => k.classList.add('on'));
      window.setTimeout(() => { k.classList.remove('on'); window.setTimeout(() => { k.hidden = true; }, 500); }, 1800);
    }
  }
  if (e.key.length !== 1) return;
  buf = (buf + k).slice(-7);
  if (buf === 'entropy') entropy();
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

// underlayer: a few faint signal traces drifting sideways, like an oscilloscope left running;
// paused under reduced motion, when the tab is hidden, and in paper mode
{
  const cv = document.getElementById('rain') as HTMLCanvasElement | null;
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  if (cv) {
    const ctx = cv.getContext('2d')!;
    let w = 0, h = 0, raf = 0, last = 0, t0 = 0;
    const traces = Array.from({ length: 6 }, (_, i) => ({
      y: 0.12 + i * 0.16 + (Math.random() - 0.5) * 0.05,
      a: 6 + Math.random() * 16, f1: 0.004 + Math.random() * 0.006, f2: 0.011 + Math.random() * 0.01,
      v: (i % 2 ? -1 : 1) * (0.012 + Math.random() * 0.02), red: i === 3,
    }));
    const size = () => {
      const d = Math.min(2, devicePixelRatio || 1);
      w = innerWidth; h = innerHeight; cv.width = w * d; cv.height = h * d; ctx.setTransform(d, 0, 0, d, 0, 0);
    };
    const frame = (t: number) => {
      raf = requestAnimationFrame(frame);
      if (t - last < 33 || document.hidden) return;
      last = t;
      const s = (t - t0);
      ctx.clearRect(0, 0, w, h);
      ctx.lineWidth = 1;
      for (const tr of traces) {
        ctx.strokeStyle = tr.red ? 'rgba(255,77,106,.10)' : 'rgba(57,255,136,.08)';
        ctx.beginPath();
        const off = s * tr.v;
        for (let x = 0; x <= w; x += 6) {
          const y = tr.y * h + Math.sin((x + off) * tr.f1) * tr.a + Math.sin((x - off * 0.6) * tr.f2) * tr.a * 0.35;
          x ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        }
        ctx.stroke();
      }
    };
    const sync = () => {
      const on = body.classList.contains('underlayer') && !rm.matches;
      if (on && !raf) { size(); t0 = performance.now(); raf = requestAnimationFrame(frame); }
      if (!on && raf) { cancelAnimationFrame(raf); raf = 0; ctx.clearRect(0, 0, w, h); }
    };
    addEventListener('resize', () => { if (raf) size(); });
    addEventListener('bsb:mode', sync);
    rm.addEventListener?.('change', sync);
    sync();
  }
}
