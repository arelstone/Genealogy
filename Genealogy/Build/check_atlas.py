"""Verify the atlas with the optional pypdf package."""
from pathlib import Path
import json
import re
from collections import Counter
from urllib.parse import urlsplit
from pypdf import PdfReader

root = Path(__file__).resolve().parents[1]
pdf = PdfReader(root / "output/pdf/Family_Atlas.pdf")
poster = PdfReader(root / "output/pdf/Stamtrae.pdf")
data = json.loads((root / "Build/genealogy.json").read_text())
people = data["people"]
main = [(k, (p["given"] + " " + p["family"]).strip())
        for k, p in people.items() if not p.get("relative")]
pages = {p.indirect_reference.idnum: i for i, p in enumerate(pdf.pages, start=1)}
assert len(pages) == len(pdf.outline) == 33
assert len(poster.pages) == 1
url_set = {v[1] for v in data["sources"].values() if v[1]}
notes = "\n".join((root / "Records" / name).read_text() for name in ("Dreslette.md", "Denmark.md", "Odsherred.md", "Worm.md"))
for q in ("SB43","DR57","DRstone","DR19c","SB21","DR75","DR97i"):
    assert data["sources"][q][1] in notes, q
texts, remote, internal = [], [], []
for i, page in enumerate(pdf.pages, start=1):
    w, h = map(float, [page.mediabox.width, page.mediabox.height])
    expected = (3370, 2384) if i == len(pages) else (1191, 842)
    assert abs(w - expected[0]) < 2 and abs(h - expected[1]) < 2, i
    text = " ".join(page.extract_text().split())
    assert text and "\ufffd" not in text and "\x00" not in text, i
    texts.append(text)
    for link in page["/Annots"]:
        a = link.get_object()
        x0, y0, x1, y1 = map(float, a["/Rect"])
        assert 0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h, (i, a)
        if "/Dest" in a:
            internal.append((i, pages[a["/Dest"][0].idnum]))
        else:
            uri = str(a["/A"]["/URI"])
            assert urlsplit(uri).scheme in {"http", "https"} and (uri in url_set or uri in notes), uri
            remote.append(uri)
for key, name in main:
    assert name in texts[-1] and any(name in t for t in texts[1:-1]), (key, name)
assert set(t for s,t in internal if s == 1) == set(range(2, len(pages)+1))
counts = Counter(t for s,t in internal if s == len(pages))
assert set(counts) == (set(range(1,16)) - {11}) | {26,27,28} and sum(counts.values()) == len(main) + 4
assert all("Marryon Daurehøj" in texts[i] for i in [1,9,10,-1])
assert all(v in texts[25] for v in ("Christian Richard Daurehøj", "15. juni 1916", "Karen Jensen"))
assert all(v in texts[26] for v in ("Sonja Christiansen","Alma Augusta", "Maren Kirstine Hansen"))
assert all(v in texts[27] for v in ("17. marts 1943","7. april 1957","25. april","nr. 19"))
assert all(v in texts[28] for v in ("NFDG", "K 492", "Sønderborg", "Viking", "Bjerggade 25", "M. Dauerhøj"))
assert all(v in texts[29] for v in ("Ida Grønbæk Nielsen", "Oehlenschlægersgade", "Axel", "Christian", "Hilbert", "Chokoladearbejder"))
assert all(v in texts[30] for v in ("15. juni 1916", "Peder Christian", "Johan Frederik", "Hans Carl", "Petra", "Daurehøj"))
assert "Lennart Larsen" in texts[15] and "CC BY-SA 4.0" in texts[15]
assert all(v in texts[16] for v in ("Faithlie", "Nielsine Vilhelmine", "Karoline Marie"))
assert all(v in texts[17] for v in ("1720", "Frederik Julius Christensen", "Per Olsson", "2589"))
assert all(v in texts[18] for v in ("1. februar 1801", "Caren", "Ingstrup", "Michael"))
assert all(v in texts[19] for v in ("1769", "Erich Wilhelm", "Gadstrup", "Torm"))
assert all(v in texts[20] for v in ("Klareboderne", "1723", "1728", "Mette", "Erich"))
assert all(v in texts[21] for v in ("1987", "1992", "45 66 46", "45 02 20", "Harry Jensen"))
assert all(v in texts[22] for v in ("30 r", "1965", "2011", "Hilbert"))
assert all(v in texts[23] for v in ("Anna Jensen", "1897", "Karen Jensen", "Marryon", "1911"))
assert all(v.casefold() in texts[24].casefold() for v in ("22. august 1875", "Caroline", "1877", "Otto"))
assert all(v in texts[31] for v in ("Harry Frode Jensen","Skolegade 13","Højbjergvej 4","Vallekildevej 18","Marryon Jensen","11. august 1933","Foråret 1995"))
assert (10,32) in internal and (22,32) in internal
assert {'Htitle','HF80','HF85m','M80HD','H93wed','HS95'} <= {k for k,s in data['sources'].items() if s[1] in remote}
assert f"{len(pages)} AF {len(pages)}" in texts[-1].upper()
assert "EN PRIVAT FAMILIEHISTORIE" in texts[0].upper()
assert all("VORES DANSKE FAMILIE" in text.upper() for text in texts[1:])
assert all("PRIVAT FAMILIEATLAS" in text.upper() for text in texts[1:-1])
assert "indhold" in texts[0].casefold() and "tilbage til indhold" in texts[-1].casefold()
for phrase in (
    "our danish family", "private family atlas", "read from left",
    "select a name", "whole tree", "back to contents", "family tree",
    "great-grandparents", "born ", "died ", "baptised", "wedding",
    "census", "the family", "your grandmother", "confirmations, girls",
    "births, girls", " no. ",
):
    assert phrase not in " ".join(texts).casefold(), phrase
outline_titles = [item.title for item in pdf.outline]
assert outline_titles[0] == "Vores danske familie"
assert outline_titles[-1] == "Alle grene på én gang"
poster_page = poster.pages[0]
pw, ph = map(float, [poster_page.mediabox.width, poster_page.mediabox.height])
assert abs(pw - 3370) < 2 and abs(ph - 2384) < 2
assert not poster_page.get("/Annots")
poster_text = " ".join(poster_page.extract_text().split())
assert "VORES DANSKE FAMILIE" in poster_text.upper()
assert all(name in poster_text for _, name in main)
assert "https://creativecommons.org/licenses/by-sa/4.0/" in remote
for mark in re.findall(r"\*\*([^*]+)\*\*", (root / "Private_Notes.md").read_text()):
    assert mark.removeprefix("possibly ").split()[0] not in " ".join(texts)
print(f"Atlas: {len(main)} aner i kapitler og plakat, {len(internal)} interne links, {len(remote)} kildelinks, {len(pdf.outline)} bogmærker; A0-plakat uden interne links")
