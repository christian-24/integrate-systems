/* Warianty bonu dnia 10.12 w stylu zatwierdzonego wariantu 1 (zdjęcie z warsztatu + bon),
   z dopisanym odręcznym szkicem E36 i lekko dopracowanym cieniowaniem zdjęcia.
   Podkład: stare/2026-12-10-przed-e36/wariant-1(.png|-story.png) – zatwierdzony przez właściciela układ. */
(function () {
	const W = window.W, s = W.m === 'story', o = s ? 250 : 0, H = s ? 1920 : 1350;
	const FT = o + 372, FB = o + 962; /* górna i dolna krawędź zdjęcia */
	const papier = `<svg class="faktura" width="100%" height="100%"><filter id="pf"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .22  0 0 0 .55 0"/></filter><rect width="100%" height="100%" filter="url(#pf)"/></svg>`;
	/* x, y (bez przesunięcia story), szerokość, obrót, rodzaj ramki, rysunek */
	const P = {
		1: { x: 716, y: 408, w: 320, r: 5, k: 'karteczka', svg: () => SzkicE36.profil('s1') },
		2: { x: 790, y: 424, w: 272, r: -8, k: 'okragla', svg: () => SzkicE36.przod('s2') },
		3: { x: 34, y: 418, w: 360, r: -6, k: 'naklejka', svg: () => SzkicE36.profil('s3', { lustro: true }) },
		4: { x: 716, y: s ? 1168 : 1146, w: 304, r: -3.5, k: 'karteczka kratka', svg: () => SzkicE36.profil('s4', { przechyl: -5 }) }
	}[W.v];
	const y = W.v === 4 ? P.y + (s ? 248 : 0) : P.y + o;
	const tasma = P.k.startsWith('karteczka') ? '<div class="tasma"></div>' : '';
	const zagiecie = P.k === 'naklejka' ? '<div class="zagiecie"></div>' : '';
	document.body.className = s ? 'story' : 'post';
	document.body.innerHTML =
		`<div class="k" style="height:${H}px;background-image:url(../stare/2026-12-10-przed-e36/wariant-1${s ? '-story' : ''}.png)">` +
		/* cieniowanie zdjęcia: miękki cień od paska u góry, przyciemnione boki, cień pod dolną krawędzią przy bonie */
		`<div class="cien" style="left:0;right:0;top:${FT}px;height:46px;background:linear-gradient(rgba(10,8,6,.30),rgba(10,8,6,0))"></div>` +
		`<div class="cien" style="left:0;width:110px;top:${FT}px;height:${FB - FT}px;background:linear-gradient(90deg,rgba(10,8,6,.26),rgba(10,8,6,0))"></div>` +
		`<div class="cien" style="right:0;width:100px;top:${FT}px;height:${FB - FT - 196}px;background:linear-gradient(270deg,rgba(10,8,6,.24),rgba(10,8,6,0))"></div>` +
		`<div class="cien" style="left:0;width:118px;top:${FB}px;height:16px;background:linear-gradient(rgba(40,30,20,.16),rgba(40,30,20,0))"></div>` +
		`<div class="cien" style="left:978px;right:0;top:${FB}px;height:16px;background:linear-gradient(rgba(40,30,20,.16),rgba(40,30,20,0))"></div>` +
		/* nagłówek o E36 (właściciel 10.12) zamiast „Drzwi grają solo? Podaruj ciszę.” z podkładu */
		`<div class="naglowek" style="top:${o + 118}px"><div class="n1">Auto dudni jak<br>rozklekotana E36?</div><div class="n2">Nie rób wstydu, kup kumplowi bon.</div></div>` +
		/* szkic E36 usunięty na prośbę właściciela (10.12) */
		(window.BEZ_SZKICU ? '' : `<div class="szkic ${P.k}" style="left:${P.x}px;top:${y}px;width:${P.w}px;transform:rotate(${P.r}deg)">${papier}${tasma}${zagiecie}${P.svg()}</div>`) +
		'</div>';
})();
