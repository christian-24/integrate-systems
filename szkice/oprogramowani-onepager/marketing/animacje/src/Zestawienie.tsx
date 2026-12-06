import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {FONT} from './fonty';
import domyslne from '../zestawienie-piatek/animacja.json';

// „Zestawienie na poniedziałek, sklejane w piątek po południu”: ktoś w biurze kopiuje dane z eksportu programu
// sprzedaży i z drugiego arkusza do zestawienia tygodniowego. Wklejenie o wiersz za nisko, #N/D, poprawka ręczna.
// Wygląd zwykłego biurka z arkuszami (bez logo i nazw programów). Teksty i dane w zestawienie-piatek/animacja.json.

export const KLATKI_ZESTAWIENIE = 510; // 17 s przy 30 kl./s

type Arkusz = {plik: string; kolumny: string[]; szer: number[]; wiersze: string[][]};
type Ustawienia = {
	napisy: string[];
	pasek: string;
	dzien: string;
	zegar: string[];
	eksport: Arkusz;
	zamowienia: Arkusz;
	zestawienie: {plik: string; kolumny: string[]; szer: number[]};
	formula: string;
	doWyslania: string[];
	poprawka: string;
	gotowy: string;
	zapisano: string;
};
export type ZestawienieProps = {format: 'post' | 'story'} & Partial<Ustawienia>;

// ---------- Oś czasu (klatki) ----------
const T = {
	otwarcia: [10, 34, 58], // eksport, zamówienia, zestawienie
	// 1. Klient + Zamówienia z arkusza zamówień
	doZam: [80, 96],
	ciagnij1: [98, 114],
	ctrlC1: 118,
	doZesA2: [126, 142],
	klikZesA2: 144,
	ctrlV1: 150,
	// 2. Wysłane z eksportu: wklejone o wiersz za nisko, cofnięte, wklejone ponownie
	doBelki: [166, 180],
	klikBelki: 182,
	doEksD2: [186, 198],
	ciagnij2: [200, 214],
	ctrlC2: 218,
	doC3: [224, 240],
	klikC3: 242,
	ctrlV2: 248,
	ctrlZ: 276,
	doC2: [280, 290],
	klikC2: 292,
	ctrlV3: 298,
	// 3. Do wysłania: formuła, #N/D, poprawka ręczna
	doD2: [312, 326],
	klikD2: 328,
	pisz: [332, 354],
	ctrlEnter: 358,
	doUchwyt: [360, 370],
	ciagnij3: [372, 386],
	wypelnij: 388,
	doBlad: [400, 412],
	klikBlad: 414,
	wpisz: 420,
	enter: 426,
	// 4. Zapis
	doZapisz: [444, 458],
	klikZapisz: 460,
	zapis: 462,
};
const ZEGAR_OD = [0, 80, 166, 312, 440]; // zegar zmienia się, gdy kamera jest oddalona
const NAPISY_CZAS: [number, number][] = [
	[4, 76],
	[82, 236],
	[440, KLATKI_ZESTAWIENIE],
];
const PASEK_OD = 470;
const KLAWISZE: {od: number; do: number; tekst: string}[] = [
	{od: 116, do: 132, tekst: 'Ctrl + C'},
	{od: 148, do: 162, tekst: 'Ctrl + V'},
	{od: 216, do: 230, tekst: 'Ctrl + C'},
	{od: 246, do: 260, tekst: 'Ctrl + V'},
	{od: 274, do: 288, tekst: 'Ctrl + Z'},
	{od: 296, do: 310, tekst: 'Ctrl + V'},
	{od: 356, do: 370, tekst: 'Ctrl + Enter'},
	{od: 418, do: 434, tekst: '2   Enter'},
];
const KLIKI = [T.ciagnij1[0], T.klikZesA2, T.klikBelki, T.ciagnij2[0], T.klikC3, T.klikC2, T.klikD2, T.ciagnij3[0], T.klikBlad, T.klikZapisz];
const CIAGNIECIA: [number, number][] = [
	[T.ciagnij1[0], T.ciagnij1[1] + 1],
	[T.ciagnij2[0], T.ciagnij2[1] + 1],
	[T.ciagnij3[0], T.ciagnij3[1] + 1],
];

// ---------- Kamera: [klatka, zoom, x, y punktu akcji] ----------
const KAMERA_CEL = {x: 540, y: 700};
// x = 300 trzyma lewą krawędź (kolumna z klientami zawsze widoczna).
const KAMERA: [number, number, number, number][] = [
	[0, 1.0, 540, 675],
	[184, 1.0, 540, 675],
	[200, 1.12, 300, 380],
	[222, 1.12, 300, 380],
	[240, 1.16, 300, 1000],
	[298, 1.16, 300, 1000],
	[312, 1.0, 540, 675],
	[318, 1.0, 540, 675],
	[334, 1.2, 300, 1000],
	[426, 1.2, 300, 1000],
	[440, 1.0, 540, 675],
	[KLATKI_ZESTAWIENIE, 1.0, 540, 675],
];

// ---------- Wygląd ----------
const SANS = 'Arial, Helvetica, sans-serif';
const C = {
	pulpit1: '#5d7285',
	pulpit2: '#3f5262',
	ramka: '#c9c9c9',
	naglowek: '#efefef',
	siatka: '#dadada',
	tekst: '#202020',
	szary: '#6a6a6a',
	zazn: 'rgba(70,100,140,0.16)',
	naglZazn: '#dde3ea',
	marka: '#d93425',
};
const TYTUL = 50;
const FORMULA = 46;
const KOLNAGL = 34;
const NR = 44;
const WIERSZ = 48;
const STATUS = 34;

type Prost = {x: number; y: number; w: number; h: number};
const O_EKS: Prost = {x: 20, y: 120, w: 1040, h: 548};
const O_ZAM: Prost = {x: 46, y: 160, w: 1014, h: 508};
const O_ZES: Prost = {x: 20, y: 680, w: 1040, h: 600};
const PASEK_Y = 1290;
const SCHOWEK = 'Zaznacz miejsce docelowe i wklej';

// ---------- Pomocnicze ----------
const plynnie = Easing.inOut(Easing.cubic);
const zakres = (f: number, a: number, b: number, e = plynnie) =>
	interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const miedzy = (f: number, a: number, b: number) => f >= a && f < b;
const litera = (k: number) => String.fromCharCode(65 + k);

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

// Komórka (k: kolumna od 0, w: wiersz arkusza od 1; wiersz 1 to nazwy kolumn) w układzie ekranu
const komorka = (o: Prost, szer: number[], k: number, w: number): Prost => ({
	x: o.x + NR + szer.slice(0, k).reduce((s, v) => s + v, 0),
	y: o.y + TYTUL + FORMULA + KOLNAGL + (w - 1) * WIERSZ,
	w: szer[k],
	h: WIERSZ,
});

type Zakres = {k0: number; w0: number; k1: number; w1: number};
const prostZakresu = (o: Prost, szer: number[], z: Zakres): Prost => {
	const a = komorka(o, szer, z.k0, z.w0);
	const b = komorka(o, szer, z.k1, z.w1);
	return {x: a.x - o.x, y: a.y - o.y, w: b.x + b.w - a.x, h: b.y + b.h - a.y};
};

const Karetka: React.FC<{f: number}> = ({f}) => (
	<span style={{display: 'inline-block', width: 2, height: 26, background: Math.floor(f / 15) % 2 === 0 ? '#000' : 'transparent', verticalAlign: 'middle', marginLeft: 1}} />
);

const IkonaArkusza: React.FC<{male?: boolean}> = ({male}) => (
	<div style={{width: male ? 18 : 22, height: male ? 22 : 26, border: '2px solid #7b8791', borderRadius: 3, background: '#fff', boxSizing: 'border-box', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1, padding: 2, flexShrink: 0}}>
		{[0, 1, 2, 3].map((k) => (
			<i key={k} style={{background: '#b9c3cb', display: 'block'}} />
		))}
	</div>
);

const IkonaZapisu: React.FC = () => (
	<svg width={26} height={26} viewBox="0 0 26 26" style={{display: 'block'}}>
		<path d="M3 3 H19 L23 7 V23 H3 Z" fill="#fff" stroke="#55626d" strokeWidth="2" strokeLinejoin="round" />
		<rect x="7" y="3" width="10" height="7" fill="#b9c3cb" stroke="#55626d" strokeWidth="1.5" />
		<rect x="7" y="15" width="12" height="8" fill="#eef1f3" stroke="#55626d" strokeWidth="1.5" />
	</svg>
);

// ---------- Okno arkusza ----------
type OknoProps = {
	o: Prost;
	plik: string;
	szer: number[];
	dane: string[][]; // dane[0] = wiersz 1 (nazwy kolumn)
	f: number;
	aktywne: boolean;
	wej: number;
	z: number;
	adres: string;
	tresc: string;
	zazn?: Zakres;
	mrowki?: Zakres;
	edycja?: {k: number; w: number; tekst: string};
	uchwyt?: boolean;
	status: string;
	statusMocny?: boolean;
	csv?: boolean;
	zapis?: boolean;
	wcisnietyZapis?: boolean;
};

const OknoArkusza: React.FC<OknoProps> = (p) => {
	const {o, szer, f} = p;
	if (p.wej <= 0) return null;
	const wierszy = Math.ceil((o.h - TYTUL - FORMULA - KOLNAGL - STATUS) / WIERSZ);
	// puste kolumny do prawej krawędzi okna, jak w prawdziwym arkuszu
	const kolumny = [...szer];
	while (NR + kolumny.reduce((a, b) => a + b, 0) < o.w) kolumny.push(130);
	const zr = p.zazn ? prostZakresu(o, szer, p.zazn) : null;
	const mr = p.mrowki ? prostZakresu(o, szer, p.mrowki) : null;
	return (
		<div
			style={{
				position: 'absolute',
				left: o.x,
				top: o.y,
				width: o.w,
				height: o.h,
				zIndex: p.z,
				background: '#fff',
				border: `1px solid ${p.aktywne ? '#8a8a8a' : C.ramka}`,
				boxShadow: p.aktywne ? '0 18px 48px rgba(0,0,0,.45)' : '0 10px 30px rgba(0,0,0,.3)',
				opacity: p.wej,
				transform: `scale(${0.94 + 0.06 * p.wej})`,
				overflow: 'hidden',
				fontFamily: SANS,
				color: C.tekst,
				boxSizing: 'border-box',
			}}
		>
			{/* pasek tytułu */}
			<div style={{height: TYTUL, background: p.aktywne ? '#f7f7f7' : '#e6e6e6', display: 'flex', alignItems: 'center', padding: '0 14px', gap: 12, borderBottom: `1px solid ${C.ramka}`, boxSizing: 'border-box'}}>
				<IkonaArkusza />
				{p.zapis ? (
					<div style={{padding: 3, borderRadius: 4, background: p.wcisnietyZapis ? '#cfd8e0' : 'transparent', display: 'flex'}}>
						<IkonaZapisu />
					</div>
				) : null}
				<div style={{flex: 1, fontSize: 21, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', color: p.aktywne ? C.tekst : C.szary}}>{p.plik}</div>
				<div style={{fontSize: 20, color: C.szary, letterSpacing: 10}}>–▢✕</div>
			</div>
			{/* pasek formuły */}
			<div style={{height: FORMULA, display: 'flex', alignItems: 'center', borderBottom: `1px solid ${C.ramka}`, fontSize: 21, boxSizing: 'border-box'}}>
				<div style={{width: 80, textAlign: 'center', borderRight: `1px solid ${C.ramka}`, height: '100%', lineHeight: `${FORMULA}px`}}>{p.adres}</div>
				<div style={{width: 46, textAlign: 'center', fontStyle: 'italic', color: C.szary}}>fx</div>
				<div style={{flex: 1, whiteSpace: 'nowrap', overflow: 'hidden'}}>
					{p.tresc}
					{p.edycja ? <Karetka f={f} /> : null}
				</div>
			</div>
			{/* nagłówki kolumn */}
			<div style={{height: KOLNAGL, display: 'flex', background: C.naglowek, borderBottom: `1px solid ${C.siatka}`, fontSize: 18, color: C.szary, boxSizing: 'border-box'}}>
				<div style={{width: NR, flexShrink: 0, borderRight: `1px solid ${C.siatka}`, boxSizing: 'border-box'}} />
				{kolumny.map((w, k) => {
					const wZazn = p.zazn && k >= p.zazn.k0 && k <= p.zazn.k1;
					return (
						<div key={k} style={{width: w, flexShrink: 0, textAlign: 'center', lineHeight: `${KOLNAGL}px`, borderRight: `1px solid ${C.siatka}`, boxSizing: 'border-box', background: wZazn ? C.naglZazn : undefined, color: wZazn ? C.tekst : undefined}}>
							{litera(k)}
						</div>
					);
				})}
			</div>
			{/* wiersze */}
			{Array.from({length: wierszy}).map((_, i) => {
				const w = i + 1;
				const r = p.dane[i] ?? [];
				const wZazn = p.zazn && w >= p.zazn.w0 && w <= p.zazn.w1;
				return (
					<div key={w} style={{height: WIERSZ, display: 'flex', borderBottom: `1px solid ${C.siatka}`, fontSize: 24, boxSizing: 'border-box'}}>
						<div style={{width: NR, flexShrink: 0, background: wZazn ? C.naglZazn : C.naglowek, borderRight: `1px solid ${C.siatka}`, textAlign: 'center', lineHeight: `${WIERSZ - 1}px`, fontSize: 18, color: wZazn ? C.tekst : C.szary, boxSizing: 'border-box'}}>{w}</div>
						{kolumny.map((sw, k) => {
							const v = r[k] ?? '';
							const blad = v.startsWith('#');
							const edytowana = p.edycja && p.edycja.k === k && p.edycja.w === w;
							return (
								<div
									key={k}
									style={{
										position: 'relative',
										width: sw,
										flexShrink: 0,
										lineHeight: `${WIERSZ - 1}px`,
										padding: '0 8px',
										boxSizing: 'border-box',
										borderRight: `1px solid ${C.siatka}`,
										whiteSpace: 'nowrap',
										overflow: edytowana ? 'visible' : 'hidden',
										fontWeight: w === 1 && !p.csv ? 700 : 400,
										textAlign: edytowana ? 'left' : blad ? 'center' : /^\d+$/.test(v) && w > 1 ? 'right' : 'left',
										background: edytowana ? '#fff' : undefined,
										zIndex: edytowana ? 3 : undefined,
									}}
								>
									{edytowana ? (
										<>
											{p.edycja!.tekst}
											<Karetka f={f} />
										</>
									) : (
										v
									)}
									{blad && !edytowana ? <div style={{position: 'absolute', left: 0, top: 0, width: 0, height: 0, borderTop: '11px solid #2f8a3c', borderRight: '11px solid transparent'}} /> : null}
								</div>
							);
						})}
					</div>
				);
			})}
			{/* zaznaczenie */}
			{zr ? <div style={{position: 'absolute', left: zr.x, top: zr.y, width: zr.w, height: zr.h, background: C.zazn}} /> : null}
			{zr ? <div style={{position: 'absolute', left: zr.x - 1, top: zr.y - 1, width: zr.w + 2, height: zr.h + 2, border: '3px solid #1f1f1f', boxSizing: 'border-box'}} /> : null}
			{zr && p.uchwyt !== false ? <div style={{position: 'absolute', left: zr.x + zr.w - 6, top: zr.y + zr.h - 6, width: 11, height: 11, background: '#1f1f1f', border: '2px solid #fff', boxSizing: 'border-box'}} /> : null}
			{/* kopiowany zakres („mrówki”) */}
			{mr ? (
				<svg style={{position: 'absolute', left: mr.x - 3, top: mr.y - 3, overflow: 'visible'}} width={mr.w + 6} height={mr.h + 6}>
					<rect x={1.5} y={1.5} width={mr.w + 3} height={mr.h + 3} fill="none" stroke="#fff" strokeWidth={3} />
					<rect x={1.5} y={1.5} width={mr.w + 3} height={mr.h + 3} fill="none" stroke="#1f1f1f" strokeWidth={3} strokeDasharray="9 7" strokeDashoffset={-f * 1.6} />
				</svg>
			) : null}
			{/* pasek stanu */}
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: STATUS, background: '#f1f1f1', borderTop: `1px solid ${C.ramka}`, display: 'flex', alignItems: 'center', padding: '0 14px', fontSize: 18, color: p.statusMocny ? C.tekst : C.szary, fontWeight: p.statusMocny ? 700 : 400}}>
				{p.status}
				<span style={{marginLeft: 'auto', fontWeight: 400, color: C.szary}}>100%</span>
			</div>
		</div>
	);
};

// ---------- Kursor (jak w MailErp) ----------
const Kursor: React.FC<{x: number; y: number; wcisniety: boolean; klik: number}> = ({x, y, wcisniety, klik}) => {
	const s = wcisniety ? 0.86 : 1;
	const r = 8 + klik * 2;
	return (
		<>
			{klik >= 0 && klik < 12 && <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: '3px solid rgba(0,0,0,0.35)', opacity: 1 - klik / 12, zIndex: 20}} />}
			<svg style={{position: 'absolute', left: x, top: y, transform: `scale(${s})`, transformOrigin: '0 0', zIndex: 21, filter: 'drop-shadow(0 3px 4px rgba(0,0,0,.35))'}} width="34" height="52" viewBox="0 0 34 52">
				<path d="M2 2 L2 42 L11.5 33 L18 48 L24 45.5 L17.5 31 L30 31 Z" fill="#fff" stroke="#000" strokeWidth="2.6" strokeLinejoin="round" />
			</svg>
		</>
	);
};

// ---------- Pasek zadań ----------
const PasekZadan: React.FC<{f: number; pliki: string[]; aktywne: number; zegar: string}> = ({f, pliki, aktywne, zegar}) => (
	<div style={{position: 'absolute', left: 0, top: PASEK_Y, width: 1080, height: 60, background: '#e4e4e4', borderTop: '1px solid #bdbdbd', display: 'flex', alignItems: 'center', padding: '0 10px', gap: 8, fontFamily: SANS, boxSizing: 'border-box', zIndex: 10}}>
		{pliki.map((plik, i) =>
			f >= T.otwarcia[i] ? (
				<div
					key={i}
					style={{
						width: 262,
						height: 46,
						background: aktywne === i ? '#cfd8e0' : '#f4f4f4',
						border: `1px solid ${aktywne === i ? '#9aa8b5' : '#c2c2c2'}`,
						fontSize: 18,
						display: 'flex',
						alignItems: 'center',
						gap: 10,
						padding: '0 12px',
						boxSizing: 'border-box',
						flexShrink: 0,
						opacity: zakres(f, T.otwarcia[i], T.otwarcia[i] + 6),
					}}
				>
					<IkonaArkusza male />
					<span style={{whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{plik}</span>
				</div>
			) : null,
		)}
		<div style={{marginLeft: 'auto', fontSize: 26, color: '#222', padding: '0 8px', whiteSpace: 'nowrap'}}>{zegar}</div>
	</div>
);

// ---------- Kompozycja ----------
export const Zestawienie: React.FC<ZestawienieProps> = (props) => {
	const f = useCurrentFrame();
	const d = domyslne as unknown as Ustawienia;
	const p: Ustawienia = {
		napisy: props.napisy ?? d.napisy,
		pasek: props.pasek ?? d.pasek,
		dzien: props.dzien ?? d.dzien,
		zegar: props.zegar ?? d.zegar,
		eksport: props.eksport ?? d.eksport,
		zamowienia: props.zamowienia ?? d.zamowienia,
		zestawienie: props.zestawienie ?? d.zestawienie,
		formula: props.formula ?? d.formula,
		doWyslania: props.doWyslania ?? d.doWyslania,
		poprawka: props.poprawka ?? d.poprawka,
		gotowy: props.gotowy ?? d.gotowy,
		zapisano: props.zapisano ?? d.zapisano,
	};
	const story = props.format === 'story';
	const eks = p.eksport;
	const zam = p.zamowienia;
	const zes = p.zestawienie;
	const n = Math.min(zam.wiersze.length, eks.wiersze.length, 6); // klientów
	const ostatni = n + 1; // ostatni wiersz arkusza z danymi
	const blad = Math.max(0, p.doWyslania.findIndex((v) => v.startsWith('#')));
	const wBlad = blad + 2;

	// --- Arkusz zamówień ---
	const t1 = zakres(f, T.ciagnij1[0], T.ciagnij1[1], Easing.inOut(Easing.quad));
	const zamZazn: Zakres | undefined = f >= T.ciagnij1[0] ? {k0: 0, w0: 2, k1: t1 > 0.4 ? 1 : 0, w1: 2 + Math.round(t1 * (n - 1))} : undefined;
	const zamMrowki = miedzy(f, T.ctrlC1, T.klikBelki) ? {k0: 0, w0: 2, k1: 1, w1: ostatni} : undefined;

	// --- Eksport ---
	const t2 = zakres(f, T.ciagnij2[0], T.ciagnij2[1], Easing.inOut(Easing.quad));
	const eksZazn: Zakres | undefined = f >= T.ciagnij2[0] ? {k0: 3, w0: 2, k1: 3, w1: 2 + Math.round(t2 * (n - 1))} : undefined;
	const eksMrowki = miedzy(f, T.ctrlC2, T.klikD2) ? {k0: 3, w0: 2, k1: 3, w1: ostatni} : undefined;

	// --- Zestawienie ---
	const zesDane: string[][] = [zes.kolumny];
	for (let i = 0; i <= n; i++) zesDane.push(['', '', '', '']); // +1 wiersz pod tabelą (tu ląduje wklejenie o wiersz za nisko)
	if (f >= T.ctrlV1) {
		for (let i = 0; i < n; i++) {
			zesDane[i + 1][0] = zam.wiersze[i][0];
			zesDane[i + 1][1] = zam.wiersze[i][1];
		}
	}
	if (miedzy(f, T.ctrlV2, T.ctrlZ)) for (let i = 0; i < n; i++) zesDane[i + 2][2] = eks.wiersze[i][3];
	if (f >= T.ctrlV3) for (let i = 0; i < n; i++) zesDane[i + 1][2] = eks.wiersze[i][3];
	if (f >= T.ctrlEnter) zesDane[1][3] = p.doWyslania[0];
	if (f >= T.wypelnij) for (let i = 0; i < n; i++) zesDane[i + 1][3] = p.doWyslania[i];
	if (f >= T.enter) zesDane[wBlad - 1][3] = p.poprawka;

	let zesZazn: Zakres | undefined;
	let zesAkt: {k: number; w: number} | undefined;
	if (f >= T.klikZesA2) zesAkt = {k: 0, w: 2};
	if (f >= T.ctrlV1) zesZazn = {k0: 0, w0: 2, k1: 1, w1: ostatni};
	if (f >= T.klikC3) {
		zesAkt = {k: 2, w: 3};
		zesZazn = undefined;
	}
	if (miedzy(f, T.ctrlV2, T.ctrlZ)) zesZazn = {k0: 2, w0: 3, k1: 2, w1: ostatni + 1};
	if (f >= T.klikC2) {
		zesAkt = {k: 2, w: 2};
		zesZazn = undefined;
	}
	if (f >= T.ctrlV3) zesZazn = {k0: 2, w0: 2, k1: 2, w1: ostatni};
	if (f >= T.klikD2) {
		zesAkt = {k: 3, w: 2};
		zesZazn = undefined;
	}
	const t3 = zakres(f, T.ciagnij3[0], T.ciagnij3[1], Easing.inOut(Easing.quad));
	if (f >= T.ciagnij3[0]) zesZazn = {k0: 3, w0: 2, k1: 3, w1: 2 + Math.round(t3 * (n - 1))};
	if (f >= T.klikBlad) {
		zesAkt = {k: 3, w: wBlad};
		zesZazn = undefined;
	}
	if (f >= T.enter) zesAkt = {k: 3, w: wBlad + 1};
	if (zesAkt && !zesZazn) zesZazn = {k0: zesAkt.k, w0: zesAkt.w, k1: zesAkt.k, w1: zesAkt.w};

	const edycjaD2 = miedzy(f, T.pisz[0], T.ctrlEnter) ? {k: 3, w: 2, tekst: pisz(f, T.pisz[0], T.pisz[1], p.formula)} : undefined;
	const edycjaBlad = miedzy(f, T.wpisz, T.enter) ? {k: 3, w: wBlad, tekst: p.poprawka} : undefined;
	const edycja = edycjaD2 ?? edycjaBlad;

	const formulaW = (w: number) => p.formula.replace('A2', `A${w}`);
	let zesTresc = zes.kolumny[0];
	if (zesAkt) {
		const v = zesDane[zesAkt.w - 1]?.[zesAkt.k] ?? '';
		const recznie = f >= T.enter && zesAkt.w === wBlad;
		zesTresc = zesAkt.k === 3 && v !== '' && !recznie ? formulaW(zesAkt.w) : v;
	}
	if (edycja) zesTresc = edycja.tekst;

	// --- Okna: aktywne i kolejność ---
	const aktywneOkno = f >= T.klikC3 ? 2 : f >= T.klikBelki ? 0 : f >= T.klikZesA2 ? 2 : f >= T.ciagnij1[0] ? 1 : f >= T.otwarcia[2] ? 2 : f >= T.otwarcia[1] ? 1 : 0;
	const eksNaWierzchu = f >= T.klikBelki;

	// --- Kursor ---
	const zamA2 = komorka(O_ZAM, zam.szer, 0, 2);
	const zamB7 = komorka(O_ZAM, zam.szer, 1, ostatni);
	const zesA2 = komorka(O_ZES, zes.szer, 0, 2);
	const eksD2 = komorka(O_EKS, eks.szer, 3, 2);
	const eksD7 = komorka(O_EKS, eks.szer, 3, ostatni);
	const zesC3 = komorka(O_ZES, zes.szer, 2, 3);
	const zesC2 = komorka(O_ZES, zes.szer, 2, 2);
	const zesD2 = komorka(O_ZES, zes.szer, 3, 2);
	const zesD7 = komorka(O_ZES, zes.szer, 3, ostatni);
	const zesBlad = komorka(O_ZES, zes.szer, 3, wBlad);
	type Ruch = {od: number; do: number; x: number; y: number; liniowo?: boolean};
	const ruchy: Ruch[] = [
		{od: T.doZam[0], do: T.doZam[1], x: zamA2.x + 70, y: zamA2.y + 22},
		{od: T.ciagnij1[0], do: T.ciagnij1[1], x: zamB7.x + 90, y: zamB7.y + 24, liniowo: true},
		{od: T.doZesA2[0], do: T.doZesA2[1], x: zesA2.x + 90, y: zesA2.y + 22},
		{od: T.doBelki[0], do: T.doBelki[1], x: O_EKS.x + 420, y: O_EKS.y + 22},
		{od: T.doEksD2[0], do: T.doEksD2[1], x: eksD2.x + 60, y: eksD2.y + 22},
		{od: T.ciagnij2[0], do: T.ciagnij2[1], x: eksD7.x + 64, y: eksD7.y + 24, liniowo: true},
		{od: T.doC3[0], do: T.doC3[1], x: zesC3.x + 80, y: zesC3.y + 22},
		{od: T.doC2[0], do: T.doC2[1], x: zesC2.x + 84, y: zesC2.y + 22},
		{od: T.doD2[0], do: T.doD2[1], x: zesD2.x + 90, y: zesD2.y + 22},
		{od: T.doUchwyt[0], do: T.doUchwyt[1], x: zesD2.x + zesD2.w - 2, y: zesD2.y + zesD2.h - 2},
		{od: T.ciagnij3[0], do: T.ciagnij3[1], x: zesD7.x + zesD7.w - 2, y: zesD7.y + zesD7.h - 2, liniowo: true},
		{od: T.doBlad[0], do: T.doBlad[1], x: zesBlad.x + 140, y: zesBlad.y + 24},
		{od: T.klikBlad + 3, do: T.enter, x: zesBlad.x + 70, y: komorka(O_ZES, zes.szer, 3, ostatni + 1).y + 12}, // odsunięcie, żeby było widać wpis
		{od: T.doZapisz[0], do: T.doZapisz[1], x: O_ZES.x + 64, y: O_ZES.y + 24},
	];
	let kx = 760;
	let ky = 1020;
	for (const r of ruchy) {
		if (f >= r.do) {
			kx = r.x;
			ky = r.y;
			continue;
		}
		if (f > r.od) {
			const t = zakres(f, r.od, r.do, r.liniowo ? Easing.inOut(Easing.quad) : plynnie);
			kx = kx + (r.x - kx) * t;
			ky = ky + (r.y - ky) * t;
		}
		break;
	}
	const ostatniKlik = KLIKI.filter((k) => k <= f).sort((a, b) => b - a)[0];
	const klik = ostatniKlik === undefined ? -1 : f - ostatniKlik;
	const wcisniety = (klik >= 0 && klik < 4) || CIAGNIECIA.some(([a, b]) => miedzy(f, a, b));

	// --- Zegar ---
	let iz = 0;
	ZEGAR_OD.forEach((od, i) => {
		if (f >= od) iz = i;
	});
	const zegar = `${p.dzien} ${p.zegar[Math.min(iz, p.zegar.length - 1)]}`;

	// --- Kamera ---
	let seg = 0;
	while (seg < KAMERA.length - 2 && f >= KAMERA[seg + 1][0]) seg++;
	const [fa, za, xa, ya] = KAMERA[seg];
	const [fb, zb, xb, yb] = KAMERA[seg + 1];
	const tk = zakres(f, fa, fb);
	const zm = za + (zb - za) * tk;
	const fx = xa + (xb - xa) * tk;
	const fy = ya + (yb - ya) * tk;
	const tx = Math.min(0, Math.max(1080 - 1080 * zm, KAMERA_CEL.x - fx * zm));
	const ty = Math.min(0, Math.max(1350 - 1350 * zm, KAMERA_CEL.y - fy * zm));

	const klawisz = KLAWISZE.find((k) => miedzy(f, k.od, k.do));
	const napis = NAPISY_CZAS.findIndex(([a, b]) => miedzy(f, a, b));
	const nc = napis >= 0 ? NAPISY_CZAS[napis] : [0, 0];
	const OY = story ? 200 : 0; // story: ekran 1080×1350 między strefami interfejsu (150 u góry, 170 u dołu)

	return (
		<AbsoluteFill style={{background: story ? '#0f0f10' : C.pulpit2, fontFamily: FONT}}>
			<div style={{position: 'absolute', left: 0, top: OY, width: 1080, height: 1350, overflow: 'hidden', background: C.pulpit2}}>
				<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1350, transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) scale(${zm})`, background: `linear-gradient(160deg, ${C.pulpit1}, ${C.pulpit2})`}}>
					<OknoArkusza
						o={O_EKS}
						plik={eks.plik}
						szer={eks.szer}
						dane={[eks.kolumny, ...eks.wiersze]}
						f={f}
						aktywne={aktywneOkno === 0}
						wej={zakres(f, T.otwarcia[0], T.otwarcia[0] + 9, Easing.out(Easing.cubic))}
						z={eksNaWierzchu ? 3 : 1}
						adres={eksZazn ? 'D2' : 'A1'}
						tresc={eksZazn ? eks.wiersze[0][3] : eks.kolumny[0]}
						zazn={eksZazn}
						mrowki={eksMrowki}
						status={eksMrowki ? SCHOWEK : p.gotowy}
						csv
					/>
					<OknoArkusza
						o={O_ZAM}
						plik={zam.plik}
						szer={zam.szer}
						dane={[zam.kolumny, ...zam.wiersze]}
						f={f}
						aktywne={aktywneOkno === 1}
						wej={zakres(f, T.otwarcia[1], T.otwarcia[1] + 9, Easing.out(Easing.cubic))}
						z={2}
						adres={zamZazn ? 'A2' : 'A1'}
						tresc={zamZazn ? zam.wiersze[0][0] : zam.kolumny[0]}
						zazn={zamZazn}
						mrowki={zamMrowki}
						status={zamMrowki ? SCHOWEK : p.gotowy}
					/>
					<OknoArkusza
						o={O_ZES}
						plik={zes.plik}
						szer={zes.szer}
						dane={zesDane}
						f={f}
						aktywne={aktywneOkno === 2}
						wej={zakres(f, T.otwarcia[2], T.otwarcia[2] + 9, Easing.out(Easing.cubic))}
						z={4}
						adres={zesAkt ? `${litera(zesAkt.k)}${zesAkt.w}` : 'A1'}
						tresc={zesTresc}
						zazn={zesZazn}
						edycja={edycja}
						uchwyt={!edycja}
						status={f >= T.zapis ? p.zapisano : p.gotowy}
						statusMocny={f >= T.zapis}
						zapis
						wcisnietyZapis={miedzy(f, T.klikZapisz - 1, T.klikZapisz + 6)}
					/>
					<PasekZadan f={f} pliki={[eks.plik, zam.plik, zes.plik]} aktywne={aktywneOkno} zegar={zegar} />
					<Kursor x={kx} y={ky} wcisniety={wcisniety} klik={klik} />
				</div>
				{klawisz && (
					<div
						style={{
							position: 'absolute',
							right: 36,
							top: 1176,
							padding: '12px 24px',
							borderRadius: 12,
							background: 'rgba(20,20,20,0.78)',
							color: '#fff',
							fontWeight: 600,
							fontSize: 32,
							whiteSpace: 'pre',
							zIndex: 30,
							opacity: Math.min(zakres(f, klawisz.od, klawisz.od + 3), 1 - zakres(f, klawisz.do - 3, klawisz.do)),
						}}
					>
						{klawisz.tekst}
					</div>
				)}
			</div>

			{napis >= 0 && p.napisy[napis] && (
				<div style={{position: 'absolute', left: 0, right: 0, top: OY + 26, display: 'flex', justifyContent: 'center'}}>
					<div
						style={{
							background: '#fff',
							color: '#111',
							fontWeight: 800,
							fontSize: 46,
							padding: '16px 30px',
							borderRadius: 18,
							boxShadow: '0 4px 18px rgba(0,0,0,.25)',
							opacity: Math.min(zakres(f, nc[0], nc[0] + 8), nc[1] >= KLATKI_ZESTAWIENIE ? 1 : 1 - zakres(f, nc[1] - 6, nc[1])),
							transform: `scale(${0.94 + 0.06 * zakres(f, nc[0], nc[0] + 8, Easing.out(Easing.cubic))})`,
						}}
					>
						{p.napisy[napis]}
					</div>
				</div>
			)}

			{f >= PASEK_OD && p.pasek && (
				<div style={{position: 'absolute', left: 0, right: 0, top: story ? OY + 1350 + 44 : 1150, display: 'flex', justifyContent: 'center'}}>
					<div
						style={{
							background: C.marka,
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
