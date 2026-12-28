const nav = document.querySelector('#navbar');
const menu = nav.querySelector('.menu-toggle');
const more = nav.querySelector('.more');
const compact = matchMedia('(max-width: 920px)');

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  if (!open) more.open = false;
}

menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
compact.addEventListener('change', () => setMenu(false));
document.addEventListener('click', event => {
  if (!nav.contains(event.target) || event.target.closest('a')) setMenu(false);
  else if (!more.contains(event.target)) more.open = false;
});
document.addEventListener('focusin', event => {
  if (!nav.contains(event.target)) setMenu(false);
  if (!more.contains(event.target)) more.open = false;
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  if (more.open) {
    more.open = false;
    more.querySelector('summary').focus();
  } else if (menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
  }
});
nav.classList.add('enhanced');

// Keep the section marker in sync with manual scrolling and direct links.
const sections = [...nav.querySelectorAll('#links a')].map(link =>
  ({ link, section: document.querySelector(link.hash) }));
let active, scheduled = false;
function highlight() {
  scheduled = false;
  let current = sections[0];
  const atEnd = Math.ceil(scrollY + innerHeight) >= document.documentElement.scrollHeight - 1;
  for (const item of sections) {
    if (item.section.getBoundingClientRect().top < nav.offsetHeight + 100 || atEnd) current = item;
  }
  if (current === active) return;
  active?.link.removeAttribute('aria-current');
  current.link.setAttribute('aria-current', 'location');
  active = current;
}
function queueUpdate() {
  if (!scheduled) requestAnimationFrame(highlight);
  scheduled = true;
}
addEventListener('scroll', queueUpdate, { passive: true });
addEventListener('resize', queueUpdate);
addEventListener('pageshow', queueUpdate);
document.addEventListener('toggle', queueUpdate, true);
highlight();
