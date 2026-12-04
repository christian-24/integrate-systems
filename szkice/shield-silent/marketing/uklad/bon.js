/* Skład grafiki „Bon dnia” w jasnym układzie marki (marketing/wyglad-grafik.md).
   Strona HTML ustawia window.P i dołącza ten plik na końcu <body>. Rysunek bonu (w kopercie albo w ręce) jest
   płaskim rysunkiem SVG cienką kreską na papierze z siatką, akcenty w złocie marki.
   P = { mode: 'post'|'story', logo: '<ścieżka do logo>', kind: 'koperta'|'reka', side: 1|-1, rot: stopnie,
         name, usluga, cena, fale: bool, gwiazdki: bool, eyebrow, t1, t2, zdanie } */
(function () {
  var P = window.P, INK = '#1C1C1C', GOLD = '#9A7B4F', PAPER = '#FBFAF7', MUTED = '#6D6A64';
  function esc(s) { return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  var LOGO = '<svg viewBox="285 222 510 593" width="47" height="54"><defs><filter id="g" ' +
    'color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 0.11  0 0 0 0 0.11  ' +
    '0 0 0 0 0.11  1.2 2.3 0.5 0 -0.45"/></filter></defs><image href="' + P.logo + '" x="0" y="0" width="1080" ' +
    'height="1080" filter="url(#g)"/></svg>';
  var BRAND = '<div><div class="n">SHIELD &amp; SILENT</div><div class="s">STUDIO</div></div>';

  var defs = '<defs><pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">' +
    '<line x1="0" y1="0" x2="0" y2="9" stroke="' + GOLD + '" stroke-width="1.6" opacity=".75"/></pattern></defs>';
  var line = 'fill="' + PAPER + '" stroke="' + INK + '" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"';

  function shield(x, y, s) {
    return '<path transform="translate(' + x + ',' + y + ') scale(' + s + ')" d="M0 -14 L12 -9 L11 4 C10 11 4 15 0 17 ' +
      'C-4 15 -10 11 -11 4 L-12 -9 Z" fill="none" stroke="' + INK + '" stroke-width="2"/>';
  }

  /* bon 520×300, środek w (0,0) */
  function bon() {
    var n = P.name || '', fs = n.length > 8 ? 54 : 66;
    var s = '<g>' +
      '<rect x="-260" y="-150" width="520" height="300" rx="14" ' + line + '/>' +
      '<rect x="-246" y="-136" width="492" height="272" rx="8" fill="none" stroke="' + GOLD + '" stroke-width="1.4"/>' +
      '<rect x="196" y="-150" width="26" height="300" fill="url(#hatch)" stroke="' + GOLD + '" stroke-width="1.6"/>' +
      '<rect x="-260" y="92" width="520" height="24" fill="url(#hatch)" stroke="' + GOLD + '" stroke-width="1.6"/>' +
      '<rect x="196" y="92" width="26" height="24" fill="' + PAPER + '" stroke="' + GOLD + '" stroke-width="1.6"/>' +
      shield(-212, -100, 1.2) +
      '<text x="-188" y="-93" font-family="Playfair Display" font-weight="600" font-size="19" fill="' + INK + '">SHIELD &amp; SILENT</text>' +
      '<text x="-226" y="-48" font-family="Inter" font-weight="600" font-size="15" letter-spacing="5" fill="' + GOLD + '">BON PODARUNKOWY</text>' +
      '<text x="-228" y="' + (n.length > 8 ? 10 : 16) + '" font-family="Playfair Display" font-style="italic" font-size="' + fs + '" fill="#8D7757">' + esc(n) + '</text>' +
      '<text x="-226" y="54" font-family="Inter" font-size="19" fill="' + MUTED + '">' + esc(P.usluga) + '</text>';
    if (P.cena) s += '<text x="180" y="-96" text-anchor="end" font-family="Playfair Display" font-weight="600" font-size="30" fill="' + INK + '">' + esc(P.cena) + '</text>';
    /* kokarda na wstążce */
    s += '<g transform="translate(209,92)" fill="url(#hatch)" stroke="' + GOLD + '" stroke-width="2">' +
      '<path d="M0 0 C-30 -34 -62 -18 -50 2 C-40 18 -14 10 0 0 Z"/><path d="M0 0 C30 -34 62 -18 50 2 C40 18 14 10 0 0 Z"/>' +
      '<path d="M0 0 L-18 40 M0 0 L20 38" fill="none"/><circle r="7" fill="' + PAPER + '"/></g>';
    return s + '</g>';
  }

  function koperta() {
    var r = P.rot || -4;
    return '<g transform="translate(540,500)">' +
      '<polygon points="-310,-90 310,-90 0,-250" ' + line + '/>' +
      '<line x1="-310" y1="-90" x2="0" y2="-250" stroke="' + INK + '" stroke-width="1" opacity=".25"/>' +
      '<rect x="-310" y="-90" width="620" height="360" rx="6" ' + line + '/>' +
      '<g transform="translate(0,-150) rotate(' + r + ')">' + bon() + '</g>' +
      '<path d="M-310 -20 L0 130 L310 -20 L310 264 Q310 270 304 270 L-304 270 Q-310 270 -310 264 Z" ' + line + '/>' +
      '<path d="M-310 270 L-50 112 M310 270 L50 112" fill="none" stroke="' + INK + '" stroke-width="1.6" opacity=".55"/>' +
      '<g transform="translate(0,150)"><circle r="30" fill="url(#hatch)" stroke="' + GOLD + '" stroke-width="2.2"/>' +
      '<circle r="20" fill="' + PAPER + '" stroke="' + GOLD + '" stroke-width="1.6"/>' + shield(0, 0, .75).replace(INK, GOLD) + '</g>' +
      '</g>';
  }

  function reka() {
    var side = P.side || 1, r = P.rot || -6;
    /* ręka w lokalnych współrzędnych bonu; side=-1 odbija rękę w poziomie (bon zostaje czytelny) */
    var behind = '<g transform="scale(' + side + ',1)">' +
      '<path d="M118 400 L128 196 C132 118 190 60 262 58 C320 56 348 112 346 190 L350 400 Z" ' + line + '/>' +
      [-2, 40, 82, 124].map(function (y, i) {
        return '<rect x="186" y="' + y + '" width="' + (118 - i * 6) + '" height="40" rx="20" ' + line + '/>';
      }).join('') +
      '<rect x="102" y="372" width="264" height="120" rx="6" ' + line + '/>' +
      '<rect x="102" y="372" width="264" height="26" fill="url(#hatch)" stroke="' + GOLD + '" stroke-width="1.6"/>' +
      '</g>';
    var front = '<g transform="scale(' + side + ',1)">' +
      '<g transform="translate(140,146) rotate(-122)"><rect x="-90" y="-28" width="180" height="56" rx="28" ' + line + '/>' +
      '<path d="M56 -15 Q78 0 56 15" fill="none" stroke="' + INK + '" stroke-width="1.6" opacity=".6"/></g>' +
      '<path d="M200 236 C226 252 262 252 290 236" fill="none" stroke="' + INK + '" stroke-width="1.6" opacity=".45"/>' +
      '</g>';
    return '<g transform="translate(' + (540 - side * 40) + ',360) rotate(' + r + ')">' + behind + bon() + front + '</g>';
  }

  function fale() {
    if (!P.fale) return '';
    var s = '<g fill="none" stroke="' + GOLD + '" stroke-width="2.4" stroke-linecap="round">';
    [0, 1, 2, 3].forEach(function (i) {
      var x = 96 + i * 26, h = 120 - i * 26;
      s += '<path d="M' + x + ' ' + (330 - h) + ' Q' + (x + 18) + ' 330 ' + x + ' ' + (330 + h) + '" opacity="' + (1 - i * 0.24) + '"/>';
    });
    return s + '</g>';
  }

  function gwiazdki() {
    if (!P.gwiazdki) return '';
    var star = function (x, y, s) {
      return '<path transform="translate(' + x + ',' + y + ') scale(' + s + ')" d="M0 -20 Q3 -3 20 0 Q3 3 0 20 Q-3 3 -20 0 Q-3 -3 0 -20 Z" ' +
        'fill="url(#hatch)" stroke="' + GOLD + '" stroke-width="1.8"/>';
    };
    return star(140, 150, 1.4) + star(930, 120, 1) + star(965, 640, 1.3) + star(118, 700, .9);
  }

  var scene = '<svg viewBox="0 0 1080 880" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">' + defs +
    gwiazdki() + fale() + (P.kind === 'reka' ? reka() : koperta()) + '</svg>';

  var copy = '<div class="eyebrow">' + esc(P.eyebrow) + '</div><div class="t1">' + esc(P.t1) + '</div>' +
    '<div class="t2">' + esc(P.t2) + '</div><div class="helper">' + esc(P.zdanie) + '</div>';

  var st = document.createElement('style');
  st.textContent = '.scena{position:absolute;left:0;width:1080px;background-color:#F5F3EF;' +
    'background-image:linear-gradient(rgba(28,28,28,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(28,28,28,.05) 1px,transparent 1px);' +
    'background-size:36px 36px;background-position:center;}' +
    '.scena .siatka{position:absolute;inset:0;background:radial-gradient(ellipse 72% 70% at 50% 50%,rgba(245,243,239,0) 55%,#F5F3EF 100%);}' +
    '.scena svg{position:relative;display:block}' +
    '.post .scena{top:96px;height:880px}.story .scena{top:240px;height:800px}' +
    '.story .card{top:1040px;box-shadow:0 10px 30px rgba(0,0,0,.12)}';
  document.head.appendChild(st);

  var html = P.mode === 'story'
    ? '<div class="c story"><div class="scena"><div class="siatka"></div>' + scene + '</div>' +
      '<div class="card"><div class="logo">' + LOGO + BRAND + '</div>' + copy + '</div></div>'
    : '<div class="c post"><div class="bar logo">' + LOGO + BRAND + '</div><div class="scena"><div class="siatka"></div>' +
      scene + '</div><div class="copy">' + copy + '</div></div>';
  document.body.insertAdjacentHTML('afterbegin', html);
})();
