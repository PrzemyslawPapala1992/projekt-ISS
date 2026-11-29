// Generator raportu: raport.md + ../literatura/bibliografia.bib -> raport.docx
//
// Uruchomienie (z folderu raport/):  node generuj_docx.js
// Raport (nowa_strona_rozdzial: nie) nie ma spisu treści, więc nie wymaga aktualizacji pól w Wordzie.
// W trybie pracy z [[SPIS_TRESCI]] Word przy otwarciu zapyta o aktualizację pól: odpowiedz „Tak” i zapisz.
//
// Składnia Markdown rozumiana przez generator:
//   ---  klucz: wartość  ---       metadane strony tytułowej (na początku pliku);
//                                  nowa_strona_rozdzial: nie = rozdziały bez przejścia na nową stronę
//   # Rozdział / ## Podrozdział    nagłówki numerowane automatycznie (1., 1.1., 1.1.1.)
//   #! Tytuł                       nagłówek bez numeru (Streszczenie, Bibliografia...)
//   **pogrubienie**, *kursywa*, `kod`, X~indeks dolny~, x^indeks górny^
//   ^[treść przypisu]              przypis dolny
//   [@klucz] lub [@k1; @k2]        cytowanie, numerowane w kolejności pierwszego użycia
//   {rys:id} {tab:id} {wz:id}      odwołanie do rysunku, tabeli, wzoru
//   ![podpis](plik.png){#rys:id width=15}         rysunek (szerokość w cm)
//   Tabela: podpis {#tab:id}  + tabela w formacie | a | b |
//   $$ wzór $$ {#wz:id}            wzór wyśrodkowany z numerem po prawej
//   - punkt / 1. punkt             listy
//   [[SPIS_TRESCI]] [[BIBLIOGRAFIA]] [[SPIS_RYSUNKOW]] [[SPIS_TABEL]]

const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType,
  AlignmentType, HeadingLevel, TableOfContents, Footer, PageNumber, FootnoteReferenceRun,
  BorderStyle, ShadingType, LevelFormat, TabStopType, Bookmark, PageReference,
  PositionalTab, PositionalTabAlignment, PositionalTabRelativeTo, PositionalTabLeader,
  PageBreak, VerticalAlign,
} = require("docx");

const TU = __dirname;
const MD = path.join(TU, "raport.md");
const BIB = path.join(TU, "..", "literatura", "bibliografia.bib");
const WYJSCIE = path.join(TU, "raport.docx");

const FONT = "Times New Roman";
const SZER_TEKSTU = 9070; // A4 (11906) minus marginesy 2 × 1418 DXA (2,5 cm)
const CM_NA_PX = 96 / 2.54;

// ---------------------------------------------------------------- bibliografia

function czytajBib(tekst) {
  const wpisy = {};
  const re = /@(\w+)\s*\{\s*([^,\s]+)\s*,/g;
  let m;
  while ((m = re.exec(tekst))) {
    const typ = m[1].toLowerCase();
    const klucz = m[2];
    let i = re.lastIndex;
    let glebokosc = 1;
    const start = i;
    while (i < tekst.length && glebokosc > 0) {
      if (tekst[i] === "{") glebokosc++;
      else if (tekst[i] === "}") glebokosc--;
      i++;
    }
    const cialo = tekst.slice(start, i - 1);
    const pola = {};
    const rePole = /(\w+)\s*=\s*/g;
    let p;
    while ((p = rePole.exec(cialo))) {
      let j = rePole.lastIndex;
      let wartosc = "";
      if (cialo[j] === "{") {
        let g = 1;
        j++;
        const s = j;
        while (j < cialo.length && g > 0) {
          if (cialo[j] === "{") g++;
          else if (cialo[j] === "}") g--;
          j++;
        }
        wartosc = cialo.slice(s, j - 1);
      } else {
        const k = cialo.indexOf(",", j);
        wartosc = cialo.slice(j, k < 0 ? undefined : k).trim();
      }
      pola[p[1].toLowerCase()] = latexNaTekst(wartosc);
      rePole.lastIndex = j;
    }
    wpisy[klucz] = { typ, ...pola };
    re.lastIndex = i;
  }
  return wpisy;
}

function latexNaTekst(s) {
  const mapa = { "\\AA": "Å", '\\"o': "ö", '\\"a': "ä", '\\"u': "ü", "\\.Z": "Ż", "\\.z": "ż", "\\'o": "ó", "\\l": "ł" };
  s = s.replace(/\{\\(AA|"o|"a|"u|\.Z|\.z|'o|l)\}/g, (_, k) => mapa["\\" + k]);
  s = s.replace(/\\(AA|"o|"a|"u|\.Z|\.z|'o)/g, (_, k) => mapa["\\" + k]);
  s = s.replace(/``|''/g, "'"); // cudzysłów wewnątrz tytułu (tytuł i tak stoi w „ ”)
  // półpauza tylko w zakresach (strony 759–765); "--" w tekście zamieniamy na przecinek, żeby nie było myślnika
  s = s.replace(/(\d)\s*--\s*(\d)/g, "$1–$2").replace(/\s*--\s*/g, ", ");
  return s.replace(/[{}]/g, "").replace(/\s+/g, " ").trim();
}

function autorzy(pole) {
  const lista = pole.split(/\s+and\s+/).map((a) => {
    const [nazwisko, imiona = ""] = a.split(",").map((x) => x.trim());
    const inicjaly = imiona.split(/\s+/).filter(Boolean)
      .map((x) => (x.endsWith(".") ? x : x[0] + ".")).join(" ");
    return (inicjaly ? inicjaly + " " : "") + nazwisko;
  });
  if (lista.length === 1) return lista[0];
  return lista.slice(0, -1).join(", ") + " i " + lista[lista.length - 1];
}

// Wpis bibliografii jako lista fragmentów [tekst, kursywa?]
function wpisBibliografii(w) {
  const f = [];
  const a = autorzy(w.author || "");
  if (w.typ === "book") {
    f.push([a + ", ", false], [w.title, true]);
    if (w.edition) f.push([`, wyd. ${w.edition}`, false]);
    f.push([`. ${w.address ? w.address + ": " : ""}${w.publisher}, ${w.year}.`, false]);
  } else if (w.typ === "article") {
    f.push([a + ", „" + w.title + "”, ", false], [w.journal, true]);
    let r = "";
    if (w.volume) r += `, t. ${w.volume}`;
    if (w.number) r += `, nr ${w.number}`;
    if (w.pages) r += `, ${/[–-]/.test(w.pages) ? "s." : "art."} ${w.pages}`;
    r += `, ${w.year}.`;
    if (w.doi) r += ` DOI: ${w.doi}.`;
    f.push([r, false]);
  } else if (w.typ === "incollection" || w.typ === "inproceedings") {
    f.push([a + ", „" + w.title + "”, w: ", false], [w.booktitle, true]);
    let r = w.volume ? `, t. ${w.volume}` : "";
    r += `. ${w.publisher ? w.publisher + ", " : ""}${w.year}`;
    if (w.pages) r += `, s. ${w.pages}`;
    r += ".";
    if (w.doi) r += ` DOI: ${w.doi}.`;
    f.push([r, false]);
  } else {
    f.push([a + ", „" + w.title + "”, ", false]);
    f.push([(w.archiveprefix ? `${w.archiveprefix}:${w.eprint}` : w.howpublished || "") + `, ${w.year}.`, false]);
    if (w.url) f.push([` [Online]. Dostępne: ${w.url}`, false]);
  }
  return f;
}

// ---------------------------------------------------------------- Markdown: pierwsze przejście

const zrodlo = fs.readFileSync(MD, "utf8").replace(/\r\n/g, "\n");
const bib = czytajBib(fs.readFileSync(BIB, "utf8"));

let tresc = zrodlo;
const meta = {};
const fm = tresc.match(/^---\n([\s\S]*?)\n---\n/);
if (fm) {
  for (const linia of fm[1].split("\n")) {
    const k = linia.indexOf(":");
    if (k > 0) meta[linia.slice(0, k).trim()] = linia.slice(k + 1).trim();
  }
  tresc = tresc.slice(fm[0].length);
}
const linie = tresc.split("\n");
// nowa_strona_rozdzial: nie  -> rozdziały bez przejścia na nową stronę (raport zamiast pracy dyplomowej)
const NOWA_STRONA = meta.nowa_strona_rozdzial !== "nie";

const kolejnoscCytowan = [];
for (const m of tresc.matchAll(/\[@([^\]]+)\]/g)) {
  for (const k of m[1].split(";").map((x) => x.trim().replace(/^@/, ""))) {
    if (!bib[k]) throw new Error(`Brak wpisu w bibliografii: ${k}`);
    if (!kolejnoscCytowan.includes(k)) kolejnoscCytowan.push(k);
  }
}
const nrCytowania = Object.fromEntries(kolejnoscCytowan.map((k, i) => [k, i + 1]));

const etykiety = {};
const licznik = { rys: 0, tab: 0, wz: 0 };
for (const m of tresc.matchAll(/\{#(rys|tab|wz):([^\s}]+)/g)) {
  licznik[m[1]]++;
  etykiety[`${m[1]}:${m[2]}`] = licznik[m[1]];
}

function odwolanie(typ, id) {
  const n = etykiety[`${typ}:${id}`];
  if (!n) throw new Error(`Nieznane odwołanie {${typ}:${id}}`);
  return typ === "rys" ? `rys. ${n}` : typ === "tab" ? `tab. ${n}` : `(${n})`;
}

// ---------------------------------------------------------------- tekst w linii

const przypisy = {};
let nrPrzypisu = 0;

function wytnijPrzypisy(tekst) {
  let wynik = "";
  let i = 0;
  while (i < tekst.length) {
    if (tekst[i] === "^" && tekst[i + 1] === "[") {
      let g = 1;
      let j = i + 2;
      while (j < tekst.length && g > 0) {
        if (tekst[j] === "[") g++;
        else if (tekst[j] === "]") g--;
        j++;
      }
      const tresc = tekst.slice(i + 2, j - 1);
      nrPrzypisu++;
      przypisy[nrPrzypisu] = {
        children: [new Paragraph({
          children: biegi(tresc, { size: 20 }),
          alignment: AlignmentType.JUSTIFIED,
          spacing: { line: 240, after: 40 },
        })],
      };
      wynik += `\u0000${nrPrzypisu}\u0000`;
      i = j;
    } else {
      wynik += tekst[i];
      i++;
    }
  }
  return wynik;
}

function biegi(tekst, baza = {}) {
  tekst = wytnijPrzypisy(tekst);
  const tokeny = tekst.split(/(\u0000\d+\u0000|\[@[^\]]+\]|\{(?:rys|tab|wz):[^}]+\}|\*\*|\*|`[^`]+`|~[^~\s]+~|\^[^\^\s\[]+\^)/);
  const wynik = [];
  let pogr = false;
  let kurs = false;
  for (const t of tokeny) {
    if (!t) continue;
    const styl = { font: FONT, bold: pogr || baza.bold, italics: kurs || baza.italics, size: baza.size };
    if (t === "**") pogr = !pogr;
    else if (t === "*") kurs = !kurs;
    else if (/^\u0000\d+\u0000$/.test(t)) wynik.push(new FootnoteReferenceRun(Number(t.slice(1, -1))));
    else if (t.startsWith("[@")) {
      const nr = t.slice(2, -1).split(";").map((x) => nrCytowania[x.trim().replace(/^@/, "")]);
      wynik.push(new TextRun({ ...styl, text: `[${nr.join(", ")}]` }));
    } else if (/^\{(rys|tab|wz):/.test(t)) {
      const [typ, id] = t.slice(1, -1).split(":");
      wynik.push(new TextRun({ ...styl, text: odwolanie(typ, id) }));
    } else if (t.startsWith("`")) wynik.push(new TextRun({ ...styl, text: t.slice(1, -1), font: "Consolas" }));
    else if (/^~[^~\s]+~$/.test(t)) wynik.push(new TextRun({ ...styl, text: t.slice(1, -1), subScript: true }));
    else if (/^\^[^\^\s\[]+\^$/.test(t)) wynik.push(new TextRun({ ...styl, text: t.slice(1, -1), superScript: true }));
    else wynik.push(new TextRun({ ...styl, text: t }));
  }
  return wynik;
}

function czystyTekst(tekst) {
  return tekst.replace(/\^\[[^\]]*\]/g, "").replace(/\*\*|\*|~|\^/g, "");
}

// ---------------------------------------------------------------- bloki

const akapit = (dzieci, opcje = {}) => new Paragraph({
  children: dzieci,
  alignment: AlignmentType.JUSTIFIED,
  indent: { firstLine: 709 },
  spacing: { line: 360, after: 0 },
  ...opcje,
});

function rozmiarPng(plik) {
  const b = fs.readFileSync(plik);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), dane: b };
}

const spisRys = [];
const spisTab = [];
const numerNaglowka = [0, 0, 0];

function naglowek(poziom, tekst, numerowany, wSpisie = true) {
  let tytul = tekst;
  if (numerowany) {
    numerNaglowka[poziom - 1]++;
    for (let k = poziom; k < 3; k++) numerNaglowka[k] = 0;
    tytul = numerNaglowka.slice(0, poziom).join(".") + ". " + tekst;
  }
  const rozmiar = [32, 28, 24][poziom - 1];
  const p = {
    children: [new TextRun({ text: tytul, font: FONT, bold: true, size: rozmiar, italics: poziom === 3 })],
    spacing: { before: poziom === 1 ? (NOWA_STRONA ? 0 : 480) : 280, after: poziom === 1 ? 240 : 140, line: 300 },
    keepNext: true,
    pageBreakBefore: poziom === 1 && NOWA_STRONA,
  };
  if (wSpisie) p.heading = [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][poziom - 1];
  return new Paragraph(p);
}

function podpis(tekst, etykieta, typ) {
  const n = etykiety[etykieta];
  const prefiks = typ === "rys" ? `Rys. ${n}. ` : `Tabela ${n}. `;
  const zakladka = etykieta.replace(":", "_");
  (typ === "rys" ? spisRys : spisTab).push({ zakladka, tekst: prefiks + czystyTekst(tekst) });
  return new Paragraph({
    children: [
      new Bookmark({ id: zakladka, children: [new TextRun({ text: prefiks, font: FONT, size: 20, bold: true })] }),
      ...biegi(tekst, { size: 20 }),
    ],
    alignment: AlignmentType.CENTER,
    spacing: typ === "rys" ? { before: 80, after: 280 } : { before: 240, after: 100 },
    keepNext: typ === "tab",
  });
}

function rysunek(linia) {
  const m = linia.match(/^!\[(.*)\]\((.+?)\)\{#(rys:[^\s}]+)(?:\s+width=([\d.]+))?\}/);
  const plik = path.join(TU, m[2]);
  const { w, h, dane } = rozmiarPng(plik);
  const szer = Number(m[4] || 15) * CM_NA_PX;
  return [
    new Paragraph({
      children: [new ImageRun({ type: "png", data: dane, transformation: { width: szer, height: (szer * h) / w } })],
      alignment: AlignmentType.CENTER,
      spacing: { before: 200, after: 0 },
      keepNext: true,
    }),
    podpis(m[1], m[3], "rys"),
  ];
}

function tabela(wiersze) {
  const komorki = wiersze.map((w) => w.trim().replace(/^\||\|$/g, "").split("|").map((x) => x.trim()));
  const naglowki = komorki[0];
  const dane = komorki.slice(2);
  const n = naglowki.length;
  const dl = naglowki.map((_, j) => Math.max(...komorki.filter((_, i) => i !== 1).map((r) => czystyTekst(r[j] || "").length)));
  const wagi = dl.map((d) => Math.max(6, Math.min(d, 45)));
  const suma = wagi.reduce((a, b) => a + b, 0);
  const szer = wagi.map((x) => Math.floor((x / suma) * SZER_TEKSTU));
  szer[n - 1] += SZER_TEKSTU - szer.reduce((a, b) => a + b, 0);
  const ramka = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
  // keepNext we wszystkich wierszach oprócz ostatniego trzyma tabelę w całości na jednej stronie
  const kom = (tekst, j, naglowek, ostatni = false) => new TableCell({
    width: { size: szer[j], type: WidthType.DXA },
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    verticalAlign: VerticalAlign.CENTER,
    shading: naglowek ? { type: ShadingType.CLEAR, color: "auto", fill: "E7EEF7" } : undefined,
    borders: { top: ramka, bottom: ramka, left: ramka, right: ramka },
    children: [new Paragraph({
      children: biegi(tekst, { size: 20, bold: naglowek }),
      alignment: j === 0 ? AlignmentType.LEFT : AlignmentType.CENTER,
      spacing: { line: 240 },
      keepNext: !ostatni,
    })],
  });
  return new Table({
    width: { size: SZER_TEKSTU, type: WidthType.DXA },
    columnWidths: szer,
    rows: [
      new TableRow({ tableHeader: true, cantSplit: true, children: naglowki.map((t, j) => kom(t, j, true)) }),
      ...dane.map((r, i) => new TableRow({
        cantSplit: true, children: r.map((t, j) => kom(t, j, false, i === dane.length - 1)),
      })),
    ],
  });
}

function wzor(linia) {
  const m = linia.match(/^\$\$\s*(.+?)\s*\$\$\s*(?:\{#(wz:[^\s}]+)\})?/);
  const n = m[2] ? etykiety[m[2]] : null;
  return new Paragraph({
    children: [new TextRun({ text: "\t", font: FONT }), ...biegi(m[1], { italics: false }),
      ...(n ? [new TextRun({ text: `\t(${n})`, font: FONT })] : [])],
    tabStops: [{ type: TabStopType.CENTER, position: SZER_TEKSTU / 2 }, { type: TabStopType.RIGHT, position: SZER_TEKSTU }],
    spacing: { before: 160, after: 160, line: 300 },
  });
}

function wpisSpisu(tekst, zakladka) {
  return new Paragraph({
    children: [
      new TextRun({ text: tekst, font: FONT }),
      new TextRun({ children: [new PositionalTab({
        alignment: PositionalTabAlignment.RIGHT, relativeTo: PositionalTabRelativeTo.MARGIN, leader: PositionalTabLeader.DOT,
      })] }),
      new PageReference(zakladka),
    ],
    indent: { left: 0, hanging: 0 },
    spacing: { line: 300, after: 80 },
  });
}

// ---------------------------------------------------------------- budowa dokumentu

const tresciDokumentu = [];
const odlozone = []; // spisy rysunków i tabel tworzone na końcu (znamy już wszystkie podpisy)
let lista = null;
let nrListy = 0;

for (let i = 0; i < linie.length; i++) {
  const linia = linie[i];
  const t = linia.trim();
  if (!t) { lista = null; continue; }

  if (t === "[[SPIS_TRESCI]]") {
    tresciDokumentu.push(new Paragraph({ children: [new PageBreak()] }));
    tresciDokumentu.push(new Paragraph({
      children: [new TextRun({ text: "Spis treści", font: FONT, bold: true, size: 32 })], spacing: { after: 360 },
    }));
    tresciDokumentu.push(new TableOfContents("Spis treści", { hyperlink: true, headingStyleRange: "1-3" }));
    continue;
  }
  if (t === "[[BIBLIOGRAFIA]]") {
    kolejnoscCytowan.forEach((k, idx) => {
      const fr = wpisBibliografii(bib[k]);
      tresciDokumentu.push(new Paragraph({
        children: [new TextRun({ text: `[${idx + 1}]\t`, font: FONT }),
          ...fr.map(([tx, it]) => new TextRun({ text: tx, italics: it, font: FONT }))],
        indent: { left: 567, hanging: 567 },
        tabStops: [{ type: TabStopType.LEFT, position: 567 }],
        spacing: { line: 300, after: 120 },
        alignment: AlignmentType.LEFT,
      }));
    });
    continue;
  }
  if (t === "[[SPIS_RYSUNKOW]]" || t === "[[SPIS_TABEL]]") {
    const miejsce = tresciDokumentu.length;
    odlozone.push({ miejsce, typ: t });
    tresciDokumentu.push(null);
    continue;
  }

  let m;
  if ((m = t.match(/^(#{1,3})(!?)\s+(.*)$/))) {
    const poziom = m[1].length;
    const tytul = m[3];
    const wSpisie = !["Streszczenie", "Abstract"].includes(tytul);
    const p = naglowek(poziom, tytul, !m[2], wSpisie);
    if (tytul === "Abstract") {
      // Abstract na tej samej stronie co Streszczenie
      tresciDokumentu.push(new Paragraph({
        children: [new TextRun({ text: tytul, font: FONT, bold: true, size: 32 })],
        spacing: { before: 480, after: 360 }, keepNext: true,
      }));
    } else tresciDokumentu.push(p);
    continue;
  }
  if (t.startsWith("![")) { tresciDokumentu.push(...rysunek(t)); continue; }
  if (t.startsWith("$$")) { tresciDokumentu.push(wzor(t)); continue; }
  if ((m = t.match(/^Tabela:\s*(.*?)\s*\{#(tab:[^\s}]+)\}$/))) {
    tresciDokumentu.push(podpis(m[1], m[2], "tab"));
    const wiersze = [];
    let j = i + 1;
    while (j < linie.length && !linie[j].trim()) j++;
    while (j < linie.length && linie[j].trim().startsWith("|")) { wiersze.push(linie[j]); j++; }
    tresciDokumentu.push(tabela(wiersze));
    tresciDokumentu.push(new Paragraph({ children: [], spacing: { after: 120 } }));
    i = j - 1;
    continue;
  }
  if ((m = t.match(/^(-|\d+\.)\s+(.*)$/))) {
    const numerowana = m[1] !== "-";
    if (!lista || lista.numerowana !== numerowana) { nrListy++; lista = { numerowana, instancja: nrListy }; }
    tresciDokumentu.push(new Paragraph({
      children: biegi(m[2]),
      numbering: { reference: numerowana ? "numeracja" : "punktory", level: 0, instance: lista.instancja },
      alignment: AlignmentType.JUSTIFIED,
      spacing: { line: 360, after: 40 },
    }));
    continue;
  }
  // zwykły akapit: łączymy kolejne niepuste linie
  let tekstAkapitu = t;
  while (i + 1 < linie.length && linie[i + 1].trim() && !/^(#|!\[|\$\$|Tabela:|-\s|\d+\.\s|\[\[|\|)/.test(linie[i + 1].trim())) {
    i++;
    tekstAkapitu += " " + linie[i].trim();
  }
  tresciDokumentu.push(akapit(biegi(tekstAkapitu)));
}

// splice zmienia indeksy kolejnych znaczników, więc podmieniamy od końca
for (const { miejsce, typ } of [...odlozone].reverse()) {
  const zrodloSpisu = typ === "[[SPIS_RYSUNKOW]]" ? spisRys : spisTab;
  tresciDokumentu.splice(miejsce, 1, ...zrodloSpisu.map((e) => wpisSpisu(e.tekst, e.zakladka)));
}

// ---------------------------------------------------------------- strona tytułowa

const wysrodkowany = (tekst, opcje = {}, spacing = {}) => new Paragraph({
  children: [new TextRun({ text: tekst, font: FONT, ...opcje })],
  alignment: AlignmentType.CENTER,
  spacing: { line: 300, ...spacing },
});

// pola opcjonalne (specjalnosc, przedmiot) pomijamy, jeśli nie ma ich w metadanych
const stronaTytulowa = [
  wysrodkowany(meta.uczelnia, { bold: true, size: 32 }, { after: 120 }),
  wysrodkowany(meta.kierunek, { size: 24 }),
  ...(meta.specjalnosc ? [wysrodkowany(meta.specjalnosc, { size: 24 })] : []),
  wysrodkowany(meta.tryb, { size: 24 }, { after: 2200 }),
  wysrodkowany(meta.rodzaj, { bold: true, size: 28 }, { after: 120 }),
  ...(meta.przedmiot ? [wysrodkowany(meta.przedmiot, { size: 24 }, { after: 480 })] : []),
  wysrodkowany(meta.tytul, { bold: true, size: 36 }, { after: 1000, line: 360 }),
  ...meta.autorzy.split(";").map((a) => wysrodkowany(a.trim(), { size: 28 })),
  new Paragraph({ children: [], spacing: { after: 1400 } }),
  new Paragraph({
    children: [new TextRun({ text: meta.prowadzacy, font: FONT, size: 24 })],
    alignment: AlignmentType.RIGHT,
    spacing: { after: 1800 },
  }),
  wysrodkowany(meta.miejsce, { size: 24 }),
];

// ---------------------------------------------------------------- dokument

const stopka = new Footer({
  children: [new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })],
  })],
});

const strona = { size: { width: 11906, height: 16838 }, margin: { top: 1418, bottom: 1418, left: 1418, right: 1418 } };

const doc = new Document({
  creator: meta.autorzy.replace(/;/g, ","),
  title: meta.tytul,
  description: meta.rodzaj,
  // updateFields: Word przy otwarciu pyta o aktualizację pól i wypełnia spis treści oraz numery stron.
  // Przy automatycznym podglądzie (Word bez okna) to pytanie blokuje Worda, dlatego flaga --bez-aktualizacji-pol.
  features: { updateFields: process.argv.includes("--aktualizuj-pola") || NOWA_STRONA },
  footnotes: przypisy,
  styles: {
    default: {
      document: { run: { font: FONT, size: 24 }, paragraph: { spacing: { line: 360 } } },
      heading1: { run: { font: FONT, size: 32, bold: true }, paragraph: { spacing: { before: 0, after: 360 }, keepNext: true } },
      heading2: { run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 360, after: 180 }, keepNext: true } },
      heading3: { run: { font: FONT, size: 24, bold: true, italics: true }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true } },
    },
    paragraphStyles: [
      { id: "FootnoteText", name: "footnote text", basedOn: "Normal", run: { font: FONT, size: 20 }, paragraph: { spacing: { line: 240 } } },
    ],
  },
  numbering: {
    config: [
      { reference: "punktory", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "numeracja", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ],
  },
  sections: [
    { properties: { page: strona }, children: stronaTytulowa },
    { properties: { page: strona }, footers: { default: stopka }, children: tresciDokumentu },
  ],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(WYJSCIE, buf);
  console.log(`Zapisano ${path.relative(process.cwd(), WYJSCIE)}: ${licznik.rys} rys., ${licznik.tab} tab., ` +
    `${licznik.wz} wzorów, ${nrPrzypisu} przypisów, ${kolejnoscCytowan.length} pozycji bibliografii.`);
});
