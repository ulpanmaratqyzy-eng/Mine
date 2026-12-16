// Shared brand pieces: logo, baubles, snowflakes
window.LOGO = (size = 120, light = true) => `
<div class="logo" style="--s:${size}px">
  <svg viewBox="0 0 100 120" width="${size * 0.62}" height="${size * 0.74}">
    <defs>
      <linearGradient id="dropG" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#bff1ff"/><stop offset=".45" stop-color="#3cb6f0"/><stop offset="1" stop-color="#0b5fae"/>
      </linearGradient>
      <radialGradient id="dropH" cx=".35" cy=".55" r=".35"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    </defs>
    <path d="M50 4 C50 4 14 52 14 76 a36 36 0 0 0 72 0 C86 52 50 4 50 4Z" fill="url(#dropG)" stroke="#e9f9ff" stroke-width="1.5"/>
    <ellipse cx="38" cy="78" rx="10" ry="17" fill="url(#dropH)"/>
    <path d="M24 92 q26 14 52 0" stroke="#fff" stroke-opacity=".55" stroke-width="2.5" fill="none"/>
  </svg>
  <div class="logo-word">COMFORT</div>
  <div class="logo-sub">SANATORIUM</div>
</div>`;

window.BAUBLE = (color = 'red', r = 40) => {
  const c = {
    red: ['#ff6b6b', '#c41a2b', '#5e0710'],
    gold: ['#fff1b8', '#d7a53f', '#6e4a0e'],
    blue: ['#c4ecff', '#2f8fd8', '#0b2e5c'],
    white: ['#ffffff', '#dfe8f3', '#8597b1']
  }[color];
  const id = 'b' + Math.random().toString(36).slice(2, 8);
  return `<svg width="${r * 2 + 4}" height="${r * 2 + 22}" viewBox="0 0 ${r * 2 + 4} ${r * 2 + 22}" class="bauble">
  <defs><radialGradient id="${id}" cx=".33" cy=".3" r=".8"><stop offset="0" stop-color="${c[0]}"/><stop offset=".55" stop-color="${c[1]}"/><stop offset="1" stop-color="${c[2]}"/></radialGradient>
  <linearGradient id="${id}c" x1="0" x2="1"><stop offset="0" stop-color="#8a6420"/><stop offset=".5" stop-color="#ffe7a0"/><stop offset="1" stop-color="#8a6420"/></linearGradient></defs>
  <rect x="${r - 6}" y="2" width="16" height="16" rx="3" fill="url(#${id}c)"/>
  <circle cx="${r + 2}" cy="${r + 18}" r="${r}" fill="url(#${id})"/>
  <ellipse cx="${r * 0.7}" cy="${r * 0.72 + 18}" rx="${r * 0.22}" ry="${r * 0.13}" fill="#fff" opacity=".7" transform="rotate(-30 ${r * 0.7} ${r * 0.72 + 18})"/>
  <path d="M${r * 0.25} ${r + 18} q${r * 1.75} ${r * 0.45} ${r * 3.5 - r * 1.75} 0" stroke="${c[0]}" stroke-opacity=".5" stroke-width="2" fill="none"/>
</svg>`;
};

window.FLAKE = (size = 40, op = 0.8) => `<svg width="${size}" height="${size}" viewBox="-50 -50 100 100" style="opacity:${op}">
<g stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none">
${[0, 60, 120].map(a => `<g transform="rotate(${a})"><line x1="0" y1="-46" x2="0" y2="46"/><path d="M-12 -34 L0 -22 L12 -34 M-12 34 L0 22 L12 34"/></g>`).join('')}
</g></svg>`;
