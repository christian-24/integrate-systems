/* Rysuje bon podarunkowy Shield & Silent z danych. window.SVBon.front(d), .back(d), .qr(root).
   d = {motyw: cisza|czyste|blask|kwota, tytul: [linia1, linia2], eyebrow, usluga, opis, wartosc, etykieta, numer, wazny, dla, live, podglad} */
(function () {
	const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
	const GG = 'gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="100" y2="100"';
	const DEFS = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' +
		'<linearGradient id="sv-gg" ' + GG + '><stop offset="0" stop-color="#8a6a3c"/><stop offset=".45" stop-color="#d9bf8a"/><stop offset=".55" stop-color="#f1e0b8"/><stop offset="1" stop-color="#a8854f"/></linearGradient>' +
		'<linearGradient id="sv-rb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b3172a"/><stop offset=".6" stop-color="#8f0d1a"/><stop offset="1" stop-color="#5e0811"/></linearGradient></defs></svg>';
	const MOTIFS = {
		cisza: '<svg viewBox="0 0 100 60" fill="none" stroke="url(#sv-gg)" stroke-width="2.4" stroke-linecap="round">' + [10, 18, 26, 34, 44, 54, 44, 34, 26, 18, 12, 8].map((h, i) => { const x = 6 + i * 8; return '<line x1="' + x + '" y1="' + (30 - h / 2) + '" x2="' + x + '" y2="' + (30 + h / 2) + '"/>'; }).join("") + "</svg>",
		czyste: '<svg viewBox="0 0 100 100" fill="none" stroke="url(#sv-gg)" stroke-width="2.6" stroke-linecap="round">' + [0, 60, 120].map(a => '<g transform="rotate(' + a + ' 50 50)"><line x1="50" y1="12" x2="50" y2="88"/><path d="M50 26 l-9 -9 M50 26 l9 -9 M50 74 l-9 9 M50 74 l9 9"/></g>').join("") + '<circle cx="50" cy="50" r="5"/></svg>',
		blask: '<svg viewBox="0 0 100 100" fill="url(#sv-gg)"><path d="M50 6 C53 38 62 47 94 50 C62 53 53 62 50 94 C47 62 38 53 6 50 C38 47 47 38 50 6Z"/><path d="M82 14 C83 22 86 25 94 26 C86 27 83 30 82 38 C81 30 78 27 70 26 C78 25 81 22 82 14Z" opacity=".7"/></svg>',
		kwota: '<svg viewBox="0 0 100 100" fill="none" stroke="url(#sv-gg)" stroke-width="2.4" stroke-linecap="round"><path d="M18 84 C40 62 58 40 86 14"/>' + [0, 1, 2, 3, 4, 5].map(i => { const t = .15 + i * .13, x = 18 + 68 * t, y = 84 - 70 * t; return '<path d="M' + x + " " + y + " l-14 -3 M" + x + " " + y + ' l3 -14"/>'; }).join("") + '<circle cx="30" cy="80" r="5" fill="#8f0d1a" stroke="none"/><circle cx="38" cy="86" r="4" fill="#b3172a" stroke="none"/></svg>'
	};
	const BOW = '<svg class="sv-bow" viewBox="0 0 120 90" aria-hidden="true"><path d="M60 40 C40 10 8 8 10 30 C12 48 40 48 60 40Z" fill="url(#sv-rb)"/><path d="M60 40 C80 10 112 8 110 30 C108 48 80 48 60 40Z" fill="url(#sv-rb)"/><path d="M56 44 L40 86 L50 80 L56 88 L62 46Z" fill="url(#sv-rb)"/><path d="M64 44 L80 86 L70 80 L64 88 L58 46Z" fill="url(#sv-rb)"/><path d="M22 28 C30 22 44 26 54 36" stroke="#d9bf8a" stroke-width="1.6" fill="none" opacity=".7"/><path d="M98 28 C90 22 76 26 66 36" stroke="#d9bf8a" stroke-width="1.6" fill="none" opacity=".7"/><rect x="51" y="32" width="18" height="16" rx="5" fill="#7a0b16" stroke="#d9bf8a" stroke-width="1.4"/></svg>';
	const snow = n => { let s = '<div class="sv-snow" aria-hidden="true">'; for (let i = 0; i < n; i++) { const l = (i * 37) % 100, d = 6 + (i * 7) % 9, dl = -(i * 1.3) % 9, sz = .35 + ((i * 13) % 10) / 22, dx = ((i * 17) % 9) - 4; s += '<i style="left:' + l + "%;animation-duration:" + d + "s;animation-delay:" + dl + "s;width:" + sz + "cqw;height:" + sz + "cqw;--dx:" + dx + 'cqw"></i>'; } return s + "</div>"; };
	const LOGO = "src/bon-logo-zloto.png";
	const LINK = "https://www.shieldnsilent.pl/bon";

	function front(d) {
		return DEFS + '<div class="sv' + (d.live ? " is-live" : "") + '" role="img" aria-label="Bon podarunkowy: ' + esc(d.opisKrotki || d.eyebrow) + ", " + esc(d.wartosc) + '">' +
			'<div class="sv-grain"></div><div class="sv-brand"><img class="sv-logo" src="' + LOGO + '" alt=""><div class="sv-bname">SHIELD &amp; SILENT</div><div class="sv-bstudio">STUDIO</div></div>' +
			'<div class="sv-ribbon"></div>' + BOW + '<div class="sv-motif">' + (MOTIFS[d.motyw] || MOTIFS.kwota) + "</div>" +
			'<div class="sv-body"><div class="sv-eyebrow">' + esc(d.eyebrow) + '</div><div class="sv-title">' + esc(d.tytul[0]) + "<em>" + esc(d.tytul[1]) + "</em></div>" +
			'<div class="sv-what">' + (d.usluga ? "<b>" + esc(d.usluga) + "</b>" : "") + esc(d.opis).replace(/(Ok\. )?\d+-\d+ (h|dni)/g, t => '<span style="white-space:nowrap">' + t + "</span>") + "</div>" + (d.dla ? '<div class="sv-for">Dla: <b>' + esc(d.dla) + "</b></div>" : "") +
			'<div class="sv-foot"><div class="sv-value"><small>' + esc(d.etykieta || "WARTOŚĆ") + "</small>" + esc(d.wartosc) + "</div>" +
			'<div class="sv-meta"><dl><dt>Numer</dt><dd>' + esc(d.numer || "-") + "</dd><dt>Ważny do</dt><dd>" + esc(d.wazny || "-") + '</dd></dl><div class="sv-qr" data-qr="' + esc(d.qr || LINK) + '"></div></div></div></div>' +
			(d.podglad ? '<div class="sv-stamp"><span>' + esc(d.podglad) + "</span></div>" : "") + snow(26) + "</div>";
	}
	function back(d) {
		return DEFS + '<div class="sv sv-back' + (d.live ? " is-live" : "") + '" role="img" aria-label="Tył bonu"><div class="sv-grain"></div><div class="sv-ribbon"></div>' +
			'<div class="sv-body"><div class="sv-back-grid"><div style="display:flex;flex-direction:column"><h4>Jak wykorzystać bon</h4><ol>' +
			"<li>Zadzwoń, wyślij SMS albo napisz do nas na Instagramie lub Facebooku.</li><li>Podaj numer bonu i model auta.</li><li>Umówimy termin i odbierzemy auto z Wrocławia, jeśli chcesz.</li></ol>" +
			'<div class="sv-sig"><b>Shield &amp; Silent Studio</b> · okolice Wrocławia<br>shieldnsilent.pl · tel. +48 793 189 230</div></div>' +
			'<div class="sv-terms"><span>Bon na okaziciela, ważny do ' + esc(d.wazny || "-") + ". Nie podlega wymianie na gotówkę.</span><span>Na usługę z bonu albo dowolną inną usługę studia do jego wartości, także w częściach. Do droższej można dopłacić.</span><span>Zakres usługi potwierdzamy po oględzinach auta. Regulamin: shieldnsilent.pl/bon-regulamin</span></div></div></div>" +
			snow(18) + "</div>";
	}
	function qr(root, size) {
		if (!window.QRCode) return;
		(root || document).querySelectorAll("[data-qr]").forEach(el => {
			if (el.firstChild) return;
			try { new QRCode(el, { text: el.dataset.qr, width: size || 200, height: size || 200, colorDark: "#171513", colorLight: "#ffffff", correctLevel: QRCode.CorrectLevel.M }); } catch (e) { }
		});
	}
	// jak w cenniku: „1 590 zł” (Intl dla pl-PL nie grupuje liczb 4-cyfrowych)
	const zl = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " zł";
	window.SVBon = { front, back, qr, zl, esc };
})();
