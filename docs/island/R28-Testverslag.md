# DW1 Studio R28 · Praktijktest van Map Maker

## Wat verandert er?

**Play na het bouwen van een mod.** Als de launcher zijn gegenereerde spelcode wijzigt, kan de oude testversie onbruikbaar worden. De editor controleert de installatie, de eigenaar van de testmap en de inhoud van de eerdere build. Bij dezelfde installatie en gewijzigde bronbestanden bewaart hij een gecontroleerde oude build in een aparte map onder DW1ExtRT. De naam begint met `.previous-play-`. De gewone compiler bouwt daarna opnieuw. De editor stopt bij een onbekende indeling, afwijkende bestanden of onvoldoende ruimte.

**Startpagina.** Bij het laden van kaartvoorbeelden blijven de recente kaarten op dezelfde plek. Tijdens het laden staan de sneltoetsen al in beeld.

**NPC’s.** Kies bij een nieuwe vijand eerst de startinstellingen. De tooltip geeft aan wanneer die stap nodig is. Open vervolgens de statistieken en de voorwerpen via de infoknop. De tijdstippen en kansen van alternatieve verschijningen zijn met opslaan en heropenen getest. De meegeleverde compiler laat zulke tijdsafhankelijke groepen alleen als bewerkbaar voorbeeld toe.

**Visual Composer.** Een verkeerd opgebouwd room.json in de gekozen map of een bovenliggende map geeft een gerichte melding. Twee tests controleren dat de editor geen nieuw bestand aanmaakt en geen bestaand project overschrijft. De niet-opgeslagen wijzigingen blijven beschikbaar.

## Gebruik

Pak het volledige pakket uit in een nieuwe map. Open DW1 Launcher.exe en gebruik Ctrl+M voor Map Maker. Bewaar eerdere installaties en maak een eigen back-up van je projecten. De editor gebruikt de lokale game-installatie. De ZIP bevat geen disc, saves of testprojecten.

Voor de geteste speelbare mod kies je Exterior, M (640 × 512), Plain met de standaardkleur en Amida Forest · Angled view. Maak een overgang naar een originele kaart en sla op. Open de bestemming binnen hetzelfde project via de pijl. Zet een vrije overgang terug, sla die kaart op en kies op de eigen kaart het beschikbare aankomstpunt bij Arrival. Klik Link en controleer of er Paired · both directions staat. Met File > Export > Playable mod for Launcher wordt de speelbare variant gecontroleerd. De bewerkbare projectversie kan dezelfde extensie .dw1mod hebben. Een losse bewerkbare kaart gebruikt .dw1map.

## Praktijktest met de eigen Amerikaanse disc

De eerder vastgelopen situatie is in een afzonderlijk Wine-profiel opnieuw opgebouwd met de oude testwerkmap, de nieuwere spelbron en een bestaande testsessie. De aangepaste editor bewaarde de 900 bestanden van de vorige bouwmap byte voor byte. Hij maakte een nieuwe werkmap aan en controleerde de opgeslagen kaarten. In circa 14 minuten stond de speler in Cedar Path. Bewegen en afsluiten brachten de gebruiker terug naar de editor.

De editor maakt bij een gewijzigde bron zo nodig zijn tijdelijke testgeheugenkaart en testback-up opnieuw aan. De oude bouwmap is geen back-up van die testsessie. De test gebruikte geen persoonlijke voortgang. De code voor de gewone launcheropslag is niet gewijzigd. Een volgende start in R18 hergebruikte het controlepunt en de voorbereide bestanden. De eigenlijke spelfase duurde 7,38 seconden, plus ongeveer een minuut voor de controles.

De eerste installatie en export van Brook Path zijn eerder uitgevoerd met R13. In R14 is de mod met de launcher gestart en is tweemaal heen en weer gereisd tussen Native Forest en Brook Path. De controles voor een speelbare mod en het ondersteunde kaartformaat zijn in deze reeks intact gebleven. Een bestaande mod reserveerde kaartnummer 256. De wizard koos voor een nieuwe kaart correct 257. De bijbehorende test vergelijkt nu het eerste vrije nummer met de wizard, het opgeslagen project en de heropende kaart.


**Voorgrond en camera.** De wizardcontrole volgt nu de zichtbare lagen via Layers > Artwork, controleert de voorbereide PNG inclusief transparantie en vergelijkt de camerastand met de gekozen bron na aanpassing aan het kaartformaat. De kaartgrenzen en de startplek worden ook in de gecompileerde kaart gecontroleerd. De tijdslimieten voor drie diagnostische proeven zijn onder Wine verhoogd wegens de tragere bestandscontroles. De instellingen van het spel blijven gelijk.


## Scriptcontrole en overgangen

Voor elk van de 241 originele kaarten is een leeg bewerkingsproject gecompileerd. Elk resultaat kwam byte voor byte overeen met de ingelezen kaart. De editor herkende 446 directe overgangen, 297 losse aankomstpunten en 12 speciale of scriptgestuurde overgangen. Alle directe bestemmingen verwezen naar een geladen kaart en een aankomstnummer van 0 tot en met 9. Of de speler daar in het spel altijd goed terechtkomt, is alleen voor de eerder gespeelde route gecontroleerd.

Bij 236 kaarten kon de editor het script voor binnenkomst lezen. De andere vijf hadden geen toegewezen script. Voor personages zijn 846 interacties uitgelezen en 143 zonder toewijzing aangetroffen. Dit controleert het lezen van de scripts. De speluitkomsten per vertakking zijn niet allemaal doorlopen.

In de Amerikaanse disc bevatten kaart 3 (Native Forest), 53 (Grey Lord’s Mansion) en 106 (Beetle Land) dubbele scriptnummers. Nummer 6 op kaart 3 en nummer 81 op kaart 53 en 106 verwijzen binnen elk van die kaarten naar twee verschillende posities. De originele scripts blijven te bekijken. De editor houdt de schrijfbeveiliging voor het bijbehorende dialoogproject aan om een onbedoelde wijziging te voorkomen.

## Windows-scenario’s onder Wine

De tabel geeft per scenario de laatst gecontroleerde versie. Een stap is een afzonderlijke controle binnen het scenario. De totalen staan los van de pakkettests en van de handmatige speelproeven.

| Onderdeel | Versie | Stappen | Uitkomst |
|---|---|---:|---|
| Startpagina, gereserveerde kaartnummers en wizard | R17 | 10 | Geslaagd |
| Beschikbaarheid van kaarten in de bibliotheek | R17 | 8 | Geslaagd |
| Objecten in het camerabeeld | R16 | 11 | Geslaagd |
| Eigen voorwerpen | R17 | 10 | Geslaagd |
| Diepte en overlappende objecten | R16 | 9 | Geslaagd |
| Velden en sjablonen van gebeurtenissen | R17 | 7 | Geslaagd |
| Gebeurtenissen en dialoogkeuzes | R17 | 11 | Geslaagd |
| Bewerkingen op eigen kaarten | R19 | 14 | Geslaagd |
| Voorgrond bewerken | R22 | 31 | Geslaagd |
| Voorgrond bij het maken van een nieuwe kaart | R28 | 12 | Geslaagd |
| Vertakkingen in de scriptgraaf | R17 | 10 | Geslaagd |
| Grote scriptgrafen | R17 | 8 | Geslaagd |
| Eilandweergave | R17 | 11 | Geslaagd |
| Vensters en panelen herstellen | R19 | 8 | Geslaagd |
| Navigatie tussen kaarten en koppelingen | R19 | 17 | Geslaagd |
| Herhaald openen en teruggaan | R17 | 7 | Geslaagd |
| NPC-projecten | R17 | 10 | Geslaagd |
| Objectprofielen | R17 | 13 | Geslaagd |
| Bronbestanden en hulpmiddelen | R17 | 12 | Geslaagd |
| Ruimtescripts | R17 | 11 | Geslaagd |
| Verschijnpunten, vijanden en tijdstippen | R18 | 6 | Geslaagd |
| Gespecialiseerde gereedschappen | R17 | 16 | Geslaagd |
| Visual Composer en referentieweergave | R20 | 14 | Geslaagd |
| Dialoog en uitbreiding met de testdisc | R17 | 2 | Geslaagd |
| Bewerkingen op originele kaarten | R19 | 14 | Geslaagd |
| Originele scripts en dialoog | R19 | 4 | Geslaagd |
| Weerweergave in de editor | R20 | 6 | Geslaagd |

27 van de 27 scenario’s slaagden, samen goed voor 292 controles.

## Controles op R28

De 97 geautomatiseerde testuitvoeringen omvatten 4 padtests, 17 herstel- en eigendomscontroles, 9 pakkettests, 3 launchertests, 4 disctests en 15 interfacetests op elk van vier schaalfactoren. De interface is gecontroleerd op 100%, 125%, 150% en 200%. De disctests laden alle 241 beschikbare originele kaarten en hun beschikbare achtergronden. Dit is geen speeltest van alle 241 kaarten.

In R28 opende ik Cedar Path met Play, bewoog de speler en keerde terug naar dezelfde kaart in de editor. De statusbalk meldde dat het testspel gesloten was. Het log bevestigde het hergebruik van controlepunt 10. De spelfase tot de bevestigde kaart duurde 6,76 seconden. De totale wachttijd vanaf Play lag in deze omgeving rond 50 seconden. Een eerdere start op R20 met andere tests op de achtergrond duurde ongeveer anderhalve minuut.

Alle 27 scenario’s sloten hun taken en vensters af. De 23 scenario’s met spelbestanden bevestigden dat de 818 ingelezen bestanden ongewijzigd bleven. De vier overige scenario’s gebruikten synthetische gegevens. In R28 slaagden de twaalf stappen voor de wizard, inclusief het verwijderen van één testkaart terwijl het voorbeeld nog laadde. Na één bevestiging bleven de twee andere testkaarten behouden.

De duurtest op R17 wisselde 100 keer van selectie in de galerij en opende 25 originele en 25 eigen kaarten. Er bleven na de terugkeer geen oude editorpagina’s over. Na de eerste tien openingen bleef het aantal Qt-objecten op 461 en het aantal threadpools op acht. Het door Wine gerapporteerde resident geheugen schommelde toen tussen ongeveer 390 en 438 MiB. Wine rapporteerde nul voor privégeheugen en handles. Die metingen zijn niet bruikbaar om een geheugenlek op een gewone Windows-installatie uit te sluiten.

De losse Visual Composer is zowel via de ontwikkelroute met technische rasterinstellingen als via een bestaand rasterproject getest. De ontwikkelroute telde 13 controles. Het Windows-pakket houdt die technische instellingen verborgen. De pakkettest controleert die beperking, opent een opgeslagen raster en controleert onder meer plaatsen, opslaan, exporteren, opnieuw inlezen, herstel na een geweigerde opslag en alle zes referentieweergaven.

## Herkomst en grenzen

De build controleerde alle 6.812 runtimebestanden tegen de originele inventaris. De twee lokaal geïmporteerde spelmappen telden ieder 818 identieke bestanden. Het pakket bewaart de 19 bestaande mediabestanden van Test 2. De 12 knopafbeeldingen komen van Forest met de bijbehorende MIT-licentie. Er zijn geen AI-afbeeldingen toegevoegd.

De tests draaiden op Linux met Wine 10 en met Python 3.12 en Qt. Uitvoer op een echte Windows 10- of 11-installatie en geluidsweergave zijn niet bevestigd. In de eerdere game-intro was kort een grafische storing aan de bovenrand zichtbaar. De weerweergave in het spel zelf, alle scriptcombinaties en een lange praktijktest met nieuwe gebruikers blijven open. Deze build is een testversie.

SHA-256 van het Windows-pakket

`3193a5e45e878b8ee71892d056da614bb8c0a6e943cb05800c7d6473054c14c1`
