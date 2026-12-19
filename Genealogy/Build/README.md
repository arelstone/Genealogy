# Den danske slægtsbog og det interaktive stamtræ

Åbn [Vores slægt](../Family_History.html) direkte i en browser. Samme fil indeholder [Harrys historie](../Family_History.html#historie-harry), det interaktive træ, personkortene, historierne, tidslinjen og kilderne. Slægtsbogen, plakaten og en eksport til slægtsprogrammer er med under **Hent**. De eksterne arkivlinks kræver internet. Der benyttes ingen server, analyseværktøjer eller eksterne skrifttyper.

## Sådan hænger filerne sammen

- `genealogy.json` er grundlaget for personer, relationer, datoer og kilder. Personnøgler som `marion` går igen i alle formater. Forældrene er generation 1 og bedsteforældrene generation 2. `relative` markerer sidegrene. Et ukendt efternavn forbliver tomt. De tre nulevende står som roller.
- `da/people.json` og `da/sources.json` indeholder de danske tekster. `dansk.py` kontrollerer nøglerne og kombinerer teksterne med de originale identifikatorer, datoer og kildelinks. Både Marion og Marryon findes i søgningen. De fører til samme person.
- `da/stories.json` rummer de længere fortællinger. `people` forbinder en historie med alle de relevante personer. Sæt hovedpersonen først. `art` og `pictures` er kildenøgler til indlejrede udsnit. I `paras` skiller et mellemrum, en lodret streg og et mellemrum en mellemrubrik fra det tilhørende afsnit. `da/timeline.json` forbinder en dateret begivenhed med personer og kilder. Den omfatter også de senere fund om Harrys firmaer.
- `tree.js` beregner positionerne for de grene, man har åbnet. `ui.js` styrer søgning, personkort, berøringsbevægelser, tastatur, kildevisning og lokal eksport. `view.tpl`, `symbols.svg` og `style.css` bestemmer opbygning og udseende.
- `page.py` samler alle dele og gemmer ét dokument. De indlejrede billeder stammer fra `Records`. Nationalmuseets [fotografi DMR-167916](https://samlinger.natmus.dk/dmr/asset/167916) af Lennart Larsen gengives uændret under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Billedteksterne fra arkiv.dk ledsages af links til arkivets egne sider.
- `make.py` danner GEDCOM og de engelske arbejdsprofiler. `review.py` opdaterer tekstdelen af stamtræet, kildeoversigten og kontrollen af henvisninger. [Arbejdsnoterne](../_Index.md), søgeloggen og de uafklarede spørgsmål vedligeholdes separat. Ændringer i de genererede filer vil blive overskrevet.

## Personer, begivenheder og forbehold

Brug datoer i formatet YYYY-MM-DD, årstal eller GEDCOMs egne usikkerhedsmarkører. Hold `life`, begivenheder, fortælling og kildekritiske bemærkninger i overensstemmelse. `refs` angiver kildenøgler adskilt af mellemrum. `check` bruges til kildekontrollen. Stjernen markerer mulig afhængighed og udråbstegnet en modstrid. Standardværdien for `tier` er `strong_signal`. Brug `moderate_signal` ved forbehold og `speculative` for en usikker oplysning eller et ubekræftet spor. Se også [kildegrundlaget](../Data_Inventory.md).

Den første kilde bruges som udgangspunkt ved fødsel og dåb. Henvisninger kan præciseres med `bref`, `brefs`, `bapref`, `confref`, `dref`, `iref`, `cref` og `linkref`. Alternative navne har fornavn, efternavn, type og kilde. En familiepost har seks felter i denne rækkefølge. Far, mor, børneliste, vielsesdato, vielsessted og kilde. Brug null for uklare forældre og udokumenterede vielser. To forældre i en familiegruppe siger i sig selv intet om en vielse.

Per Olsson er Frederiks adoptivfar. Ved eksport oprettes en gruppe for fødslen og en for adoptionen. Moderen vises i begge. Kun Per knyttes til selve adoptionen. Nogle slægtsprogrammer viser først kun én af de to grupper. Bevar mulige identifikationer af nulevende i de særskilte private noter.

## Byg og kontrollér

Kør kommandoerne fra mappen `Genealogy`. HTML, GEDCOM og grundkontrollerne bruger Pythons standardbibliotek. PDF-byggeren kræver ReportLab, Pillow, pypdf samt macOS-skrifterne Avenir Next og Baskerville. Brug et Python-miljø med disse pakker, f.eks. det medfølgende Codex-miljø. Byg først bog og plakat ved ændringer, så de nyeste udgaver kommer med på siden.

```sh
umask 077
python3 -B Build/atlas.py
python3 -B Build/check_atlas.py
python3 -B Build/page.py
python3 -B Build/check.py
node --check Build/ui.js
node Build/check_tree.js
GENEALOGY_VAULT="$PWD" ruby ../scripts/validate-genealogy-vault.rb
```

`python3 -B Build/page.py --preview` opretter et foreløbigt dokument i `tmp` uden at ændre den færdige udgave. Den kan bruge ufuldstændige oversættelser og har ingen indlejrede PDF-filer.

Kontrollerne efterprøver træets relationer, de oversatte felter, billedfiler, indlejrede kopier, eksportens henvisninger, lokale links og private navne. Test også de ændrede dele i browseren. Åbn personkort, søg på alternative stavemåder, skift mellem grenene, forstør et billede, og kontrollér at træets position bevares. Kontrollerne kan ikke afgøre, om en håndskrift er læst korrekt eller et slægtskab bevist.

## Udskrift

[Slægtsbogen](../output/pdf/Family_Atlas.pdf) består af 32 liggende A3-sider og en stor A0-plakat på side 33. På skærmen kan man klikke på indholdsfortegnelsen og navnene på plakaten. A3-siderne kan også skaleres til A4. [Plakaten](../output/pdf/Stamtrae.pdf) kan hentes alene og har ingen interne links. GEDCOM-eksporten findes også i [den lokale arbejdsmappe](../Family_Tree.ged).

Det originale værktøj og dets eksempler er bevaret i [metodemappen](../_Toolkit/autoresearch-genealogy/START_HERE.md) og [skabelonerne](../templates/person.md).
