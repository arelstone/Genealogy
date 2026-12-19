<!doctype html>
<html lang="da">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex,nofollow">
<meta name="color-scheme" content="light">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>Vores slægt · Niels, Yvonne, Harry og Marryon</title>
<style>@@CSS@@</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="icons"><defs>@@SYMBOLS@@</defs></svg>
<a class="skip" href="#content">Gå til indhold</a>
<header id="top">
<a class="brand" href="#tree" data-home aria-label="Vores slægt, gå til stamtræet">
<svg viewBox="0 0 52 50" role="presentation" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M26 40V13m0 13 10-10m-10 15L13 18m13 18 13-9M15 43c5 0 9-2 11-6 2 4 5 6 11 6"/><path d="M26 14q-7-6 0-12 7 6 0 12ZM35 17q-1-8 9-9-1 10-9 9ZM16 21Q7 22 6 12q10 0 10 9ZM37 29q3-9 12-6-4 9-12 6ZM17 32q-10 2-13-7 10-2 13 7ZM20 16q-8-3-7-10 8 1 7 10Z" fill="currentColor" stroke-width=".8"/></svg>
<span>Vores slægt</span></a>
<nav aria-label="Hovedmenu">
<a href="#tree" data-nav="tree">@@i:tree@@Stamtræ</a>
<a href="#stories" data-nav="stories">@@i:book@@Historier</a>
<a href="#timeline" data-nav="timeline">@@i:time@@Tidslinje</a>
<a href="#people" data-nav="people">@@i:people@@Personer</a>
<a href="#archive" data-nav="archive">@@i:box@@Kilder</a>
</nav>
<div class="topactions"><button id="find" title="Søg i slægten" aria-label="Søg i slægten">@@i:search@@<span>Søg i slægten</span><kbd>⌘ K</kbd></button>
<button id="downloads" aria-label="Hent stamtræ eller slægtsbog" title="Hent en kopi">@@i:download@@<span>Hent</span></button></div>
</header>
<main id="content">
<section class="view" id="tree" aria-labelledby="trTitle">
<div id="canvasArea">
<div class="chartHead">
<div><h1 id="trTitle">Mit stamtræ</h1><p id="stat"></p></div>
<div class="chartActions">
<label class="choice"><span class="sr">Vælg gren</span>@@i:tree@@<select id="side"><option value="all">Begge sider</option><option value="father">Fars side</option><option value="mother">Mors side</option></select>@@i:down@@</label>
<button id="allTree" class="chip" title="Vis alle personer og sidegrene">@@i:fit@@<span>Vis alle</span></button>
<button id="homeTree" class="chip" title="Gå tilbage til dig og dine bedsteforældre" aria-label="Tilbage til start">@@i:home@@<span>Til start</span></button>
</div></div>
<div id="stage" tabindex="0" role="region" aria-label="Interaktivt stamtræ" aria-describedby="hint">
<div id="world"><svg id="edges" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"></svg><div id="nodes"></div></div>
</div>
<div id="mapHint" hidden>Vælg en person for at zoome ind</div>
<div id="overview" aria-label="Oversigtskort" hidden></div>
<div class="graphTools">
<div class="zoom" aria-label="Zoom i stamtræet"><button id="zoomOut" aria-label="Zoom ud">@@i:minus@@</button><button id="scale" title="Tilpas det viste træ" aria-label="Tilpas træet til vinduet">100 %</button><button id="zoomIn" aria-label="Zoom ind">@@i:plus@@</button></div>
<button id="whole" class="round" title="Tilpas træet til vinduet" aria-label="Tilpas det viste træ">@@i:fit@@</button>
<button id="screen" class="round" title="Større arbejdsområde" aria-label="Vis stamtræ i fuld skærm" aria-pressed="false">@@i:max@@</button>
</div>
<div class="chartFoot"><div class="steps"><button id="more" class="chip">@@i:up@@Flere led</button><button id="less" class="chip">@@i:down@@Færre led</button><label class="sibs"><input type="checkbox" id="extra"><span>Sidegrene</span></label></div><button id="treeHelp" aria-label="Sådan bruger du stamtræet" title="Hjælp til stamtræet">@@i:help@@</button></div>
<div id="hint" class="sr">Træk for at flytte træet. Tryk på plus ved et navn for at se forældrene. Vælg et navn for at læse historien. Med tastaturet kan du bruge piletaster, Enter samt plus og minus.</div>
</div>
<aside id="panel" aria-label="Valgt person" hidden><div id="identity"></div><div id="profileTabs" role="tablist" aria-label="Personkort"><button role="tab" id="hist-btn" data-tab="history" aria-controls="panelBody">Historie</button><button role="tab" id="rel-btn" data-tab="rel" aria-controls="panelBody">Familie</button><button role="tab" id="src-btn" data-tab="src" aria-controls="panelBody">Kilder</button></div><div id="panelBody" tabindex="0" role="tabpanel"></div></aside>
</section>
<section class="view collection" id="stories" hidden aria-labelledby="storiesHeading">
<div class="pageHead"><div><div class="eyebrow">Slægtsbogen</div><h1 id="storiesHeading">Historier fra familien</h1><p>Fra fiskerne ved Lillebælt til værkstedet i Gentofte. Vælg en fortælling, og gå derfra til personerne og de originale kilder.</p></div><label class="field">@@i:search@@<input id="storyFilter" type="search" aria-label="Søg i historier" placeholder="Søg i historier"></label></div>
<div id="storyTags" class="pills"></div><div id="storyList" class="storygrid"></div>
</section>
<section class="view collection" id="timeline" hidden aria-labelledby="timelineHeading">
<div class="pageHead"><div><div class="eyebrow">År for år</div><h1 id="timelineHeading">Familiens tidslinje</h1><p>Se, hvad der skete i familien på tværs af generationerne. Vælg et navn eller et kildespor for at komme tættere på.</p></div><label class="field">@@i:search@@<input id="timeFilter" type="search" aria-label="Søg i tidslinjen" placeholder="Person, sted eller år"></label></div>
<div id="centuries" class="pills"></div><div id="timeList"></div>
</section>
<section class="view collection" id="people" hidden aria-labelledby="peopleHeading">
<div class="pageHead"><div><div class="eyebrow">Personregister</div><h1 id="peopleHeading">Personer i træet</h1><p>Søg på navn, sted eller erhverv. Du kan også bruge stavemåderne fra de gamle kilder.</p></div><label class="field">@@i:search@@<input id="nameFilter" type="search" placeholder="F.eks. Grønbech eller fisker" aria-label="Søg efter en person"></label></div>
<div id="personTags" class="pills"></div><div id="nameList"></div></section>
<section class="view collection" id="archive" hidden aria-labelledby="archiveHeading">
<div class="pageHead"><div><div class="eyebrow">Familiens arkiv</div><h1 id="archiveHeading">Billeder og kilder</h1><p>Kirkebøger, folketællinger, avisfund og familiens egne minder. Udsnit kan forstørres her. Fotografier fra arkiv.dk åbner hos arkivet.</p></div><label class="field">@@i:search@@<input id="sourceFilter" type="search" placeholder="F.eks. 1916, Harry eller Å" aria-label="Søg i kilder"></label></div>
<details id="questions"><summary>Hvilke spor undersøger vi stadig?</summary><div id="unsettled"></div></details>
<div id="sourceTags" class="pills"></div><div id="sourceList"></div><button id="nextSources" class="cta" hidden>Vis flere kilder</button>
</section>
</main>
<dialog id="lookup" aria-label="Søg i slægten">
<label class="sr" for="query">Søg efter en person, et sted, en historie eller en kilde</label><div class="lookupTop">@@i:search@@<input id="query" type="search" autocomplete="off" placeholder="Navn, sted, fortælling eller kilde" aria-label="Søg i hele slægtstræet"><button class="x" data-close aria-label="Luk søgning">@@i:close@@</button></div>
<div id="matches"></div>
</dialog>
<dialog id="sheet" aria-label="Læs videre"><div class="modalbar"><button class="back" data-back>@@i:left@@Tilbage</button><span id="sheetLabel"></span><button class="x" data-close aria-label="Luk">@@i:close@@</button></div><div id="sheetBody"></div></dialog>
<dialog id="viewer" aria-label="Kilde"><div class="modalbar"><div id="sourceType"></div><div class="viewerTools"><button aria-label="Formindsk" id="minus">@@i:minus@@</button><button id="fit">Tilpas</button><button aria-label="Forstør" id="plus">@@i:plus@@</button></div><button class="x" data-close aria-label="Luk kilde">@@i:close@@</button></div>
<div id="viewerScroll"><div id="photo"><img alt="" id="scan"></div><div id="caption"></div></div></dialog>
<dialog id="small" aria-label="Indstillinger"><div class="modalbar"><h2 id="smallTitle"></h2><button class="x" data-close aria-label="Luk">@@i:close@@</button></div><div id="smallBody"></div></dialog>
<div id="announce" role="status" aria-live="polite" class="sr"></div>
<noscript>Slå JavaScript til i browseren for at gå på opdagelse i stamtræet. Alle data ligger i denne fil.</noscript>
<template id="scans">@@IMAGES@@</template>
@@FILES@@
<script id="data" type="application/json">@@JSON@@</script>
<script>@@JS@@</script>
</body></html>
