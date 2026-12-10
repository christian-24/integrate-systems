/* Odręczny szkic rozklekotanej E36 (bez logo marki), rysowany ręcznie w SVG.
   SzkicE36.profil(id, {lustro, przechyl}) i SzkicE36.przod(id) zwracają <svg>.
   Kreska „tuszem”: każda linia dwa razy, z drżeniem (feTurbulence + feDisplacementMap). */
(function () {
	const INK = '#1C1C1C', ZLOTO = '#9A7B4F';
	const filtr = (id, seed, skala) => `<filter id="${id}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="${seed}"/><feDisplacementMap in="SourceGraphic" scale="${skala}" xChannelSelector="R" yChannelSelector="G"/></filter>`;
	const tusz = (id, d, w) =>
		`<g fill="none" stroke="${INK}" stroke-linecap="round" stroke-linejoin="round">` +
		`<g filter="url(#${id}a)" stroke-width="${w}">${d}</g>` +
		`<g filter="url(#${id}b)" stroke-width="${(w * 0.42).toFixed(2)}" opacity=".6" transform="translate(1.2,0.8)">${d}</g></g>`;
	const sruba = (x, y, r) => `<g transform="translate(${x},${y}) rotate(${r}) scale(1.5)"><path d="M-6,0 L6,0 M-4,-3 L4,-3 M0,0 L0,14 M-2.5,4 L2.5,5.5 M-2.5,8 L2.5,9.5 M-2.5,12 L2.5,13"/></g>`;
	const ped = (x, y) => `<path d="M${x - 6},${y - 30} l0,10 M${x + 4},${y - 36} l0,15"/>`;
	const nakretka = (x, y) => `<g transform="translate(${x},${y}) scale(1.5)"><path d="M-5,0 l2.5,-4.5 l5,0 l2.5,4.5 l-2.5,4.5 l-5,0 z M-1.6,0 a1.6,1.6 0 1,0 3.2,0 a1.6,1.6 0 1,0 -3.2,0"/></g>`;
	const kolo = (cx, cy, kolpak) => `<circle cx="${cx}" cy="${cy}" r="24"/><circle cx="${cx}" cy="${cy}" r="${kolpak ? 14 : 9}"/>` +
		(kolpak ? [0, 72, 144, 216, 288].map(a => { const r = a * Math.PI / 180; return `<path d="M${cx + Math.cos(r) * 5},${cy + Math.sin(r) * 5} L${cx + Math.cos(r) * 13},${cy + Math.sin(r) * 13}"/>`; }).join('') : `<circle cx="${cx}" cy="${cy}" r="3"/>`);

	function profil(id, o) {
		o = o || {};
		const nadwozie = 'M30,148 L24,130 Q23,116 36,112 L146,100 L186,68 Q192,63 202,63 L266,63 Q276,63 284,71 L320,96 L368,98 Q378,99 379,110 L380,132 Q380,140 374,143 M352,148 L338,148 A30,30 0 0 0 278,148 L128,149 A30,30 0 0 0 68,148 L30,148';
		const linie =
			`<path d="${nadwozie}"/>` +
			'<path d="M158,98 L190,72 L228,72 L228,98 Z M234,72 L264,72 Q272,72 278,78 L302,98 L234,98 Z"/>' +
			'<path d="M231,68 L231,146 M152,100 Q149,124 154,146 M300,98 L300,124"/>' +
			'<path d="M30,119 L378,115"/>' +
			'<path d="M26,114 L46,112 L46,121 L27,123 Z M360,104 L378,104 L379,114 L361,114 Z"/>' +
			'<path d="M150,97 L140,90 L134,97 Z M198,108 L211,108 M266,107 L279,107"/>' +
			/* zwisający zderzak z tyłu */
			'<path d="M374,138 Q386,141 396,158 L390,162 Q380,150 366,146"/>' +
			/* rura i dymek */
			'<path d="M340,152 L362,152 M362,149 L362,155"/><path d="M372,150 q6,-8 12,-2 q6,-8 12,0 q8,-2 6,8 q-6,6 -12,2 q-6,6 -12,0 q-8,2 -6,-8"/>' +
			kolo(98, 150, false) + kolo(308, 150, true) +
			/* kołpak, który odjechał */
			'<ellipse cx="34" cy="176" rx="7" ry="13" transform="rotate(-14 34 176)"/><path d="M50,168 l14,0 M52,176 l18,0 M50,184 l12,0"/>' +
			/* śrubki i nakrętka */
			sruba(160, 164, 24) + ped(160, 164) + sruba(205, 178, -48) + ped(205, 178) + sruba(254, 162, 72) + ped(254, 162) + nakretka(182, 186) +
			'<path d="M70,176 L128,176 M270,176 L346,176 M140,190 L152,190 M226,190 L240,190"/>';
		const drgania = `<g fill="none" stroke="${ZLOTO}" stroke-width="2.6" stroke-linecap="round" filter="url(#${id}a)">` +
			'<path d="M196,52 q-7,-9 0,-18 M214,50 q-7,-9 0,-18 M232,52 q-7,-9 0,-18"/>' +
			'<path d="M400,96 q9,9 0,20 M412,90 q12,14 0,32"/>' +
			'<path d="M14,108 q-8,10 0,22 M3,102 q-11,15 0,34"/>' +
			'<path d="M84,178 q14,6 28,0 M294,178 q14,6 28,0"/></g>';
		const duch = `<g opacity=".28" fill="none" stroke="${INK}" stroke-width="1.4" transform="translate(-5,-4)" filter="url(#${id}b)"><path d="${nadwozie}"/></g>`;
		const t = (o.lustro ? 'translate(430,0) scale(-1,1) ' : '') + (o.przechyl ? `rotate(${o.przechyl} 210 110)` : '');
		return `<svg viewBox="-10 20 440 180" xmlns="http://www.w3.org/2000/svg"><defs>${filtr(id + 'a', 3, 4.2)}${filtr(id + 'b', 11, 3.4)}</defs>` +
			`<g transform="${t}">${duch}${tusz(id, linie, 3.4)}${drgania}</g></svg>`;
	}

	function przod(id) {
		const linie =
			'<path d="M30,178 L30,132 Q32,120 46,116 L274,116 Q288,120 290,132 L290,178 Q290,186 282,186 L38,186 Q30,186 30,178 Z"/>' +
			'<path d="M70,116 L96,60 Q100,54 108,54 L212,54 Q220,54 224,60 L250,116"/>' +
			'<path d="M86,110 L106,66 L214,66 L234,110 Z"/>' +
			'<path d="M44,126 L130,126 L130,150 L44,150 Z M190,126 L276,126 L276,150 L190,150 Z"/>' +
			'<circle cx="65" cy="138" r="10"/><circle cx="104" cy="138" r="10"/><circle cx="217" cy="138" r="10"/>' +
			/* czwarta lampa wypada */
			'<circle cx="262" cy="166" r="10"/><path d="M276,156 l8,-6 M278,166 l10,0"/>' +
			'<path d="M142,128 L178,128 L178,148 L142,148 Z M151,131 L151,145 M160,131 L160,145 M169,131 L169,145"/>' +
			'<path d="M36,160 L284,160 M120,170 L200,170 L200,180 L120,180 Z"/>' +
			'<path d="M40,186 L40,204 Q40,208 46,208 L72,208 Q78,208 78,204 L78,186 M242,186 L242,204 Q242,208 248,208 L274,208 Q280,208 280,204 L280,186"/>' +
			'<path d="M70,108 L56,102 L52,112 Z M250,108 L264,102 L268,112 Z"/>' +
			/* zderzak odstaje z lewej */
			'<path d="M30,166 Q20,172 14,188 L20,190 Q26,178 34,174"/>' +
			sruba(110, 214, 30) + ped(110, 214) + sruba(206, 220, -40) + ped(206, 220) + nakretka(160, 222) +
			'<path d="M20,214 L90,214 M230,214 L300,214"/>';
		const drgania = `<g fill="none" stroke="${ZLOTO}" stroke-width="2.6" stroke-linecap="round" filter="url(#${id}a)">` +
			'<path d="M14,120 q-9,12 0,26 M2,112 q-12,20 0,42 M306,120 q9,12 0,26 M318,112 q12,20 0,42"/>' +
			'<path d="M140,42 q8,-8 16,0 q8,-8 16,0"/></g>';
		const duch = `<g opacity=".28" fill="none" stroke="${INK}" stroke-width="1.4" transform="translate(5,-4)" filter="url(#${id}b)"><path d="M30,178 L30,132 Q32,120 46,116 L274,116 Q288,120 290,132 L290,178 M70,116 L96,60 Q100,54 108,54 L212,54 Q220,54 224,60 L250,116"/></g>`;
		return `<svg viewBox="-10 30 340 200" xmlns="http://www.w3.org/2000/svg"><defs>${filtr(id + 'a', 5, 4)}${filtr(id + 'b', 17, 3.2)}</defs>${duch}${tusz(id, linie, 3.2)}${drgania}</svg>`;
	}

	window.SzkicE36 = { profil, przod };
})();
