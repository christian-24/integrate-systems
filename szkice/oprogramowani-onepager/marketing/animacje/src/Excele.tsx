import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {FONT} from './fonty';

// „Cztery arkusze”: to samo zamówienie w czterech plikach, w każdym inne dane.
// Wygląd zwykłego biurka z arkuszami (bez logo i nazwy programu). Teksty w <folder>/animacja.json.

type Arkusz = {plik: string; kolumny: string[]; szer: number[]; wiersze: string[][]};
type Klik = {okno: number; kol: number}; // komórka w wierszu szukanego zamówienia
export type ExceleProps = {
	format: 'post' | 'story';
	arkusze: Arkusz[]; // 4
	wiersz: number; // indeks wiersza z szukanym zamówieniem (w każdym arkuszu ten sam)
	pary: Klik[][]; // 3 pary sprzecznych komórek
	napisy: string[]; // 5: wstęp, 3 pary, koniec
	godzina: string;
	pasek: string;
};

export const KLATKI_EXCELE = 420;

const OTWARCIA = [10, 30, 50, 70];
const SZUKANIE = 100;
const PARY_OD = [136, 212, 288];
const KONIEC = 362;
const PASEK = 384;

const SANS = 'Arial, Helvetica, sans-serif';
const C = {
	pulpit1: '#5d7285',
	pulpit2: '#3f5262',
	ramka: '#c9c9c9',
	naglowek: '#efefef',
	siatka: '#dadada',
	tekst: '#202020',
	szary: '#6a6a6a',
	zolty: '#fff4c2',
	czerwTlo: '#fde0dc',
	czerw: '#c62f22',
	marka: '#d93425',
};

const lin = (f: number, a: number, b: number, z = 0, d = 1, e = Easing.out(Easing.cubic)) =>
	interpolate(f, [a, b], [z, d], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

// Układ: dwa okna w rzędzie, dwa rzędy
const uklad = (story: boolean) => {
	const H = story ? 1920 : 1350;
	const gora = story ? 400 : 196;
	const dol = H - 64 - (story ? 150 : 34);
	const wys = Math.floor((dol - gora - 20) / 2);
	const szer = 490;
	const okna = [0, 1, 2, 3].map((i) => ({x: i % 2 === 0 ? 40 : 550, y: gora + (i < 2 ? 0 : wys + 20), w: szer, h: wys}));
	return {H, okna, napisY: story ? 196 : 52};
};

const TYTUL = 50;
const FORMULA = 46;
const KOLNAGL = 34;
const NR = 44;
const WIERSZ = 46;

const komorka = (o: {x: number; y: number}, ark: Arkusz, wiersz: number, kol: number) => {
	const x = o.x + NR + ark.szer.slice(0, kol).reduce((s, v) => s + v, 0);
	const y = o.y + TYTUL + FORMULA + KOLNAGL + (wiersz + 1) * WIERSZ; // +1: wiersz z nazwami kolumn
	return {x, y, w: ark.szer[kol], h: WIERSZ};
};

const Kursor: React.FC<{x: number; y: number; klik: number}> = ({x, y, klik}) => (
	<svg width={44} height={60} viewBox="0 0 22 30" style={{position: 'absolute', left: x, top: y, transform: `scale(${1 - 0.15 * klik})`, transformOrigin: '0 0', filter: 'drop-shadow(0 3px 4px rgba(0,0,0,.35))'}}>
		<path d="M1 1 L1 23 L6.5 17.5 L10.5 27 L14 25.5 L10 16.5 L17.5 16.5 Z" fill="#fff" stroke="#000" strokeWidth={1.4} strokeLinejoin="round" />
	</svg>
);

export const Excele: React.FC<ExceleProps> = (p) => {
	const f = useCurrentFrame();
	const story = p.format === 'story';
	const {H, okna, napisY} = uklad(story);
	const ark = p.arkusze.slice(0, 4);

	// Kliknięcia: po kolei komórki z par, każda para ma swój czas
	const kliki = p.pary.flatMap((para, i) => para.map((k, j) => ({...k, t: PARY_OD[i] + 8 + j * 30, para: i})));
	const pozycja = (k: Klik) => {
		const c = komorka(okna[k.okno], ark[k.okno], p.wiersz, k.kol);
		return {x: c.x + c.w * 0.55, y: c.y + c.h * 0.5};
	};
	const punkty = [{x: 820, y: H * 0.42, t: 0}, ...kliki.map((k) => ({...pozycja(k), t: k.t})), {x: 820, y: H * 0.5, t: KONIEC + 24}];
	let kx = punkty[0].x;
	let ky = punkty[0].y;
	for (let i = 1; i < punkty.length; i++) {
		const a = punkty[i - 1];
		const b = punkty[i];
		const start = Math.max(a.t, b.t - 18);
		if (f >= start) {
			const t = lin(f, start, b.t, 0, 1, Easing.inOut(Easing.cubic));
			kx = a.x + (b.x - a.x) * t;
			ky = a.y + (b.y - a.y) * t;
		}
	}
	const klik = Math.max(0, ...kliki.map((k) => interpolate(f, [k.t, k.t + 3, k.t + 8], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})));
	const ostatniKlik = kliki.filter((k) => f >= k.t).pop();

	// Napis
	const NAPISY_OD = [0, ...PARY_OD, KONIEC];
	const nr = NAPISY_OD.reduce((acc, od, i) => (f >= od ? i : acc), 0);
	const napisWej = lin(f, NAPISY_OD[nr], NAPISY_OD[nr] + 10);

	// Delikatny najazd kamery w stronę kursora
	const zoom = 1 + 0.035 * lin(f, 120, 200) - 0.035 * lin(f, KONIEC, KONIEC + 30);
	const sprzeczna = (okno: number, kol: number) => {
		const k = kliki.find((x) => x.okno === okno && x.kol === kol);
		return k ? lin(f, k.t, k.t + 8) : 0;
	};

	const pulpit = (
		<AbsoluteFill style={{background: `linear-gradient(160deg, ${C.pulpit1}, ${C.pulpit2})`}}>
			{ark.map((a, i) => {
				const o = okna[i];
				const wej = lin(f, OTWARCIA[i], OTWARCIA[i] + 9);
				if (wej <= 0) return null;
				const aktywne = ostatniKlik ? ostatniKlik.okno === i : i === 3;
				const zaznaczona = ostatniKlik && ostatniKlik.okno === i ? ostatniKlik.kol : -1;
				const adres = zaznaczona >= 0 ? `${String.fromCharCode(65 + zaznaczona)}${p.wiersz + 2}` : 'A1';
				const wartosc = zaznaczona >= 0 ? a.wiersze[p.wiersz][zaznaczona] : a.kolumny[0];
				const szukaj = lin(f, SZUKANIE + i * 6, SZUKANIE + i * 6 + 8);
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							left: o.x,
							top: o.y,
							width: o.w,
							height: o.h,
							background: '#fff',
							border: `1px solid ${aktywne ? '#8a8a8a' : C.ramka}`,
							boxShadow: aktywne ? '0 18px 48px rgba(0,0,0,.45)' : '0 10px 30px rgba(0,0,0,.3)',
							opacity: wej,
							transform: `scale(${0.94 + 0.06 * wej})`,
							overflow: 'hidden',
							fontFamily: SANS,
							color: C.tekst,
						}}
					>
						{/* pasek tytułu */}
						<div style={{height: TYTUL, background: aktywne ? '#f7f7f7' : '#ececec', display: 'flex', alignItems: 'center', padding: '0 14px', gap: 12, borderBottom: `1px solid ${C.ramka}`}}>
							<div style={{width: 22, height: 26, border: '2px solid #7b8791', borderRadius: 3, background: '#fff', boxSizing: 'border-box', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1, padding: 2}}>
								{[0, 1, 2, 3].map((k) => (
									<i key={k} style={{background: '#b9c3cb', display: 'block'}} />
								))}
							</div>
							<div style={{flex: 1, fontSize: 21, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', color: aktywne ? C.tekst : C.szary}}>{a.plik}</div>
							<div style={{fontSize: 20, color: C.szary, letterSpacing: 10}}>–▢✕</div>
						</div>
						{/* pasek formuły */}
						<div style={{height: FORMULA, display: 'flex', alignItems: 'center', borderBottom: `1px solid ${C.ramka}`, fontSize: 21}}>
							<div style={{width: 80, textAlign: 'center', borderRight: `1px solid ${C.ramka}`, height: '100%', lineHeight: `${FORMULA}px`}}>{adres}</div>
							<div style={{width: 46, textAlign: 'center', fontStyle: 'italic', color: C.szary}}>fx</div>
							<div style={{flex: 1, whiteSpace: 'nowrap', overflow: 'hidden'}}>{wartosc}</div>
						</div>
						{/* nagłówki kolumn */}
						<div style={{height: KOLNAGL, display: 'flex', background: C.naglowek, borderBottom: `1px solid ${C.siatka}`, fontSize: 18, color: C.szary}}>
							<div style={{width: NR, borderRight: `1px solid ${C.siatka}`}} />
							{a.szer.map((w, k) => (
								<div key={k} style={{width: w, textAlign: 'center', lineHeight: `${KOLNAGL}px`, borderRight: `1px solid ${C.siatka}`}}>
									{String.fromCharCode(65 + k)}
								</div>
							))}
						</div>
						{/* wiersze */}
						{[a.kolumny, ...a.wiersze, ...Array.from({length: Math.max(0, Math.ceil((o.h - TYTUL - FORMULA - KOLNAGL) / WIERSZ) - a.wiersze.length)}, () => a.kolumny.map(() => ''))].map((r, w) => {
							const szukany = w - 1 === p.wiersz;
							return (
								<div key={w} style={{height: WIERSZ, display: 'flex', borderBottom: `1px solid ${C.siatka}`, fontSize: 23, background: szukany ? `rgba(255,236,150,${0.75 * szukaj})` : undefined}}>
									<div style={{width: NR, background: C.naglowek, borderRight: `1px solid ${C.siatka}`, textAlign: 'center', lineHeight: `${WIERSZ}px`, fontSize: 18, color: C.szary}}>{w + 1}</div>
									{r.map((v, k) => {
										const s = szukany ? sprzeczna(i, k) : 0;
										return (
											<div
												key={k}
												style={{
													width: a.szer[k],
													lineHeight: `${WIERSZ}px`,
													padding: '0 8px',
													boxSizing: 'border-box',
													borderRight: `1px solid ${C.siatka}`,
													whiteSpace: 'nowrap',
													overflow: 'hidden',
													fontWeight: w === 0 ? 700 : 400,
													textAlign: /^\d+$/.test(v) && w > 0 ? 'right' : 'left',
													background: s > 0 ? `rgba(253,224,220,${s})` : undefined,
													color: s > 0.5 ? C.czerw : undefined,
												}}
											>
												{v}
											</div>
										);
									})}
								</div>
							);
						})}
						{/* aktywna komórka */}
						{zaznaczona >= 0
							? (() => {
									const c = komorka(o, a, p.wiersz, zaznaczona);
									return <div style={{position: 'absolute', left: c.x - o.x - 1, top: c.y - o.y - 1, width: c.w + 1, height: c.h + 1, border: '3px solid #1f1f1f', boxSizing: 'border-box'}} />;
								})()
							: null}
					</div>
				);
			})}

			{/* pasek zadań */}
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 64, background: '#e4e4e4', borderTop: '1px solid #bdbdbd', display: 'flex', alignItems: 'center', padding: '0 14px', gap: 8, fontFamily: SANS}}>
				{ark.map((a, i) =>
					f >= OTWARCIA[i] ? (
						<div key={i} style={{width: 210, height: 46, background: ostatniKlik?.okno === i ? '#cfd8e0' : '#f4f4f4', border: '1px solid #c2c2c2', fontSize: 18, lineHeight: '46px', padding: '0 12px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', boxSizing: 'border-box'}}>
							{a.plik}
						</div>
					) : null,
				)}
				<div style={{marginLeft: 'auto', fontSize: 22, color: '#333'}}>{p.godzina}</div>
			</div>
		</AbsoluteFill>
	);

	return (
		<AbsoluteFill style={{background: C.pulpit2}}>
			<AbsoluteFill style={{transform: `scale(${zoom})`, transformOrigin: `${kx}px ${ky}px`}}>
				{pulpit}
				<Kursor x={kx} y={ky} klik={klik} />
			</AbsoluteFill>

			{/* napis jak w rolkach */}
			<div style={{position: 'absolute', left: 0, right: 0, top: napisY, display: 'flex', justifyContent: 'center', opacity: napisWej, transform: `translateY(${(1 - napisWej) * 12}px)`}}>
				<div style={{background: '#fff', color: '#111', fontFamily: FONT, fontWeight: 700, fontSize: 48, letterSpacing: '-0.02em', lineHeight: 1.15, padding: '18px 30px', borderRadius: 22, maxWidth: 940, textAlign: 'center', boxShadow: '0 8px 30px rgba(0,0,0,.25)', textWrap: 'balance'}}>
					{p.napisy[nr]}
				</div>
			</div>

			{/* pasek z hasłem na końcu */}
			{f >= PASEK ? (
				<div style={{position: 'absolute', left: 0, right: 0, bottom: story ? 210 : 90, display: 'flex', justifyContent: 'center', opacity: lin(f, PASEK, PASEK + 10)}}>
					<div style={{background: C.marka, color: '#fff', fontFamily: FONT, fontWeight: 600, fontSize: 34, padding: '16px 34px', borderRadius: 999}}>{p.pasek}</div>
				</div>
			) : null}
		</AbsoluteFill>
	);
};
