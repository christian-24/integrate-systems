import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {KLATKI, Przeplyw, PrzeplywProps} from './Przeplyw';
import {Excele, KLATKI_EXCELE} from './Excele';
import {KLATKI_MAILERP, MailErp} from './MailErp';
import {KLATKI_OFERTA, Oferta} from './Oferta';
import {KLATKI_ZESTAWIENIE, Zestawienie} from './Zestawienie';
import './fonty';

// Ustawienia przychodzą z <folder>/animacja.json (renderuj.mjs); pole "rodzaj" wybiera kompozycję.
// Format: post 1080×1350 albo story 1080×1920.
const pusty: PrzeplywProps = {
	format: 'post',
	etykieta: '',
	zrodlo: '',
	cel: '',
	napisy: ['', '', '', '', ''],
	zamowienia: [{godz: '', towar: '', ilosc: '', skad: ''}],
	licznik: '',
	haslo: '',
	podhaslo: '',
	adres: '',
};

const wysokosc = ({props}: {props: {format?: string}}) => ({height: props.format === 'story' ? 1920 : 1350});

const Root: React.FC = () => (
	<>
		<Composition id="Przeplyw" component={Przeplyw} width={1080} height={1350} fps={30} durationInFrames={KLATKI} defaultProps={pusty} calculateMetadata={wysokosc} />
		<Composition id="Excele" component={Excele} width={1080} height={1350} fps={30} durationInFrames={KLATKI_EXCELE} defaultProps={{format: 'post'} as any} calculateMetadata={wysokosc} />
		<Composition id="MailErp" component={MailErp} width={1080} height={1350} fps={30} durationInFrames={KLATKI_MAILERP} defaultProps={{format: 'post'} as any} calculateMetadata={wysokosc} />
		<Composition id="Oferta" component={Oferta} width={1080} height={1350} fps={30} durationInFrames={KLATKI_OFERTA} defaultProps={{format: 'post'} as any} calculateMetadata={wysokosc} />
		<Composition id="Zestawienie" component={Zestawienie} width={1080} height={1350} fps={30} durationInFrames={KLATKI_ZESTAWIENIE} defaultProps={{format: 'post'} as any} calculateMetadata={wysokosc} />
	</>
);

registerRoot(Root);
