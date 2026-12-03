import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {FONT} from './fonty';

// Animacja „zamówienie samo przechodzi z platformy do programu sprzedaży”.
// Wygląd jak strona oprogramowani.com (marketing/wyglad-grafik.md). Bez cudzych nazw i logotypów na ekranie.

export type Zamowienie = {godz: string; towar: string; ilosc: string; skad: string};
export type PrzeplywProps = {
	format: 'post' | 'story';
	etykieta: string;
	zrodlo: string;
	cel: string;
	napisy: string[]; // 5 napisów, po kolei
	zamowienia: Zamowienie[]; // pierwsze pokazane dokładnie, kolejne wpadają szybciej (do 4 razem)
	licznik: string;
	haslo: string;
	podhaslo: string;
	adres: string;
};

export const KLATKI = 450; // 15 s przy 30 kl./s

const K = {
	tekst: '#1d1b18',
	szary: '#5c5750',
	szary2: '#6b655d',
	linia: 'rgba(29,27,24,0.1)',
	czerw: '#d93425',
	czerwCiemny: '#b92a1d',
	tlo2: '#f5f4f0',
	ciemne: '#141210',
	zielony: '#2e7d4f',
};

// Oś czasu (klatki)
const T = {
	karta: 16,
	lot: 62,
	ladowanie: 96,
	pisanie: 34,
	rezerwacja: 150,
	dokument: 182,
	kolejne: [222, 252, 282],
	zero: 322,
	koniec: 378,
};
const NAPISY_OD = [0, T.lot, T.rezerwacja, T.kolejne[0] - 30, T.zero];

const wej = (f: number, od: number, dl = 14) =>
	interpolate(f, [od, od + dl], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});

// Układ sceny 1080×1350 (story: ta sama scena na środku 1080×1920)
const M = 88;
const SZER = 1080 - 2 * M;
const A = {top: 336, h: 232};
const B = {top: 640, h: 470};
const NAGL = 76;
const KOL = 58;
const WIERSZ = 80;
const wierszY = (i: number) => B.top + NAGL + KOL + i * WIERSZ;
const KARTA = {left: M + 28, top: A.top + NAGL + 22, w: SZER - 56, h: 112};
const KOLUMNY = [32, 168, 470, 590]; // godz., towar, ilość, stan (od lewej krawędzi okna)

const Logo: React.FC<{skala?: number}> = ({skala = 1}) => (
	<div style={{fontWeight: 800, fontSize: 40 * skala, letterSpacing: '-0.02em', color: K.tekst, display: 'flex', alignItems: 'center'}}>
		O
		<span
			style={{
				background: K.czerw,
				color: '#fff',
				borderRadius: 10 * skala,
				padding: `${2 * skala}px ${10 * skala}px`,
				margin: `0 ${4 * skala}px`,
				fontSize: 32 * skala,
				transform: 'rotate(-4deg)',
				display: 'inline-block',
			}}
		>
			PRO
		</span>
		GRAMOWANI
	</div>
);

const Okno: React.FC<{top: number; h: number; tytul: string; stan: React.ReactNode; children: React.ReactNode; widac: number}> = ({top, h, tytul, stan, children, widac}) => (
	<div
		style={{
			position: 'absolute',
			left: M,
			top: top + (1 - widac) * 30,
			width: SZER,
			height: h,
			background: '#fff',
			borderRadius: 32,
			boxShadow: '0 3px 6px rgba(29,27,24,.05), 0 30px 90px rgba(29,27,24,.12)',
			overflow: 'hidden',
			opacity: widac,
		}}
	>
		<div style={{height: NAGL, display: 'flex', alignItems: 'center', padding: '0 32px', background: K.tlo2, borderBottom: `2px solid ${K.linia}`, gap: 24}}>
			<div style={{display: 'flex', gap: 12}}>
				{[0, 1, 2].map((i) => (
					<i key={i} style={{width: 18, height: 18, borderRadius: 9, background: '#d9d4cc', display: 'block'}} />
				))}
			</div>
			<div style={{fontWeight: 600, fontSize: 30, color: K.tekst, flex: 1}}>{tytul}</div>
			<div style={{fontWeight: 600, fontSize: 28}}>{stan}</div>
		</div>
		{children}
	</div>
);

type Stan = 'nowe' | 'zarezerwowane' | 'dokument gotowy';
const KOLOR_STANU: Record<Stan, [string, string]> = {
	nowe: ['#fbe3e0', K.czerwCiemny],
	zarezerwowane: ['#ece9e3', K.szary],
	'dokument gotowy': ['#e3f1e8', K.zielony],
};

const Chip: React.FC<{stan: Stan; puls: number}> = ({stan, puls}) => {
	const [tlo, kolor] = KOLOR_STANU[stan];
	return (
		<span
			style={{
				background: tlo,
				color: kolor,
				fontWeight: 600,
				fontSize: 26,
				padding: '8px 20px',
				borderRadius: 999,
				whiteSpace: 'nowrap',
				display: 'inline-block',
				transform: `scale(${1 + 0.12 * puls})`,
				transformOrigin: 'left center',
			}}
		>
			{stan}
		</span>
	);
};

const pisz = (tekst: string, p: number) => tekst.slice(0, Math.round(tekst.length * p));

export const Przeplyw: React.FC<PrzeplywProps> = (p) => {
	const f = useCurrentFrame();
	const zam = p.zamowienia.slice(0, 4);
	const ladowania = [T.ladowanie, ...T.kolejne].slice(0, zam.length);

	// Który wiersz zamówienia jest teraz w oknie platformy
	const wPlatformie = ladowania.reduce((acc, l, i) => (i > 0 && f >= l - 34 ? i : acc), 0);
	const zmianaKarty = wPlatformie > 0 ? wej(f, ladowania[wPlatformie] - 34, 10) : wej(f, T.karta, 16);

	// Godzina na dole: ostatnie zamówienie, które już się pojawiło na platformie
	const godzina = zam[wPlatformie]?.godz ?? zam[0].godz;

	// Lot pierwszej karty z platformy do programu
	const lot = interpolate(f, [T.lot, T.ladowanie], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
	const lotWidac = f >= T.lot && f < T.ladowanie + 6;

	// Napisy u góry
	const nrNapisu = NAPISY_OD.reduce((acc, od, i) => (f >= od ? i : acc), 0);
	const napisWej = wej(f, NAPISY_OD[nrNapisu], 12);

	const zero = wej(f, T.zero, 16);
	const koniec = wej(f, T.koniec, 16);
	const start = wej(f, 0, 18);

	const stanWiersza = (i: number): Stan => {
		const l = ladowania[i];
		if (i === 0) return f >= T.dokument ? 'dokument gotowy' : f >= T.rezerwacja ? 'zarezerwowane' : 'nowe';
		return f >= l + 26 ? 'dokument gotowy' : 'nowe';
	};
	const pulsStanu = (i: number) => {
		const zmiany = i === 0 ? [T.rezerwacja, T.dokument] : [ladowania[i] + 26];
		return Math.max(0, ...zmiany.map((z) => interpolate(f, [z, z + 5, z + 14], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})));
	};

	const scena = (
		<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1350, fontFamily: FONT, color: K.tekst, fontFeatureSettings: '"ss01", "cv11"'}}>
			{/* Góra: logo i etykieta */}
			<div style={{position: 'absolute', left: M, right: M, top: 84, display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
				<Logo />
				<div style={{fontWeight: 600, fontSize: 30, color: K.szary}}>{p.etykieta}</div>
			</div>

			{/* Napis */}
			<div
				style={{
					position: 'absolute',
					left: M,
					width: SZER,
					top: 176 + (1 - napisWej) * 18,
					opacity: napisWej,
					fontWeight: 700,
					fontSize: 60,
					lineHeight: 1.1,
					letterSpacing: '-0.04em',
					textWrap: 'balance',
				}}
			>
				{p.napisy[nrNapisu]}
			</div>

			{/* Okno platformy */}
			<Okno
				top={A.top}
				h={A.h}
				tytul={p.zrodlo}
				widac={start}
				stan={<span style={{color: K.szary}}>Sprzedaż</span>}
			>
				<div
					style={{
						position: 'absolute',
						left: 28,
						top: NAGL + 22,
						width: KARTA.w,
						height: KARTA.h,
						borderRadius: 22,
						border: `2px solid ${K.linia}`,
						borderLeft: `8px solid ${K.czerw}`,
						padding: '16px 28px',
						boxSizing: 'border-box',
						display: 'flex',
						alignItems: 'center',
						justifyContent: 'space-between',
						opacity: zmianaKarty,
						transform: `translateY(${(1 - zmianaKarty) * -16}px)`,
					}}
				>
					<div>
						<div style={{fontWeight: 600, fontSize: 24, color: K.czerw}}>Nowe zamówienie · {zam[wPlatformie].godz}</div>
						<div style={{fontWeight: 700, fontSize: 34, letterSpacing: '-0.02em', marginTop: 4}}>
							{zam[wPlatformie].towar} × {zam[wPlatformie].ilosc}
						</div>
					</div>
					<div style={{fontWeight: 500, fontSize: 26, color: K.szary}}>{zam[wPlatformie].skad}</div>
				</div>
			</Okno>

			{/* Łącznik między oknami */}
			<div style={{position: 'absolute', left: 540 - 2, top: A.top + A.h + 8, width: 4, height: B.top - A.top - A.h - 16, opacity: start}}>
				<div style={{position: 'absolute', inset: 0, backgroundImage: `linear-gradient(${K.czerw} 50%, transparent 50%)`, backgroundSize: '4px 16px', backgroundPositionY: f * 1.5, opacity: 0.55}} />
				{ladowania.slice(1).map((l, i) => {
					const t = interpolate(f, [l - 22, l - 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
					return t > 0 && t < 1 ? (
						<div key={i} style={{position: 'absolute', left: -8, top: t * 56 - 10, width: 20, height: 20, borderRadius: 10, background: K.czerw}} />
					) : null;
				})}
			</div>

			{/* Okno programu sprzedaży */}
			<Okno
				top={B.top}
				h={B.h}
				tytul={p.cel}
				widac={start}
				stan={
					<span style={{color: K.zielony, display: 'flex', alignItems: 'center', gap: 10}}>
						<i style={{width: 16, height: 16, borderRadius: 8, background: K.zielony, display: 'block'}} />
						Połączone
					</span>
				}
			>
				<div style={{position: 'absolute', top: NAGL, left: 0, right: 0, height: KOL, borderBottom: `2px solid ${K.linia}`}}>
					{['Godz.', 'Towar', 'Ilość', 'Stan'].map((n, i) => (
						<div key={n} style={{position: 'absolute', left: KOLUMNY[i], top: 14, fontWeight: 600, fontSize: 24, color: K.szary2}}>
							{n}
						</div>
					))}
				</div>
				{zam.map((z, i) => {
					const l = ladowania[i];
					if (f < l) return null;
					// nowsze zamówienia lądują na górze i spychają starsze w dół
					const przesuniecie = ladowania.slice(i + 1).reduce((s, l2) => s + wej(f, l2, 12), 0);
					const y = wierszY(przesuniecie) - B.top;
					const w = wej(f, l, 10);
					const pis = i === 0 ? interpolate(f, [l, l + T.pisanie], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
					const swiezy = interpolate(f, [l, l + 40], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
					return (
						<div
							key={i}
							style={{
								position: 'absolute',
								left: 0,
								right: 0,
								top: y,
								height: WIERSZ,
								borderBottom: `2px solid ${K.linia}`,
								opacity: w,
								background: `rgba(217,52,37,${0.07 * swiezy})`,
								fontSize: 30,
							}}
						>
							<div style={{position: 'absolute', left: KOLUMNY[0], top: 22, fontWeight: 500, color: K.szary, fontVariantNumeric: 'tabular-nums'}}>{pisz(z.godz, pis)}</div>
							<div style={{position: 'absolute', left: KOLUMNY[1], top: 22, fontWeight: 500}}>{pisz(z.towar, pis)}</div>
							<div style={{position: 'absolute', left: KOLUMNY[2], top: 22, fontWeight: 500, fontVariantNumeric: 'tabular-nums'}}>{pisz(z.ilosc, pis)}</div>
							<div style={{position: 'absolute', left: KOLUMNY[3], top: 15, opacity: pis}}>
								<Chip stan={stanWiersza(i)} puls={pulsStanu(i)} />
							</div>
						</div>
					);
				})}
			</Okno>

			{/* Karta w locie: kopia zamówienia jedzie z platformy do programu */}
			{lotWidac ? (
				<div
					style={{
						position: 'absolute',
						left: interpolate(lot, [0, 1], [KARTA.left, M]),
						top: interpolate(lot, [0, 1], [KARTA.top, wierszY(0)]),
						width: interpolate(lot, [0, 1], [KARTA.w, SZER]),
						height: interpolate(lot, [0, 1], [KARTA.h, WIERSZ]),
						borderRadius: interpolate(lot, [0, 1], [22, 0]),
						background: '#fff',
						border: `3px solid ${K.czerw}`,
						boxShadow: '0 20px 60px rgba(217,52,37,.25)',
						opacity: interpolate(f, [T.ladowanie, T.ladowanie + 6], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
						display: 'flex',
						alignItems: 'center',
						padding: '0 28px',
						boxSizing: 'border-box',
						fontWeight: 700,
						fontSize: 32,
					}}
				>
					{zam[0].towar} × {zam[0].ilosc}
				</div>
			) : null}

			{/* Dół: godzina i licznik */}
			<div style={{position: 'absolute', left: M, right: M, top: 1150, display: 'flex', justifyContent: 'space-between', alignItems: 'center', opacity: start}}>
				<div style={{fontWeight: 600, fontSize: 30, color: K.szary, fontVariantNumeric: 'tabular-nums'}}>godz. {godzina}</div>
				<div style={{display: 'flex', alignItems: 'baseline', gap: 16}}>
					<span style={{fontWeight: 600, fontSize: 30, color: K.szary}}>{p.licznik}:</span>
					<span
						style={{
							fontWeight: 800,
							fontSize: 44 + 40 * zero,
							color: zero > 0 ? K.czerw : K.tekst,
							letterSpacing: '-0.04em',
							lineHeight: 1,
						}}
					>
						0
					</span>
				</div>
			</div>

			{/* Stopka jak na grafikach */}
			<div style={{position: 'absolute', left: M, right: M, top: 1236, display: 'flex', justifyContent: 'space-between', alignItems: 'center', opacity: start}}>
				<span style={{fontWeight: 600, fontSize: 28, color: K.szary}}>{p.haslo}</span>
				<span style={{background: K.czerw, color: '#fff', fontWeight: 600, fontSize: 30, padding: '14px 36px', borderRadius: 999}}>{p.adres}</span>
			</div>
		</div>
	);

	const story = p.format === 'story';
	return (
		<AbsoluteFill style={{background: K.tlo2, fontFamily: FONT}}>
			<AbsoluteFill
				style={{
					background:
						'radial-gradient(900px 700px at 0% 0%, rgba(217,52,37,0.13), transparent 70%), radial-gradient(900px 800px at 100% 100%, rgba(222,205,180,0.55), transparent 70%)',
				}}
			/>
			<div style={{position: 'absolute', left: 0, top: story ? 285 : 0, width: 1080, height: 1350}}>{scena}</div>

			{/* Plansza końcowa */}
			{koniec > 0 ? (
				<AbsoluteFill
					style={{
						background: K.tlo2,
						opacity: koniec,
						display: 'flex',
						flexDirection: 'column',
						justifyContent: 'center',
						padding: `0 ${M}px`,
						gap: 40,
						color: K.tekst,
					}}
				>
					<div style={{transform: `translateY(${(1 - koniec) * 20}px)`}}>
						<Logo skala={1.3} />
						<div style={{fontWeight: 700, fontSize: 96, letterSpacing: '-0.045em', lineHeight: 1.02, marginTop: 64, textWrap: 'balance'}}>{p.haslo}.</div>
						<div style={{fontWeight: 500, fontSize: 40, color: K.szary, marginTop: 28, lineHeight: 1.3, textWrap: 'balance'}}>{p.podhaslo}</div>
						<div style={{marginTop: 56}}>
							<span style={{background: K.czerw, color: '#fff', fontWeight: 600, fontSize: 38, padding: '20px 48px', borderRadius: 999}}>{p.adres}</span>
						</div>
					</div>
				</AbsoluteFill>
			) : null}
		</AbsoluteFill>
	);
};
