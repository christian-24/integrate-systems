// Użycie: node renderuj.mjs przeplyw-zamowien      (folder z animacja.json; pole "rodzaj" = id kompozycji, domyślnie Przeplyw)
//         node renderuj.mjs przeplyw-zamowien --klatka 120   (tylko jedna klatka do podglądu, oba formaty)
// Wynik: <folder>/wynik/animacja.mp4 (1080×1350), animacja-story.mp4 (1080×1920), okladka.jpg
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const tu = path.dirname(fileURLToPath(import.meta.url));
const folder = path.resolve(tu, process.argv[2] ?? '.');
const ustawienia = JSON.parse(fs.readFileSync(path.join(folder, 'animacja.json'), 'utf8'));
const wynik = path.join(folder, 'wynik');
fs.mkdirSync(wynik, {recursive: true});
const i = process.argv.indexOf('--klatka');
const klatka = i > 0 ? Number(process.argv[i + 1]) : null;

const serveUrl = await bundle({entryPoint: path.join(tu, 'src/index.tsx'), publicDir: path.join(tu, 'public')});

for (const format of ['post', 'story']) {
	const inputProps = {...ustawienia, format};
	const composition = await selectComposition({serveUrl, id: ustawienia.rodzaj ?? 'Przeplyw', inputProps});
	const nazwa = format === 'post' ? 'animacja' : 'animacja-story';
	if (klatka !== null) {
		const plik = path.join(wynik, `${nazwa}-klatka-${klatka}.png`);
		await renderStill({composition, serveUrl, inputProps, frame: klatka, output: plik});
		console.log(plik);
		continue;
	}
	const plik = path.join(wynik, `${nazwa}.mp4`);
	await renderMedia({composition, serveUrl, codec: 'h264', crf: 18, inputProps, outputLocation: plik, muted: true});
	console.log('Gotowe:', plik);
	if (format === 'post') {
		await renderStill({composition, serveUrl, inputProps, frame: ustawienia.okladkaKlatka ?? 200, imageFormat: 'jpeg', output: path.join(wynik, 'okladka.jpg')});
	}
}
