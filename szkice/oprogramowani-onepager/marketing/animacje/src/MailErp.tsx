import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {FONT} from './fonty';
import domyslne from '../mail-erp/animacja.json';

// Animacja „zamówienie z maila trzeba ręcznie przepisać do starego programu sprzedaży”.
// Wygląda jak nagranie ekranu starego komputera biurowego (klasyczny wygląd okien z lat 2000).
// Żadnych nazw ani logotypów prawdziwych programów. Teksty na ekranie przychodzą z mail-erp/animacja.json.

export const KLATKI_MAILERP = 630; // 21 s przy 30 kl./s

type Pozycja = {literowka?: string; wpisz: string; opcje: string[]; wybor: number; ilosc: string; jm: string};
type Poczta = {
	okno: string;
	od: string;
	nadawca: string;
	temat: string;
	godz: string;
	linie: string[];
	adres: string;
	inne: {od: string; temat: string; godz: string}[];
};
type Program = {
	okno: string;
	zakladki: string[];
	klawisze: string;
	szukaj: string;
	pytanie: string[];
	nowyKontrahent: {nazwa: string; miasto: string};
	pozycje: Pozycja[];
	zapisano: string;
};
export type MailErpProps = {
	format: 'post' | 'story';
	napisy?: string[];
	pasek?: string;
	zegar?: string[];
	pasekZadan?: string[];
	poczta?: Partial<Poczta>;
	program?: Partial<Program>;
};

// ---------- Oś czasu (klatki) ----------
const T = {
	doAdresu: [20, 50],
	zazn: [56, 84],
	doPaska: [112, 136],
	klikPasek: 138,
	erp: 140,
	doKontr: [146, 166],
	klikKontr: 168,
	piszKontr: [172, 198],
	pytanie: 206,
	doTak: [210, 228],
	klikTak: 230,
	formularz: 234,
	piszNazwa: [238, 266],
	tab: 270,
	piszMiasto: [276, 296],
	doOk: [298, 314],
	klikOk: 316,
	doAdresPole: [320, 338],
	klikAdres: 340,
	ctrlV: 346,
	doZakl: [356, 374],
	klikZakl: 376,
	doKomorki: [380, 394],
	klikKomorki: 396,
	odsun: [398, 410],
	doZapisz: [522, 540],
	klikZapisz: 542,
	zapis: 544,
	poczta: 556,
	doPoczty: [566, 616],
};
// Pozycje w tabeli: od = początek pisania, pisz = koniec pisania, strz = pierwsza strzałka w dół,
// enter = wybór z listy, ilosc = wpisanie ilości, koniec = przejście do następnego wiersza.
const P = [
	{od: 400, pisz: 450, strz: 456, enter: 466, ilosc: 474, koniec: 480},
	{od: 486, pisz: 500, strz: 504, enter: 510, ilosc: 518, koniec: 522},
];
const NAPISY_CZAS: [number, number][] = [
	[6, 136],
	[146, 330],
	[558, KLATKI_MAILERP],
];
const PASEK_OD = 570;
const KLAWISZE: {od: number; do: number; tekst: string}[] = [
	{od: 90, do: 110, tekst: 'Ctrl + C'},
	{od: 199, do: 214, tekst: 'Enter'},
	{od: 344, do: 362, tekst: 'Ctrl + V'},
	{od: 421, do: 438, tekst: 'Backspace'},
	{od: 455, do: 470, tekst: '↓   Enter'},
];

// ---------- Wygląd ----------
const PULPIT = '#5b7186';
const SZARY = '#d4d0c8';
const GRANAT = '#0a246a';
const UI = 'Tahoma, Verdana, Arial, sans-serif';
const FS = 25; // podstawowy rozmiar tekstu w oknach
const WYPUKLY = 'inset -2px -2px #404040, inset 2px 2px #ffffff, inset -4px -4px #808080, inset 4px 4px #ebe9e4';
const WCISNIETY = 'inset 2px 2px #404040, inset -2px -2px #ffffff, inset 4px 4px #808080, inset -4px -4px #ebe9e4';
const WKLESLY = 'inset 2px 2px #808080, inset -2px -2px #ffffff, inset 4px 4px #404040, inset -4px -4px #d4d0c8';
const CIENKI = 'inset 2px 2px #808080, inset -2px -2px #ffffff';

const KAMERA_CEL = {x: 540, y: 720}; // punkt widoku, w który trafia środek akcji
// [klatka, zoom, x, y na ekranie]
const KAMERA: [number, number, number, number][] = [
	[0, 1.0, 540, 675],
	[16, 1.0, 540, 675],
	[54, 1.26, 420, 800],
	[100, 1.26, 420, 800],
	[128, 1.0, 540, 675],
	[148, 1.0, 540, 675],
	[170, 1.2, 440, 380],
	[200, 1.2, 440, 400],
	[216, 1.22, 440, 640],
	[300, 1.22, 440, 640],
	[330, 1.0, 540, 675],
	[378, 1.0, 540, 675],
	[398, 1.28, 420, 470],
	[520, 1.28, 420, 470],
	[544, 1.1, 620, 1000],
	[566, 1.0, 540, 675],
	[KLATKI_MAILERP, 1.0, 540, 675],
];

// ---------- Pomocnicze ----------
const plynnie = Easing.inOut(Easing.cubic);
const zakres = (f: number, a: number, b: number, e = plynnie) =>
	interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const miedzy = (f: number, a: number, b: number) => f >= a && f < b;

let plotno: CanvasRenderingContext2D | null = null;
const szerokosc = (tekst: string, font: string) => {
	if (!plotno) plotno = document.createElement('canvas').getContext('2d');
	if (!plotno) return tekst.length * 14;
	plotno.font = font;
	return plotno.measureText(tekst).width;
};

// Pisanie z nierównym rytmem: kolejne litery pojawiają się w [od, do].
const pisz = (f: number, od: number, d: number, tekst: string) => {
	if (f < od || !tekst) return '';
	const wagi = [...tekst].map((_, i) => 0.6 + 0.8 * ((((Math.sin(i * 12.9898 + tekst.length) * 43758.5453) % 1) + 1) % 1));
	const suma = wagi.reduce((a, b) => a + b, 0);
	let t = od;
	let n = 0;
	for (const w of wagi) {
		if (f >= t) n++;
		t += ((d - od) * w) / suma;
	}
	return tekst.slice(0, n);
};

// Tekst wpisywany w komórkę „Nazwa towaru”: najpierw literówka, kasowanie, poprawka.
const tekstPozycji = (f: number, poz: Pozycja, t: (typeof P)[number]) => {
	const dl = t.pisz - t.od;
	if (!poz.literowka) return pisz(f, t.od, t.pisz, poz.wpisz);
	const lit = poz.literowka;
	let wsp = 0;
	while (wsp < lit.length && wsp < poz.wpisz.length && lit[wsp] === poz.wpisz[wsp]) wsp++;
	const kasuj = lit.length - wsp;
	const a = t.od + dl * 0.32;
	const k0 = t.od + dl * 0.48;
	const k1 = t.od + dl * 0.72;
	const d0 = t.od + dl * 0.76;
	if (f < k0) return pisz(f, t.od, a, lit);
	if (f < d0) {
		const n = Math.min(kasuj, Math.floor(((f - k0) / Math.max(1, k1 - k0)) * kasuj) + 1);
		return lit.slice(0, lit.length - n);
	}
	return poz.wpisz.slice(0, wsp) + pisz(f, d0, t.pisz, poz.wpisz.slice(wsp));
};

const Karetka: React.FC<{f: number; h?: number}> = ({f, h = 28}) => (
	<span style={{display: 'inline-block', width: 2, height: h, background: Math.floor(f / 15) % 2 === 0 ? '#000' : 'transparent', verticalAlign: 'middle', marginLeft: 1}} />
);

const Menu: React.FC<{y: number; w: number; pozycje: string[]}> = ({y, w, pozycje}) => (
	<div style={{position: 'absolute', left: 4, top: y, width: w - 8, height: 38, display: 'flex', alignItems: 'center', gap: 28, padding: '0 14px', fontSize: FS - 1}}>
		{pozycje.map((m) => (
			<span key={m}>
				<u>{m[0]}</u>
				{m.slice(1)}
			</span>
		))}
	</div>
);

const IkonaPoczty: React.FC = () => (
	<svg width={26} height={20} viewBox="0 0 26 20">
		<rect x="1" y="1" width="24" height="18" fill="#fff" stroke="#404040" strokeWidth="2" />
		<path d="M1 1 L13 11 L25 1" fill="none" stroke="#404040" strokeWidth="2" />
	</svg>
);
const IkonaProgramu: React.FC = () => (
	<svg width={24} height={24} viewBox="0 0 24 24">
		<rect x="1" y="1" width="22" height="22" fill="#fff" stroke="#404040" strokeWidth="2" />
		<rect x="1" y="1" width="22" height="6" fill="#3a6ea5" />
		<path d="M1 13 H23 M1 18 H23 M9 7 V23" stroke="#808080" strokeWidth="1.5" />
	</svg>
);

const Belka: React.FC<{w: number; tytul: string; aktywne: boolean; ikona: React.ReactNode; male?: boolean}> = ({w, tytul, aktywne, ikona, male}) => (
	<div
		style={{
			position: 'absolute',
			left: 4,
			top: 4,
			width: w - 8,
			height: 42,
			background: aktywne ? `linear-gradient(90deg, ${GRANAT}, #a6caf0)` : 'linear-gradient(90deg, #808080, #c0c0c0)',
			color: aktywne ? '#fff' : '#d4d0c8',
			display: 'flex',
			alignItems: 'center',
			padding: '0 6px 0 10px',
			gap: 10,
			fontWeight: 700,
			fontSize: FS - 1,
		}}
	>
		{ikona}
		<span style={{flex: 1, whiteSpace: 'nowrap', overflow: 'hidden'}}>{tytul}</span>
		{(male ? ['x'] : ['_', 'o', 'x']).map((k) => (
			<div key={k} style={{width: 34, height: 30, background: SZARY, boxShadow: WYPUKLY, marginLeft: k === 'x' ? 4 : 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
				{k === '_' && <div style={{width: 13, height: 4, background: '#000', marginTop: 12}} />}
				{k === 'o' && <div style={{width: 16, height: 14, border: '2px solid #000', borderTopWidth: 4}} />}
				{k === 'x' && (
					<svg width="14" height="14" viewBox="0 0 14 14">
						<path d="M1 1 L13 13 M13 1 L1 13" stroke="#000" strokeWidth="3" />
					</svg>
				)}
			</div>
		))}
	</div>
);

const Okno: React.FC<{x: number; y: number; w: number; h: number; tytul: string; aktywne: boolean; ikona: React.ReactNode; male?: boolean; children?: React.ReactNode}> = ({
	x,
	y,
	w,
	h,
	tytul,
	aktywne,
	ikona,
	male,
	children,
}) => (
	<div style={{position: 'absolute', left: x, top: y, width: w, height: h, background: SZARY, boxShadow: WYPUKLY + ', 3px 4px 0 rgba(0,0,0,.25)', fontFamily: UI, fontSize: FS, color: '#000'}}>
		<Belka w={w} tytul={tytul} aktywne={aktywne} ikona={ikona} male={male} />
		{children}
	</div>
);

const Przycisk: React.FC<{x: number; y: number; w: number; h?: number; tekst: string; wcisniety?: boolean; domyslny?: boolean}> = ({x, y, w, h = 48, tekst, wcisniety, domyslny}) => (
	<div
		style={{
			position: 'absolute',
			left: x,
			top: y,
			width: w,
			height: h,
			background: SZARY,
			boxShadow: (wcisniety ? WCISNIETY : WYPUKLY) + (domyslny ? ', 0 0 0 2px #000' : ''),
			display: 'flex',
			alignItems: 'center',
			justifyContent: 'center',
			paddingTop: wcisniety ? 4 : 0,
			paddingLeft: wcisniety ? 4 : 0,
		}}
	>
		<span style={{outline: domyslny ? '1px dotted #000' : 'none', outlineOffset: 3}}>{tekst}</span>
	</div>
);

const Pole: React.FC<{x: number; y: number; w: number; h?: number; tekst?: string; f: number; aktywne?: boolean; szare?: boolean; wiele?: boolean}> = ({x, y, w, h = 46, tekst = '', f, aktywne, szare, wiele}) => (
	<div
		style={{
			position: 'absolute',
			left: x,
			top: y,
			width: w,
			height: h,
			background: szare ? SZARY : '#fff',
			boxShadow: WKLESLY,
			padding: wiele ? '8px 12px' : '0 12px',
			lineHeight: wiele ? '32px' : `${h}px`,
			whiteSpace: 'nowrap',
			overflow: 'hidden',
			color: szare ? '#555' : '#000',
		}}
	>
		{tekst}
		{aktywne && <Karetka f={f} />}
	</div>
);

const Etykieta: React.FC<{x: number; y: number; tekst: string; h?: number}> = ({x, y, tekst, h = 46}) => (
	<div style={{position: 'absolute', left: x, top: y, height: h, lineHeight: `${h}px`, whiteSpace: 'nowrap'}}>{tekst}</div>
);

// ---------- Kursor ----------
type Ruch = {od: number; do: number; x: number; y: number; tekst?: boolean; liniowo?: boolean};
const KLIKI = [T.klikPasek, T.klikKontr, T.klikTak, T.klikOk, T.klikAdres, T.klikZakl, T.klikKomorki, T.klikZapisz];

const Kursor: React.FC<{x: number; y: number; tekst: boolean; wcisniety: boolean; klik: number}> = ({x, y, tekst, wcisniety, klik}) => {
	const s = wcisniety ? 0.86 : 1;
	const r = 8 + klik * 2;
	return (
		<>
			{klik >= 0 && klik < 12 && (
				<div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: '3px solid rgba(0,0,0,0.35)', opacity: 1 - klik / 12}} />
			)}
			{tekst ? (
				<svg style={{position: 'absolute', left: x - 10, top: y - 22, transform: `scale(${s})`}} width="20" height="44" viewBox="0 0 20 44">
					<path d="M3 2 H8 Q10 2 10 5 Q10 2 12 2 H17 M10 5 V39 M3 42 H8 Q10 42 10 39 Q10 42 12 42 H17" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" />
					<path d="M3 2 H8 Q10 2 10 5 Q10 2 12 2 H17 M10 5 V39 M3 42 H8 Q10 42 10 39 Q10 42 12 42 H17" fill="none" stroke="#000" strokeWidth="2.5" />
				</svg>
			) : (
				<svg style={{position: 'absolute', left: x, top: y, transform: `scale(${s})`, transformOrigin: '0 0'}} width="34" height="52" viewBox="0 0 34 52">
					<path d="M2 2 L2 42 L11.5 33 L18 48 L24 45.5 L17.5 31 L30 31 Z" fill="#fff" stroke="#000" strokeWidth="2.6" strokeLinejoin="round" />
				</svg>
			)}
		</>
	);
};

// ---------- Okno poczty ----------
const POCZTA = {x: 20, y: 20, w: 1040, h: 1250};
const TRESC = {x: 10, y: 566, w: 1020, h: 670, pad: 24, linia: 46};
const FONT_MAILA = '28px Arial';

const OknoPoczty: React.FC<{p: Poczta; aktywne: boolean; zaznaczone: number}> = ({p, aktywne, zaznaczone}) => {
	const wiersze = [{od: p.nadawca, temat: p.temat, godz: p.godz}, ...p.inne].slice(0, 5);
	const kol = [300, 500, 200];
	return (
		<Okno x={POCZTA.x} y={POCZTA.y} w={POCZTA.w} h={POCZTA.h} tytul={p.okno} aktywne={aktywne} ikona={<IkonaPoczty />}>
			<Menu y={46} w={POCZTA.w} pozycje={['Plik', 'Edycja', 'Widok', 'Wiadomość', 'Pomoc']} />
			<div style={{position: 'absolute', left: 4, top: 86, width: POCZTA.w - 8, height: 70, boxShadow: 'inset 0 2px #fff, inset 0 -2px #808080', display: 'flex', alignItems: 'center', gap: 6, padding: '0 10px'}}>
				{['Utwórz', 'Odpowiedz', 'Przekaż', 'Usuń', 'Odbierz'].map((b) => (
					<div key={b} style={{padding: '8px 16px', fontSize: FS - 2}}>
						{b}
					</div>
				))}
			</div>
			<div style={{position: 'absolute', left: 10, top: 164, width: 1020, height: 274, background: '#fff', boxShadow: WKLESLY, overflow: 'hidden'}}>
				<div style={{display: 'flex', height: 40, margin: 4}}>
					{['Od', 'Temat', 'Odebrano'].map((n, i) => (
						<div key={n} style={{width: kol[i], background: SZARY, boxShadow: WYPUKLY, lineHeight: '40px', padding: '0 10px', fontSize: FS - 2}}>
							{n}
						</div>
					))}
				</div>
				{wiersze.map((w, i) => (
					<div key={i} style={{display: 'flex', height: 44, lineHeight: '44px', margin: '0 4px', background: i === 0 ? GRANAT : 'transparent', color: i === 0 ? '#fff' : '#000', fontSize: FS - 1}}>
						{[w.od, w.temat, w.godz].map((t, k) => (
							<div key={k} style={{width: kol[k], padding: '0 10px', whiteSpace: 'nowrap', overflow: 'hidden'}}>
								{t}
							</div>
						))}
					</div>
				))}
			</div>
			<div style={{position: 'absolute', left: 10, top: 448, width: 1020, height: 110, boxShadow: CIENKI, padding: '8px 16px', fontSize: FS - 1, lineHeight: '31px'}}>
				<div>
					<b>Od:</b> {p.od}
				</div>
				<div>
					<b>Temat:</b> {p.temat}
				</div>
				<div>
					<b>Odebrano:</b> dziś, {p.godz}
				</div>
			</div>
			<div style={{position: 'absolute', left: TRESC.x, top: TRESC.y, width: TRESC.w, height: TRESC.h, background: '#fff', boxShadow: WKLESLY}}>
				{p.linie.map((l, i) => {
					const j = p.adres ? l.indexOf(p.adres) : -1;
					return (
						<div key={i} style={{position: 'absolute', left: TRESC.pad, top: TRESC.pad + i * TRESC.linia, height: TRESC.linia, lineHeight: `${TRESC.linia}px`, font: FONT_MAILA, whiteSpace: 'pre'}}>
							{j >= 0 && zaznaczone > 0 ? (
								<>
									{l.slice(0, j)}
									<span style={{background: GRANAT, color: '#fff'}}>{p.adres.slice(0, zaznaczone)}</span>
									{l.slice(j + zaznaczone)}
								</>
							) : (
								l || ' '
							)}
						</div>
					);
				})}
			</div>
		</Okno>
	);
};

// ---------- Okno programu sprzedaży ----------
const ERP = {x: 16, y: 16, w: 1048, h: 1258};
const ZAKL_X = [20, 150, 290, 430];
const ZAKL_W = [130, 140, 140, 160];
const SIATKA = {x: 36, y: 280, kol: [60, 500, 120, 100, 196], nagl: 44, wiersz: 46, wierszy: 12};
const SIATKA_W = SIATKA.kol.reduce((a, b) => a + b, 0);
const POLA = {lx: 40, x: 280, kontr: 290, nip: 356, adres: 422, termin: 552, sposob: 618, uwagi: 684};

const OknoProgramu: React.FC<{p: Program; f: number; adres: string}> = ({p, f, adres}) => {
	const zakladka = f >= T.klikZakl ? 1 : 0;
	const nk = p.nowyKontrahent;
	const kontr = f < T.klikKontr ? '' : f < T.klikOk ? pisz(f, T.piszKontr[0], T.piszKontr[1], p.szukaj) : nk.nazwa;
	const zapisany = f >= T.zapis;

	// Stan tabeli pozycji
	const wiersze = p.pozycje.slice(0, P.length).map((poz, i) => {
		const t = P[i];
		const wybrane = f >= t.enter;
		const wpisany = tekstPozycji(f, poz, t);
		const lista = !wybrane && f >= t.od && wpisany.length >= 2 ? poz.opcje.filter((o) => o.toLowerCase().startsWith(wpisany.toLowerCase())) : null;
		let kroki = 0;
		for (let k = 0; k < poz.wybor; k++) if (f >= t.strz + k * 5) kroki++;
		return {
			t,
			widac: f >= t.od,
			edycjaNazwy: miedzy(f, t.od, t.enter),
			edycjaIlosci: miedzy(f, t.enter + 2, t.koniec),
			nazwa: wybrane ? poz.opcje[poz.wybor] ?? wpisany : wpisany,
			ilosc: f >= t.ilosc ? poz.ilosc : '',
			jm: wybrane ? poz.jm : '',
			cena: wybrane ? 'z cennika' : '',
			lista,
			podswietlona: poz.opcje[kroki],
		};
	});
	let aktywny = 0;
	wiersze.forEach((w, i) => {
		if (f >= w.t.od - 4 && i > 0) aktywny = i;
	});
	const zapisanych = wiersze.filter((w) => f >= w.t.enter).length;

	const gx = SIATKA.x;
	const kolX = SIATKA.kol.map((_, i) => gx + SIATKA.kol.slice(0, i).reduce((a, b) => a + b, 0));
	const wierszY = (i: number) => SIATKA.y + SIATKA.nagl + i * SIATKA.wiersz;
	const podSiatka = SIATKA.y + SIATKA.nagl + SIATKA.wierszy * SIATKA.wiersz + 28;

	return (
		<Okno x={ERP.x} y={ERP.y} w={ERP.w} h={ERP.h} tytul={p.okno} aktywne ikona={<IkonaProgramu />}>
			<Menu y={46} w={ERP.w} pozycje={['Dokument', 'Edycja', 'Widok', 'Narzędzia', 'Pomoc']} />
			<div style={{position: 'absolute', left: 4, top: 84, width: ERP.w - 8, height: 58, boxShadow: 'inset 0 2px #fff, inset 0 -2px #808080', display: 'flex', alignItems: 'center', padding: '0 8px', fontSize: FS - 2}}>
				{['Nowy', 'Drukuj', 'Podgląd', 'Kalkulator'].map((b, i) => (
					<React.Fragment key={b}>
						{i > 0 && <div style={{width: 2, height: 34, background: '#808080', borderRight: '2px solid #fff', margin: '0 6px'}} />}
						<div style={{padding: '6px 14px'}}>{b}</div>
					</React.Fragment>
				))}
			</div>
			<Etykieta x={24} y={152} tekst="Numer:" />
			<Pole x={124} y={152} w={260} tekst="ZK/auto" f={f} szare />
			<Etykieta x={430} y={152} tekst="Magazyn:" />
			<Pole x={556} y={152} w={330} tekst="MAG - główny" f={f} />
			<div style={{position: 'absolute', left: 840, top: 156, width: 42, height: 38, background: SZARY, boxShadow: WYPUKLY, fontSize: 16, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>▼</div>

			{/* Panel zakładek */}
			<div style={{position: 'absolute', left: 16, top: 252, width: ERP.w - 32, height: 828, boxShadow: WYPUKLY}} />
			{p.zakladki.slice(0, 4).map((z, i) => {
				const akt = i === zakladka;
				return (
					<div
						key={z}
						style={{
							position: 'absolute',
							left: ZAKL_X[i] - (akt ? 4 : 0),
							top: akt ? 204 : 212,
							width: ZAKL_W[i] + (akt ? 8 : 0),
							height: akt ? 52 : 42,
							background: SZARY,
							boxShadow: 'inset 2px 2px #fff, inset -2px 0 #404040, inset -4px 0 #808080',
							display: 'flex',
							alignItems: 'center',
							justifyContent: 'center',
							zIndex: akt ? 2 : 1,
						}}
					>
						<span style={{outline: akt && f >= T.klikZakl && f < T.klikKomorki ? '1px dotted #000' : 'none', outlineOffset: 2}}>{z}</span>
					</div>
				);
			})}

			{zakladka === 0 ? (
				<>
					<Etykieta x={POLA.lx} y={POLA.kontr} tekst="Kontrahent:" />
					<Pole x={POLA.x} y={POLA.kontr} w={560} tekst={kontr} f={f} aktywne={miedzy(f, T.klikKontr, T.pytanie)} />
					<Przycisk x={848} y={POLA.kontr} w={56} h={46} tekst="..." />
					<Etykieta x={POLA.lx} y={POLA.nip} tekst="NIP:" />
					<Pole x={POLA.x} y={POLA.nip} w={300} f={f} />
					<Etykieta x={POLA.lx} y={POLA.adres} tekst="Adres dostawy:" />
					<Pole x={POLA.x} y={POLA.adres} w={700} h={110} wiele tekst={f >= T.ctrlV + 2 ? adres : ''} f={f} aktywne={miedzy(f, T.klikAdres, T.klikZakl)} />
					<Etykieta x={POLA.lx} y={POLA.termin} tekst="Termin dostawy:" />
					<Pole x={POLA.x} y={POLA.termin} w={240} tekst="__.__.____" f={f} />
					<Etykieta x={POLA.lx} y={POLA.sposob} tekst="Sposób dostawy:" />
					<Pole x={POLA.x} y={POLA.sposob} w={400} tekst="Transport własny" f={f} />
					<div style={{position: 'absolute', left: POLA.x + 354, top: POLA.sposob + 4, width: 42, height: 38, background: SZARY, boxShadow: WYPUKLY, fontSize: 16, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>▼</div>
					<Etykieta x={POLA.lx} y={POLA.uwagi} tekst="Uwagi:" />
					<Pole x={POLA.x} y={POLA.uwagi} w={700} h={150} wiele f={f} />
				</>
			) : (
				<>
					<div style={{position: 'absolute', left: gx, top: SIATKA.y, width: SIATKA_W + 8, height: SIATKA.nagl + SIATKA.wierszy * SIATKA.wiersz + 8, background: '#fff', boxShadow: WKLESLY}} />
					{['Lp', 'Nazwa towaru', 'Ilość', 'J.m.', 'Cena'].map((n, i) => (
						<div key={n} style={{position: 'absolute', left: kolX[i] + 4, top: SIATKA.y + 4, width: SIATKA.kol[i], height: SIATKA.nagl - 4, background: SZARY, boxShadow: WYPUKLY, lineHeight: `${SIATKA.nagl - 4}px`, padding: '0 10px', fontSize: FS - 2}}>
							{n}
						</div>
					))}
					{Array.from({length: SIATKA.wierszy}).map((_, r) => {
						const w = wiersze[r];
						const akt = r === aktywny;
						return (
							<div key={r} style={{position: 'absolute', left: gx + 4, top: wierszY(r) + 4, width: SIATKA_W, height: SIATKA.wiersz, background: akt ? '#ffff9c' : '#fff'}}>
								{SIATKA.kol.map((kw, k) => {
									const edycja = !!w && ((k === 1 && w.edycjaNazwy) || (k === 2 && w.edycjaIlosci));
									const tekst = !w || !w.widac ? '' : [String(r + 1), w.nazwa, w.ilosc, w.jm, w.cena][k];
									return (
										<div
											key={k}
											style={{
												position: 'absolute',
												left: kolX[k] - gx,
												top: 0,
												width: kw,
												height: SIATKA.wiersz,
												borderRight: '1px solid #c0c0c0',
												borderBottom: '1px solid #c0c0c0',
												lineHeight: `${SIATKA.wiersz}px`,
												padding: '0 10px',
												whiteSpace: 'nowrap',
												overflow: 'hidden',
												background: edycja ? '#fff' : 'transparent',
												boxShadow: edycja ? 'inset 0 0 0 2px #000' : 'none',
												color: k === 4 ? '#777' : '#000',
												textAlign: k === 2 ? 'right' : 'left',
												fontSize: FS - 1,
											}}
										>
											{tekst}
											{edycja && <Karetka f={f} h={26} />}
										</div>
									);
								})}
							</div>
						);
					})}
					<Etykieta x={gx} y={podSiatka} tekst={`Pozycji: ${zapisanych}`} />
					<Przycisk x={640} y={podSiatka} w={170} h={46} tekst="Dodaj (Ins)" />
					<Przycisk x={822} y={podSiatka} w={170} h={46} tekst="Usuń (F8)" />
					{/* Lista podpowiedzi pod edytowaną komórką */}
					{wiersze.map((w, r) =>
						w.lista ? (
							<div
								key={r}
								style={{
									position: 'absolute',
									left: kolX[1] + 4,
									top: wierszY(r) + 4 + SIATKA.wiersz,
									width: SIATKA.kol[1] + 40,
									background: '#fff',
									border: '2px solid #000',
									boxShadow: '4px 4px 0 rgba(0,0,0,.3)',
									zIndex: 5,
									fontSize: FS - 1,
								}}
							>
								{w.lista.length === 0 ? (
									<div style={{height: 44, lineHeight: '44px', padding: '0 10px', color: '#808080', fontStyle: 'italic'}}>Brak pozycji</div>
								) : (
									w.lista.map((o) => (
										<div key={o} style={{height: 44, lineHeight: '44px', padding: '0 10px', background: o === w.podswietlona ? GRANAT : '#fff', color: o === w.podswietlona ? '#fff' : '#000', whiteSpace: 'nowrap'}}>
											{o}
										</div>
									))
								)}
							</div>
						) : null,
					)}
				</>
			)}

			<Przycisk x={680} y={1094} w={170} h={52} tekst="Zapisz" domyslny wcisniety={miedzy(f, T.klikZapisz - 1, T.klikZapisz + 4)} />
			<Przycisk x={862} y={1094} w={170} h={52} tekst="Anuluj" />
			<div style={{position: 'absolute', left: 8, top: 1164, width: ERP.w - 16, height: 40, boxShadow: CIENKI, lineHeight: '40px', padding: '0 14px', fontSize: FS - 3, whiteSpace: 'pre'}}>{p.klawisze}</div>
			<div style={{position: 'absolute', left: 8, top: 1210, width: ERP.w - 16, height: 40, display: 'flex', gap: 6, fontSize: FS - 3}}>
				<div style={{flex: 1, boxShadow: CIENKI, lineHeight: '40px', padding: '0 12px', fontWeight: zapisany ? 700 : 400}}>{zapisany ? p.zapisano : 'Gotowy'}</div>
				<div style={{width: 90, boxShadow: CIENKI, lineHeight: '40px', textAlign: 'center'}}>NUM</div>
				<div style={{width: 260, boxShadow: CIENKI, lineHeight: '40px', padding: '0 12px'}}>Magazyn: MAG</div>
			</div>
		</Okno>
	);
};

// ---------- Okna dialogowe ----------
const PYT = {x: 230, y: 520, w: 620, h: 250};
const FORM = {x: 170, y: 420, w: 740, h: 440};

const Pytanie: React.FC<{p: Program; f: number}> = ({p, f}) => (
	<Okno x={PYT.x} y={PYT.y} w={PYT.w} h={PYT.h} tytul="Pytanie" aktywne ikona={null} male>
		<div style={{position: 'absolute', left: 30, top: 70, width: 56, height: 56, borderRadius: '50%', background: '#fff', border: '3px solid #404040', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#1c4ec0', fontWeight: 700, fontSize: 36}}>?</div>
		<div style={{position: 'absolute', left: 110, top: 66, lineHeight: '36px'}}>
			{p.pytanie.map((l) => (
				<div key={l}>{l}</div>
			))}
		</div>
		<Przycisk x={170} y={180} w={130} h={46} tekst="Tak" domyslny wcisniety={miedzy(f, T.klikTak - 1, T.klikTak + 3)} />
		<Przycisk x={320} y={180} w={130} h={46} tekst="Nie" />
	</Okno>
);

const Formularz: React.FC<{p: Program; f: number}> = ({p, f}) => {
	const nk = p.nowyKontrahent;
	const pola: [string, string, boolean][] = [
		['Nazwa:', pisz(f, T.piszNazwa[0], T.piszNazwa[1], nk.nazwa), miedzy(f, T.formularz, T.tab)],
		['Miasto:', pisz(f, T.piszMiasto[0], T.piszMiasto[1], nk.miasto), miedzy(f, T.tab, T.klikOk)],
		['NIP:', '', false],
		['Telefon:', '', false],
	];
	return (
		<Okno x={FORM.x} y={FORM.y} w={FORM.w} h={FORM.h} tytul="Nowy kontrahent" aktywne ikona={null} male>
			{pola.map(([l, t, a], i) => (
				<React.Fragment key={l}>
					<Etykieta x={30} y={74 + i * 66} tekst={l} />
					<Pole x={200} y={74 + i * 66} w={500} tekst={t} f={f} aktywne={a} />
				</React.Fragment>
			))}
			<Przycisk x={420} y={370} w={140} h={48} tekst="OK" domyslny wcisniety={miedzy(f, T.klikOk - 1, T.klikOk + 3)} />
			<Przycisk x={576} y={370} w={140} h={48} tekst="Anuluj" />
		</Okno>
	);
};

// ---------- Pasek zadań ----------
const PASEK_Y = 1290;
const PasekZadan: React.FC<{f: number; nazwy: string[]; zegar: string}> = ({f, nazwy, zegar}) => {
	const aktywny = f >= T.erp ? 1 : 0;
	const nowa = f >= T.poczta;
	const miga = nowa && Math.floor((f - T.poczta) / 12) % 2 === 0;
	const btn = (i: number, x: number, w: number, tekst: string, ikona: React.ReactNode) => {
		const akt = i === aktywny;
		const flash = i === 0 && miga;
		return (
			<div
				style={{
					position: 'absolute',
					left: x,
					top: PASEK_Y + 8,
					width: w,
					height: 46,
					background: flash ? GRANAT : akt ? '#ebe9e4' : SZARY,
					color: flash ? '#fff' : '#000',
					boxShadow: akt && !flash ? WCISNIETY : WYPUKLY,
					display: 'flex',
					alignItems: 'center',
					gap: 12,
					padding: '0 14px',
					fontWeight: akt || nowa && i === 0 ? 700 : 400,
					fontSize: FS - 1,
					whiteSpace: 'nowrap',
				}}
			>
				{ikona}
				{tekst}
			</div>
		);
	};
	return (
		<div style={{fontFamily: UI}}>
			<div style={{position: 'absolute', left: 0, top: PASEK_Y, width: 1080, height: 60, background: SZARY, boxShadow: 'inset 0 2px #ffffff, inset 0 4px #ebe9e4'}} />
			{btn(0, 8, 300, nowa ? `${nazwy[0]} (1)` : nazwy[0], <IkonaPoczty />)}
			{btn(1, 316, 340, nazwy[1], <IkonaProgramu />)}
			<div style={{position: 'absolute', left: 942, top: PASEK_Y + 8, width: 130, height: 46, boxShadow: CIENKI, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: FS - 1}}>{zegar}</div>
		</div>
	);
};

// ---------- Kompozycja ----------
export const MailErp: React.FC<MailErpProps> = (props) => {
	const f = useCurrentFrame();
	const d = domyslne as unknown as {napisy: string[]; pasek: string; zegar: string[]; pasekZadan: string[]; poczta: Poczta; program: Program};
	const p = {
		napisy: props.napisy ?? d.napisy,
		pasek: props.pasek ?? d.pasek,
		zegar: props.zegar ?? d.zegar,
		pasekZadan: props.pasekZadan ?? d.pasekZadan,
		poczta: {...d.poczta, ...props.poczta} as Poczta,
		program: {...d.program, ...props.program} as Program,
	};
	const story = props.format === 'story';

	// Zaznaczenie adresu w mailu (wynika z położenia kursora)
	const iA = p.poczta.linie.findIndex((l) => p.poczta.adres && l.includes(p.poczta.adres));
	const liniaA = iA >= 0 ? p.poczta.linie[iA] : '';
	const przed = iA >= 0 ? liniaA.slice(0, liniaA.indexOf(p.poczta.adres)) : '';
	const tekstX = POCZTA.x + TRESC.x + TRESC.pad;
	const adresX0 = tekstX + szerokosc(przed, FONT_MAILA);
	const adresX1 = tekstX + szerokosc(przed + p.poczta.adres, FONT_MAILA);
	const adresY = POCZTA.y + TRESC.y + TRESC.pad + Math.max(0, iA) * TRESC.linia + TRESC.linia / 2;

	// Kursor
	const ruchy: Ruch[] = [
		{od: T.doAdresu[0], do: T.doAdresu[1], x: adresX0, y: adresY, tekst: true},
		{od: T.zazn[0], do: T.zazn[1], x: adresX1 + 2, y: adresY + 2, tekst: true, liniowo: true},
		{od: T.doPaska[0], do: T.doPaska[1], x: 612, y: PASEK_Y + 30},
		{od: T.doKontr[0], do: T.doKontr[1], x: ERP.x + POLA.x + 430, y: ERP.y + POLA.kontr + 23, tekst: true},
		{od: T.doTak[0], do: T.doTak[1], x: PYT.x + 266, y: PYT.y + 206},
		{od: T.doOk[0], do: T.doOk[1], x: FORM.x + 486, y: FORM.y + 392},
		{od: T.doAdresPole[0], do: T.doAdresPole[1], x: ERP.x + POLA.x + 540, y: ERP.y + POLA.adres + 40, tekst: true},
		{od: T.doZakl[0], do: T.doZakl[1], x: ERP.x + ZAKL_X[1] + 64, y: ERP.y + 230},
		{od: T.doKomorki[0], do: T.doKomorki[1], x: ERP.x + SIATKA.x + 470, y: ERP.y + SIATKA.y + SIATKA.nagl + 27, tekst: true},
		{od: T.odsun[0], do: T.odsun[1], x: 800, y: 640},
		{od: T.doZapisz[0], do: T.doZapisz[1], x: ERP.x + 806, y: ERP.y + 1124},
		{od: T.doPoczty[0], do: T.doPoczty[1], x: 190, y: PASEK_Y + 34},
	];
	let kx = 760;
	let ky = 1000;
	let kTekst = false;
	for (const r of ruchy) {
		if (f >= r.do) {
			kx = r.x;
			ky = r.y;
			kTekst = !!r.tekst;
			continue;
		}
		if (f > r.od) {
			const t = zakres(f, r.od, r.do, r.liniowo ? Easing.inOut(Easing.quad) : plynnie);
			kx = kx + (r.x - kx) * t;
			ky = ky + (r.y - ky) * t;
			if (t > 0.85) kTekst = !!r.tekst;
		}
		break;
	}
	let zazn = 0;
	if (f >= T.zazn[0] && iA >= 0) {
		for (let n = 1; n <= p.poczta.adres.length; n++) {
			if (tekstX + szerokosc(przed + p.poczta.adres.slice(0, n), FONT_MAILA) <= kx + 6) zazn = n;
		}
	}
	const ostatniKlik = [...KLIKI, T.zazn[0]].filter((k) => k <= f).sort((a, b) => b - a)[0];
	const klik = ostatniKlik === undefined ? -1 : f - ostatniKlik;
	const wcisniety = (klik >= 0 && klik < 4) || miedzy(f, T.zazn[0], T.zazn[1] + 1);

	// Zegar
	const [h0, m0] = (p.zegar[0] ?? '14:02').split(':').map(Number);
	const [h1, m1] = (p.zegar[1] ?? '14:09').split(':').map(Number);
	const minuty = h0 * 60 + m0 + Math.floor((h1 * 60 + m1 - (h0 * 60 + m0)) * Math.min(1, f / T.poczta));
	const zegar = `${Math.floor(minuty / 60)}:${String(minuty % 60).padStart(2, '0')}`;

	// Kamera
	let seg = 0;
	while (seg < KAMERA.length - 2 && f >= KAMERA[seg + 1][0]) seg++;
	const [fa, za, xa, ya] = KAMERA[seg];
	const [fb, zb, xb, yb] = KAMERA[seg + 1];
	const tk = zakres(f, fa, fb);
	const z = za + (zb - za) * tk;
	const fx = xa + (xb - xa) * tk;
	const fy = ya + (yb - ya) * tk;
	const tx = Math.min(0, Math.max(1080 - 1080 * z, KAMERA_CEL.x - fx * z));
	const ty = Math.min(0, Math.max(1350 - 1350 * z, KAMERA_CEL.y - fy * z));

	const klawisz = KLAWISZE.find((k) => miedzy(f, k.od, k.do));
	const napis = NAPISY_CZAS.findIndex(([a, b]) => miedzy(f, a, b));
	const nc = napis >= 0 ? NAPISY_CZAS[napis] : [0, 0];

	return (
		<AbsoluteFill style={{background: story ? '#0f0f10' : PULPIT, fontFamily: FONT}}>
			<div style={{position: 'absolute', left: 0, top: story ? 285 : 0, width: 1080, height: 1350, overflow: 'hidden', background: PULPIT}}>
				<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1350, transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) scale(${z})`}}>
					<OknoPoczty p={p.poczta} aktywne={f < T.erp} zaznaczone={zazn} />
					{f >= T.erp && <OknoProgramu p={p.program} f={f} adres={p.poczta.adres} />}
					{miedzy(f, T.pytanie, T.klikTak + 2) && <Pytanie p={p.program} f={f} />}
					{miedzy(f, T.formularz, T.klikOk + 2) && <Formularz p={p.program} f={f} />}
					<PasekZadan f={f} nazwy={p.pasekZadan} zegar={zegar} />
					<Kursor x={kx} y={ky} tekst={kTekst} wcisniety={wcisniety} klik={klik} />
				</div>
				{klawisz && (
					<div
						style={{
							position: 'absolute',
							right: 36,
							top: 1150,
							padding: '12px 24px',
							borderRadius: 12,
							background: 'rgba(20,20,20,0.78)',
							color: '#fff',
							fontWeight: 600,
							fontSize: 32,
							whiteSpace: 'pre',
							opacity: Math.min(zakres(f, klawisz.od, klawisz.od + 3), 1 - zakres(f, klawisz.do - 3, klawisz.do)),
						}}
					>
						{klawisz.tekst}
					</div>
				)}
			</div>

			{napis >= 0 && p.napisy[napis] && (
				<div style={{position: 'absolute', left: 0, right: 0, top: story ? 172 : 110, display: 'flex', justifyContent: 'center'}}>
					<div
						style={{
							background: '#fff',
							color: '#111',
							fontWeight: 800,
							fontSize: 46,
							padding: '16px 30px',
							borderRadius: 18,
							boxShadow: '0 4px 18px rgba(0,0,0,.25)',
							opacity: Math.min(zakres(f, nc[0], nc[0] + 8), nc[1] >= KLATKI_MAILERP ? 1 : 1 - zakres(f, nc[1] - 6, nc[1])),
							transform: `scale(${0.94 + 0.06 * zakres(f, nc[0], nc[0] + 8, Easing.out(Easing.cubic))})`,
						}}
					>
						{p.napisy[napis]}
					</div>
				</div>
			)}

			{f >= PASEK_OD && p.pasek && (
				<div style={{position: 'absolute', left: 0, right: 0, top: story ? 1662 : 1000, display: 'flex', justifyContent: 'center'}}>
					<div
						style={{
							background: '#d93425',
							color: '#fff',
							fontWeight: 600,
							fontSize: 32,
							padding: '14px 28px',
							borderRadius: 12,
							opacity: zakres(f, PASEK_OD, PASEK_OD + 10),
							transform: `translateY(${(1 - zakres(f, PASEK_OD, PASEK_OD + 10, Easing.out(Easing.cubic))) * 20}px)`,
						}}
					>
						{p.pasek}
					</div>
				</div>
			)}
		</AbsoluteFill>
	);
};
