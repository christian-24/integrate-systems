import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {FONT} from './fonty';
import domyslne from '../oferta-caly-system/animacja.json';

// „Cena jak za cały system, a chodzi o jeden moduł”: firma zapytała o jedną integrację, a dostała ofertę wdrożenia
// całego systemu. Mail z załącznikiem, zwykła przeglądarka PDF, szybkie przewijanie 14 stron i zaznaczenie
// jednej linijki na ostatniej stronie. Bez nazw firm, bez logo, bez kwot. Teksty w oferta-caly-system/animacja.json.

export const KLATKI_OFERTA = 450; // 15 s przy 30 kl./s

type Wiersz = {od: string; temat: string; godz: string};
type Poczta = {
	okno: string;
	nadawca: string;
	do: string;
	temat: string;
	godz: string;
	zalacznik: string;
	linie: string[];
	cytatNaglowek: string;
	cytat: string[];
	inne: Wiersz[];
};
type Pdf = {
	okno: string;
	naglowek: string;
	tytul: string[];
	spis: string;
	rozdzialy: string[];
	zdania: string[];
	podrozdzial: string;
	lista: string[];
	cel: number;
	strona: string;
	z: string;
};
export type OfertaProps = {
	format: 'post' | 'story';
	napisy?: string[];
	pasek?: string;
	zegar?: string;
	poczta?: Partial<Poczta>;
	pdf?: Partial<Pdf>;
};

// ---------- Oś czasu (klatki) ----------
const T = {
	doCytatu: [14, 40],
	doZal: [58, 78],
	klik1: 82,
	klik2: 87,
	pdf: 92,
	doSuwaka: [138, 162],
	chwyt: 165,
	scroll: [168, 286],
	puszcz: 288,
	doLinii: [292, 314],
	wcisnij: 318,
	zazn: [320, 350],
};
const NAPISY_CZAS: [number, number][] = [
	[6, 96],
	[104, 290],
	[298, KLATKI_OFERTA],
];
const PASEK_OD = 384;

// ---------- Wygląd ----------
const SANS = 'Arial, Helvetica, sans-serif';
const C = {
	pulpit1: '#5d7285',
	pulpit2: '#3f5262',
	ramka: '#c9c9c9',
	tekst: '#202020',
	szary: '#6a6a6a',
	pasek: '#f1f1f1',
	wybrany: '#d6e4f7',
	niebieski: '#3d7bd9',
	tloPdf: '#8e9196',
	belka: '#d3d6da',
	marka: '#d93425',
	zakreslacz: 'rgba(255, 214, 0, 0.62)',
};
const TYT = 50; // pasek tytułu okna
const PASEK_ZAD = 64; // pasek zadań

// Przeglądarka PDF (współrzędne względem okna)
const CT = 114; // początek treści pod paskiem narzędzi
const MINI = 184; // panel miniatur
const SUW = 22; // pasek przewijania
const STR_W = 740;
const STR_H = 1046;
const ODST = 24;
const MARG = 20;
const LISTA_Y = 728; // pierwsza pozycja listy na ostatniej stronie
const LISTA_KROK = 40;
const LISTA_FONT = '18px Arial';

const uklad = (story: boolean) => {
	const H = story ? 1920 : 1350;
	const gora = story ? 300 : 150;
	const dol = H - PASEK_ZAD - (story ? 146 : 12);
	return {H, okno: {x: 20, y: gora, w: 1040, h: dol - gora}, napisY: story ? 172 : 30, pasekDol: story ? 210 : 90};
};

// ---------- Pomocnicze ----------
const plynnie = Easing.inOut(Easing.cubic);
const zakres = (f: number, a: number, b: number, e = plynnie) =>
	interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const miedzy = (f: number, a: number, b: number) => f >= a && f < b;
const losowa = (s: number) => ((((Math.sin(s * 12.9898) * 43758.5453) % 1) + 1) % 1);

let plotno: CanvasRenderingContext2D | null = null;
const szerokosc = (tekst: string, font: string) => {
	if (!plotno) plotno = document.createElement('canvas').getContext('2d');
	if (!plotno) return tekst.length * 9;
	plotno.font = font;
	return plotno.measureText(tekst).width;
};

// ---------- Kursor ----------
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
				<svg style={{position: 'absolute', left: x, top: y, transform: `scale(${s})`, transformOrigin: '0 0', filter: 'drop-shadow(0 3px 4px rgba(0,0,0,.35))'}} width="34" height="52" viewBox="0 0 34 52">
					<path d="M2 2 L2 42 L11.5 33 L18 48 L24 45.5 L17.5 31 L30 31 Z" fill="#fff" stroke="#000" strokeWidth="2.6" strokeLinejoin="round" />
				</svg>
			)}
		</>
	);
};

// ---------- Ikony ----------
const IkonaPoczty: React.FC = () => (
	<svg width={28} height={22} viewBox="0 0 28 22">
		<rect x="1.5" y="1.5" width="25" height="19" rx="2" fill="#fff" stroke="#5f7383" strokeWidth="2" />
		<path d="M2 3 L14 12 L26 3" fill="none" stroke="#5f7383" strokeWidth="2" />
	</svg>
);
const IkonaPdf: React.FC<{s?: number}> = ({s = 1}) => (
	<svg width={24 * s} height={30 * s} viewBox="0 0 24 30">
		<path d="M2 1 H16 L23 8 V29 H2 Z" fill="#fff" stroke="#b8322a" strokeWidth="2" strokeLinejoin="round" />
		<path d="M16 1 V8 H23" fill="none" stroke="#b8322a" strokeWidth="2" strokeLinejoin="round" />
		<rect x="0" y="15" width="18" height="9" rx="1.5" fill="#c8362b" />
		<text x="9" y="22.3" textAnchor="middle" fontSize="7.2" fontWeight="700" fill="#fff" fontFamily={SANS}>
			PDF
		</text>
	</svg>
);

// ---------- Okno ----------
const Okno: React.FC<{x: number; y: number; w: number; h: number; tytul: string; ikona: React.ReactNode; aktywne: boolean; styl?: React.CSSProperties; children?: React.ReactNode}> = ({
	x,
	y,
	w,
	h,
	tytul,
	ikona,
	aktywne,
	styl,
	children,
}) => (
	<div
		style={{
			position: 'absolute',
			left: x,
			top: y,
			width: w,
			height: h,
			background: '#fff',
			border: `1px solid ${aktywne ? '#8a8a8a' : C.ramka}`,
			boxShadow: aktywne ? '0 18px 48px rgba(0,0,0,.45)' : '0 10px 30px rgba(0,0,0,.3)',
			overflow: 'hidden',
			fontFamily: SANS,
			color: C.tekst,
			...styl,
		}}
	>
		<div style={{height: TYT, background: aktywne ? '#f7f7f7' : '#ececec', display: 'flex', alignItems: 'center', padding: '0 16px', gap: 14, borderBottom: `1px solid ${C.ramka}`, boxSizing: 'border-box'}}>
			{ikona}
			<div style={{flex: 1, fontSize: 21, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', color: aktywne ? C.tekst : C.szary}}>{tytul}</div>
			<div style={{fontSize: 20, color: C.szary, letterSpacing: 10}}>–▢✕</div>
		</div>
		{children}
	</div>
);

const Przycisk: React.FC<{tekst: string}> = ({tekst}) => <div style={{padding: '8px 16px', fontSize: 20, color: '#333', whiteSpace: 'nowrap'}}>{tekst}</div>;
const Kreska: React.FC = () => <div style={{width: 1, height: 30, background: '#c4c4c4', margin: '0 6px'}} />;

// ---------- Poczta ----------
const ZAL = {x: 30, y: 476, w: 410, h: 66}; // załącznik w oknie poczty
const CYTAT_Y = 778;

const OknoPoczty: React.FC<{o: {x: number; y: number; w: number; h: number}; p: Poczta; aktywne: boolean; zalWybrany: boolean}> = ({o, p, aktywne, zalWybrany}) => {
	const wiersze: Wiersz[] = [{od: p.nadawca, temat: p.temat, godz: p.godz}, ...p.inne].slice(0, 4);
	const kol = [250, 560, 228];
	return (
		<Okno x={o.x} y={o.y} w={o.w} h={o.h} tytul={p.okno} ikona={<IkonaPoczty />} aktywne={aktywne}>
			<div style={{position: 'absolute', left: 0, top: TYT, width: o.w, height: 60, background: C.pasek, borderBottom: `1px solid ${C.ramka}`, display: 'flex', alignItems: 'center', padding: '0 10px', boxSizing: 'border-box'}}>
				{['Nowa wiadomość', 'Odpowiedz', 'Przekaż', 'Usuń'].map((b, i) => (
					<React.Fragment key={b}>
						{i > 0 && <Kreska />}
						<Przycisk tekst={b} />
					</React.Fragment>
				))}
			</div>
			{/* lista wiadomości */}
			<div style={{position: 'absolute', left: 0, top: 110, width: o.w, height: 218, borderBottom: `2px solid ${C.ramka}`}}>
				<div style={{display: 'flex', height: 36, background: '#fafafa', borderBottom: `1px solid ${C.ramka}`, fontSize: 18, color: C.szary, lineHeight: '36px'}}>
					{['Od', 'Temat', 'Odebrano'].map((n, i) => (
						<div key={n} style={{width: kol[i], padding: '0 16px', boxSizing: 'border-box', borderRight: i < 2 ? `1px solid ${C.ramka}` : 'none'}}>
							{n}
						</div>
					))}
				</div>
				{wiersze.map((w, i) => (
					<div key={i} style={{display: 'flex', height: 45, lineHeight: '45px', fontSize: 21, background: i === 0 ? C.wybrany : 'transparent', fontWeight: i === 0 ? 700 : 400, borderBottom: '1px solid #eee'}}>
						{[w.od, w.temat, w.godz].map((t, k) => (
							<div key={k} style={{width: kol[k], padding: '0 16px', boxSizing: 'border-box', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
								{t}
							</div>
						))}
					</div>
				))}
			</div>
			{/* podgląd */}
			<div style={{position: 'absolute', left: 30, top: 350, fontSize: 32, fontWeight: 700, whiteSpace: 'nowrap'}}>{p.temat}</div>
			<div style={{position: 'absolute', left: 30, top: 402, fontSize: 21, lineHeight: '32px', color: '#333'}}>
				<div>
					<span style={{color: C.szary}}>Od: </span>
					{p.nadawca}
				</div>
				<div>
					<span style={{color: C.szary}}>Do: </span>
					{p.do}
				</div>
			</div>
			<div
				style={{
					position: 'absolute',
					left: ZAL.x,
					top: ZAL.y,
					width: ZAL.w,
					height: ZAL.h,
					borderRadius: 6,
					border: `1px solid ${zalWybrany ? '#7aa3e0' : C.ramka}`,
					background: zalWybrany ? '#e3edfb' : '#f7f7f7',
					display: 'flex',
					alignItems: 'center',
					gap: 14,
					padding: '0 16px',
					boxSizing: 'border-box',
				}}
			>
				<IkonaPdf s={1.25} />
				<div style={{fontSize: 22, whiteSpace: 'nowrap'}}>{p.zalacznik}</div>
			</div>
			<div style={{position: 'absolute', left: 30, top: 572, fontSize: 23, lineHeight: '38px'}}>
				{p.linie.map((l, i) => (
					<div key={i} style={{height: 38}}>
						{l}
					</div>
				))}
			</div>
			<div style={{position: 'absolute', left: 30, top: CYTAT_Y, borderLeft: '4px solid #9db7d9', paddingLeft: 18, color: '#555'}}>
				<div style={{fontSize: 18, fontWeight: 700, color: C.szary, marginBottom: 8}}>{p.cytatNaglowek}</div>
				{p.cytat.map((l, i) => (
					<div key={i} style={{fontSize: 23, lineHeight: '36px', whiteSpace: 'nowrap'}}>
						{l}
					</div>
				))}
			</div>
		</Okno>
	);
};

// ---------- Strony PDF ----------
const stronaTop = (n: number) => MARG + (n - 1) * (STR_H + ODST);

const Akapity: React.FC<{n: number; od: number; doY: number; zdania: string[]}> = ({n, od, doY, zdania}) => {
	const el: React.ReactNode[] = [];
	let y = od;
	let k = 0;
	let pod = 1;
	while (y < doY - 60) {
		if (k % 3 === 0) {
			el.push(
				<div key={`h${k}`} style={{position: 'absolute', left: 64, top: y, fontSize: 19, fontWeight: 700, color: '#222'}}>
					{`${n - 1}.${pod}`}
				</div>,
			);
			el.push(<div key={`hb${k}`} style={{position: 'absolute', left: 110, top: y + 5, width: 150 + losowa(n * 31 + k) * 200, height: 13, borderRadius: 3, background: '#9ca2a8'}} />);
			pod++;
			y += 40;
		}
		el.push(
			<div key={`z${k}`} style={{position: 'absolute', left: 64, top: y, fontSize: 18, color: '#333', whiteSpace: 'nowrap'}}>
				{zdania[(n * 3 + k) % zdania.length]}
			</div>,
		);
		y += 30;
		const linii = 2 + Math.floor(losowa(n * 17 + k) * 3);
		for (let i = 0; i < linii && y < doY - 20; i++) {
			const ost = i === linii - 1;
			const w = 612 * (ost ? 0.35 + 0.35 * losowa(n * 7 + k * 3 + i) : 0.86 + 0.14 * losowa(n * 13 + k * 5 + i));
			el.push(<div key={`b${k}-${i}`} style={{position: 'absolute', left: 64, top: y + 9, width: w, height: 11, borderRadius: 3, background: C.belka}} />);
			y += 30;
		}
		y += 20;
		k++;
	}
	return <>{el}</>;
};

const Strona: React.FC<{n: number; pdf: Pdf; liczba: number; zakreslenie: number}> = ({n, pdf, liczba, zakreslenie}) => {
	const ostatnia = n === liczba;
	return (
		<div style={{position: 'absolute', left: 0, top: 0, width: STR_W, height: STR_H, background: '#fff', boxShadow: '0 2px 8px rgba(0,0,0,.35)', fontFamily: SANS, color: C.tekst}}>
			<div style={{position: 'absolute', left: 64, top: 30, fontSize: 14, color: '#8a8a8a'}}>{pdf.naglowek}</div>
			<div style={{position: 'absolute', left: 64, right: 64, top: 56, height: 1, background: '#dcdcdc'}} />
			{n === 1 ? (
				<>
					<div style={{position: 'absolute', left: 64, top: 110, fontSize: 24, color: C.szary}}>{pdf.tytul[0]}</div>
					<div style={{position: 'absolute', left: 64, top: 146, fontSize: 36, fontWeight: 700, whiteSpace: 'nowrap'}}>{pdf.tytul[1]}</div>
					<div style={{position: 'absolute', left: 64, right: 64, top: 222, height: 2, background: '#333'}} />
					<div style={{position: 'absolute', left: 64, top: 262, fontSize: 26, fontWeight: 700}}>{pdf.spis}</div>
					{pdf.rozdzialy.map((r, i) => (
						<div key={i} style={{position: 'absolute', left: 64, right: 64, top: 318 + i * 44, height: 32, display: 'flex', alignItems: 'flex-end', fontSize: 21, gap: 8}}>
							<span style={{whiteSpace: 'nowrap'}}>{`${i + 1}. ${r}`}</span>
							<span style={{flex: 1, borderBottom: '2px dotted #9a9a9a', marginBottom: 6}} />
							<span>{i + 2}</span>
						</div>
					))}
				</>
			) : (
				<>
					<div style={{position: 'absolute', left: 64, top: 92, fontSize: 28, fontWeight: 700, whiteSpace: 'nowrap'}}>{`${n - 1}. ${pdf.rozdzialy[n - 2] ?? ''}`}</div>
					<Akapity n={n} od={160} doY={ostatnia ? 640 : 960} zdania={pdf.zdania} />
					{ostatnia && (
						<>
							<div style={{position: 'absolute', left: 64, top: 676, fontSize: 19, fontWeight: 700}}>{pdf.podrozdzial}</div>
							{pdf.lista.map((l, i) => {
								const y = LISTA_Y + i * LISTA_KROK;
								const cel = i === pdf.cel;
								return (
									<React.Fragment key={i}>
										{cel && zakreslenie > 0 && <div style={{position: 'absolute', left: 90, top: y - 3, width: zakreslenie, height: 28, background: C.zakreslacz, mixBlendMode: 'multiply'}} />}
										<div style={{position: 'absolute', left: 68, top: y, fontSize: 18, color: '#333'}}>•</div>
										<div style={{position: 'absolute', left: 92, top: y, font: LISTA_FONT, lineHeight: '22px', color: '#333', whiteSpace: 'nowrap'}}>{l}</div>
									</React.Fragment>
								);
							})}
							<div style={{position: 'absolute', left: 64, top: LISTA_Y + pdf.lista.length * LISTA_KROK + 30, width: 590, height: 11, borderRadius: 3, background: C.belka}} />
							<div style={{position: 'absolute', left: 64, top: LISTA_Y + pdf.lista.length * LISTA_KROK + 60, width: 300, height: 11, borderRadius: 3, background: C.belka}} />
						</>
					)}
				</>
			)}
			<div style={{position: 'absolute', left: 0, right: 0, top: STR_H - 50, textAlign: 'center', fontSize: 15, color: '#8a8a8a'}}>{`${pdf.strona} ${n} ${pdf.z} ${liczba}`}</div>
		</div>
	);
};

const Miniatura: React.FC<{n: number; biezaca: boolean}> = ({n, biezaca}) => (
	<div style={{position: 'absolute', left: 0, top: 0, width: 112, height: 158}}>
		<div style={{position: 'absolute', inset: 0, background: '#fff', outline: biezaca ? `4px solid ${C.niebieski}` : '1px solid #bdbdbd', outlineOffset: biezaca ? 3 : 0}}>
			<div style={{position: 'absolute', left: 10, top: n === 1 ? 24 : 14, width: n === 1 ? 74 : 60, height: n === 1 ? 7 : 5, background: '#666'}} />
			{Array.from({length: n === 1 ? 10 : 14}).map((_, i) => (
				<div key={i} style={{position: 'absolute', left: 10, top: (n === 1 ? 46 : 28) + i * 8.4, width: 92 * (i % 4 === 3 ? 0.5 : 0.8 + 0.2 * losowa(n * 9 + i)), height: 3, background: '#cfd2d6'}} />
			))}
		</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 166, textAlign: 'center', fontSize: 18, color: biezaca ? C.niebieski : '#444', fontWeight: biezaca ? 700 : 400}}>{n}</div>
	</div>
);

// ---------- Kompozycja ----------
export const Oferta: React.FC<OfertaProps> = (props) => {
	const f = useCurrentFrame();
	const d = domyslne as unknown as {napisy: string[]; pasek: string; zegar: string; poczta: Poczta; pdf: Pdf};
	const p = {
		napisy: props.napisy ?? d.napisy,
		pasek: props.pasek ?? d.pasek,
		zegar: props.zegar ?? d.zegar,
		poczta: {...d.poczta, ...props.poczta} as Poczta,
		pdf: {...d.pdf, ...props.pdf} as Pdf,
	};
	const story = props.format === 'story';
	const {H, okno: o, napisY, pasekDol} = uklad(story);
	const liczba = p.pdf.rozdzialy.length + 1;

	// Przewijanie dokumentu
	const docW = o.w - MINI - SUW;
	const viewH = o.h - CT;
	const docH = MARG + liczba * (STR_H + ODST);
	const scrollMax = docH - viewH;
	const scroll = scrollMax * zakres(f, T.scroll[0], T.scroll[1], Easing.inOut(Easing.quad));
	const biezaca = Math.max(1, Math.min(liczba, Math.floor((scroll + viewH / 2 - MARG) / (STR_H + ODST)) + 1));
	const kciukH = Math.max(56, (viewH * viewH) / docH);
	const kciukY = (scroll / scrollMax) * (viewH - kciukH);
	const miniH = 20 + liczba * 214;
	const miniScroll = Math.max(0, miniH - viewH) * (scroll / scrollMax);
	const stronaX = (docW - STR_W) / 2;

	// Linijka do zaznaczenia (współrzędne sceny, przy dokumencie przewiniętym do końca)
	const celTekst = p.pdf.lista[p.pdf.cel] ?? '';
	const celW = szerokosc(celTekst, LISTA_FONT);
	const celX0 = o.x + MINI + stronaX + 92;
	const celY = o.y + CT + stronaTop(liczba) + LISTA_Y + p.pdf.cel * LISTA_KROK + 11 - scrollMax;

	// Kursor
	const suwakX = o.x + o.w - SUW / 2 - 4;
	let kx = 760;
	let ky = o.y + 700;
	let kTekst = false;
	const ruch = (od: number, dok: number, x: number, y: number, tekst = false, e = plynnie) => {
		if (f >= dok) {
			kx = x;
			ky = y;
			kTekst = tekst;
		} else if (f > od) {
			const t = zakres(f, od, dok, e);
			kx += (x - kx) * t;
			ky += (y - ky) * t;
			if (t > 0.85) kTekst = tekst;
		}
	};
	const cytatX = o.x + 30 + 22 + szerokosc(p.poczta.cytat[2] ?? '', '23px Arial') + 16;
	ruch(T.doCytatu[0], T.doCytatu[1], cytatX, o.y + CYTAT_Y + 30 + 2 * 36 + 8);
	ruch(T.doZal[0], T.doZal[1], o.x + ZAL.x + ZAL.w - 48, o.y + ZAL.y + ZAL.h / 2 - 8);
	ruch(T.doSuwaka[0], T.doSuwaka[1], suwakX, o.y + CT + kciukH / 2);
	if (f >= T.scroll[0]) {
		kx = suwakX;
		ky = o.y + CT + kciukY + kciukH / 2;
	}
	ruch(T.doLinii[0], T.doLinii[1], celX0 - 2, celY, true);
	ruch(T.zazn[0], T.zazn[1], celX0 + celW + 4, celY, true, Easing.inOut(Easing.quad));
	const zakreslenie = f >= T.zazn[0] ? Math.max(0, kx - celX0 + 2) : 0;

	const KLIKI = [T.klik1, T.klik2, T.chwyt, T.wcisnij];
	const ostatniKlik = KLIKI.filter((k) => k <= f).sort((a, b) => b - a)[0];
	const klik = ostatniKlik === undefined ? -1 : f - ostatniKlik;
	const wcisniety = (klik >= 0 && klik < 4) || miedzy(f, T.chwyt, T.puszcz) || miedzy(f, T.wcisnij, T.zazn[1] + 2);

	// Kamera: [klatka, zoom, x, y punktu sceny, który trafia w środek]
	const srodek: [number, number] = [540, H / 2];
	const spisY = o.y + CT + MARG + 600;
	const KAMERA: [number, number, number, number][] = [
		[0, 1, ...srodek],
		[14, 1, ...srodek],
		[40, 1.3, 420, o.y + CYTAT_Y + 90],
		[60, 1.3, 420, o.y + CYTAT_Y + 90],
		[80, 1.14, 320, o.y + ZAL.y + 40],
		[94, 1.14, 320, o.y + ZAL.y + 40],
		[110, 1, ...srodek],
		[114, 1, ...srodek],
		[134, 1.24, o.x + MINI + stronaX + STR_W / 2, spisY],
		[150, 1.24, o.x + MINI + stronaX + STR_W / 2, spisY],
		[172, 1, ...srodek],
		[288, 1, ...srodek],
		[318, 1.62, celX0 + celW / 2, celY],
		[KLATKI_OFERTA, 1.68, celX0 + celW / 2, celY],
	];
	let seg = 0;
	while (seg < KAMERA.length - 2 && f >= KAMERA[seg + 1][0]) seg++;
	const [fa, za, xa, ya] = KAMERA[seg];
	const [fb, zb, xb, yb] = KAMERA[seg + 1];
	const tk = zakres(f, fa, fb);
	const z = za + (zb - za) * tk;
	const fx = xa + (xb - xa) * tk;
	const fy = ya + (yb - ya) * tk;
	const tx = Math.min(0, Math.max(1080 - 1080 * z, 540 - fx * z));
	const ty = Math.min(0, Math.max(H - H * z, H * 0.52 - fy * z));

	const pdfWej = zakres(f, T.pdf, T.pdf + 7, Easing.out(Easing.cubic));
	const napis = NAPISY_CZAS.findIndex(([a, b]) => miedzy(f, a, b));
	const nc = napis >= 0 ? NAPISY_CZAS[napis] : [0, 0];

	const pulpit = (
		<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: H, background: `linear-gradient(160deg, ${C.pulpit1}, ${C.pulpit2})`}}>
			<OknoPoczty o={o} p={p.poczta} aktywne={f < T.pdf} zalWybrany={f >= T.klik1} />

			{f >= T.pdf && (
				<Okno x={o.x} y={o.y} w={o.w} h={o.h} tytul={p.pdf.okno} ikona={<IkonaPdf />} aktywne styl={{opacity: pdfWej, transform: `scale(${0.97 + 0.03 * pdfWej})`}}>
					{/* pasek narzędzi */}
					<div style={{position: 'absolute', left: 0, top: TYT, width: o.w, height: CT - TYT, background: C.pasek, borderBottom: `1px solid ${C.ramka}`, display: 'flex', alignItems: 'center', padding: '0 18px', gap: 12, boxSizing: 'border-box', fontSize: 22, color: '#333'}}>
						<svg width={30} height={26} viewBox="0 0 30 26">
							<rect x="1.5" y="1.5" width="27" height="23" rx="2" fill="none" stroke="#555" strokeWidth="2" />
							<path d="M10 2 V24" stroke="#555" strokeWidth="2" />
						</svg>
						<Kreska />
						<span>{p.pdf.strona}</span>
						<div style={{width: 64, height: 40, border: '1px solid #b5b5b5', background: '#fff', borderRadius: 4, textAlign: 'center', lineHeight: '40px', fontWeight: 700}}>{biezaca}</div>
						<span>{`${p.pdf.z} ${liczba}`}</span>
						<Kreska />
						<svg width={30} height={30} viewBox="0 0 30 30">
							<circle cx="12" cy="12" r="9" fill="none" stroke="#555" strokeWidth="2.4" />
							<path d="M19 19 L27 27 M7.5 12 H16.5" stroke="#555" strokeWidth="2.4" strokeLinecap="round" />
						</svg>
						<svg width={30} height={30} viewBox="0 0 30 30">
							<circle cx="12" cy="12" r="9" fill="none" stroke="#555" strokeWidth="2.4" />
							<path d="M19 19 L27 27 M7.5 12 H16.5 M12 7.5 V16.5" stroke="#555" strokeWidth="2.4" strokeLinecap="round" />
						</svg>
						<Kreska />
						{/* zakreślacz */}
						<div style={{width: 46, height: 42, borderRadius: 6, background: f >= T.doLinii[0] ? '#dfe8f6' : 'transparent', border: f >= T.doLinii[0] ? '1px solid #9db7d9' : '1px solid transparent', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
							<svg width={28} height={28} viewBox="0 0 28 28">
								<path d="M7 17 L17 5 L23 10 L13 22 Z" fill="#fff" stroke="#555" strokeWidth="2" strokeLinejoin="round" />
								<path d="M7 17 L5 23 L13 22" fill="none" stroke="#555" strokeWidth="2" strokeLinejoin="round" />
								<rect x="2" y="24" width="24" height="3" fill="#f2c500" />
							</svg>
						</div>
						<div style={{flex: 1}} />
						<svg width={30} height={28} viewBox="0 0 30 28">
							<rect x="7" y="2" width="16" height="8" fill="none" stroke="#555" strokeWidth="2" />
							<rect x="2" y="10" width="26" height="11" rx="2" fill="none" stroke="#555" strokeWidth="2" />
							<rect x="8" y="17" width="14" height="9" fill="#fff" stroke="#555" strokeWidth="2" />
						</svg>
					</div>
					{/* miniatury */}
					<div style={{position: 'absolute', left: 0, top: CT, width: MINI, height: viewH, background: '#e8e8e8', borderRight: `1px solid ${C.ramka}`, overflow: 'hidden'}}>
						{Array.from({length: liczba}).map((_, i) => {
							const y = 22 + i * 214 - miniScroll;
							if (y < -220 || y > viewH + 10) return null;
							return (
								<div key={i} style={{position: 'absolute', left: (MINI - 112) / 2, top: y}}>
									<Miniatura n={i + 1} biezaca={i + 1 === biezaca} />
								</div>
							);
						})}
					</div>
					{/* dokument */}
					<div style={{position: 'absolute', left: MINI, top: CT, width: docW, height: viewH, background: C.tloPdf, overflow: 'hidden'}}>
						{Array.from({length: liczba}).map((_, i) => {
							const y = stronaTop(i + 1) - scroll;
							if (y < -STR_H - 20 || y > viewH + 20) return null;
							return (
								<div key={i} style={{position: 'absolute', left: stronaX, top: y, width: STR_W, height: STR_H}}>
									<Strona n={i + 1} pdf={p.pdf} liczba={liczba} zakreslenie={i + 1 === liczba ? zakreslenie : 0} />
								</div>
							);
						})}
					</div>
					{/* pasek przewijania */}
					<div style={{position: 'absolute', left: o.w - SUW - 2, top: CT, width: SUW, height: viewH, background: '#f0f0f0', borderLeft: `1px solid ${C.ramka}`}}>
						<div style={{position: 'absolute', left: 4, top: kciukY + 2, width: SUW - 8, height: kciukH - 4, borderRadius: 7, background: miedzy(f, T.chwyt, T.puszcz) ? '#6f6f6f' : '#a8a8a8'}} />
					</div>
				</Okno>
			)}

			{/* pasek zadań */}
			<div style={{position: 'absolute', left: 0, right: 0, top: H - PASEK_ZAD, height: PASEK_ZAD, background: '#e4e4e4', borderTop: '1px solid #bdbdbd', display: 'flex', alignItems: 'center', padding: '0 14px', gap: 8, fontFamily: SANS}}>
				{[
					{t: 'Poczta', ik: <IkonaPoczty />, akt: f < T.pdf, od: 0},
					{t: p.poczta.zalacznik, ik: <IkonaPdf s={0.8} />, akt: f >= T.pdf, od: T.pdf},
				].map((b) =>
					f >= b.od ? (
						<div key={b.t} style={{width: 290, height: 46, background: b.akt ? '#cfd8e0' : '#f4f4f4', border: '1px solid #c2c2c2', fontSize: 19, display: 'flex', alignItems: 'center', gap: 10, padding: '0 12px', whiteSpace: 'nowrap', overflow: 'hidden', boxSizing: 'border-box'}}>
							{b.ik}
							<span style={{overflow: 'hidden', textOverflow: 'ellipsis'}}>{b.t}</span>
						</div>
					) : null,
				)}
				<div style={{marginLeft: 'auto', fontSize: 22, color: '#333'}}>{p.zegar}</div>
			</div>
		</div>
	);

	return (
		<AbsoluteFill style={{background: C.pulpit2, fontFamily: FONT}}>
			<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: H, transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) scale(${z})`}}>
				{pulpit}
				<Kursor x={kx} y={ky} tekst={kTekst} wcisniety={wcisniety} klik={klik} />
			</div>

			{napis >= 0 && p.napisy[napis] && (
				<div style={{position: 'absolute', left: 0, right: 0, top: napisY, display: 'flex', justifyContent: 'center'}}>
					<div
						style={{
							background: '#fff',
							color: '#111',
							fontFamily: FONT,
							fontWeight: 800,
							fontSize: 46,
							letterSpacing: '-0.02em',
							lineHeight: 1.15,
							padding: '16px 30px',
							borderRadius: 20,
							maxWidth: 980,
							textAlign: 'center',
							boxShadow: '0 6px 24px rgba(0,0,0,.28)',
							opacity: Math.min(zakres(f, nc[0], nc[0] + 8), nc[1] >= KLATKI_OFERTA ? 1 : 1 - zakres(f, nc[1] - 6, nc[1])),
							transform: `scale(${0.94 + 0.06 * zakres(f, nc[0], nc[0] + 8, Easing.out(Easing.cubic))})`,
						}}
					>
						{p.napisy[napis]}
					</div>
				</div>
			)}

			{f >= PASEK_OD && p.pasek && (
				<div style={{position: 'absolute', left: 0, right: 0, bottom: pasekDol, display: 'flex', justifyContent: 'center'}}>
					<div
						style={{
							background: C.marka,
							color: '#fff',
							fontFamily: FONT,
							fontWeight: 600,
							fontSize: 34,
							padding: '16px 34px',
							borderRadius: 999,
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
