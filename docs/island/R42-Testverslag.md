# DW1 Studio R42 · Vluchten uit gevechten

Pak de Windows-ZIP uit in een nieuwe schrijfbare map. Open **DW1 Launcher.exe** en kies **Map Maker**. Houd je eigen ondersteunde Amerikaanse spelbestanden en een reservekopie van je projecten beschikbaar.

## Instellingen voor de kaartmaker

Kies een Enemy of Boss op een eigen kaart. Selecteer zo nodig eerst **Starting settings**. Open **Statistics and drops… → Statistics → Run from battle**. Kies **Allowed** om vluchten toe te staan of **Blocked** om het te verhinderen. Sla de wijzigingen op. De keuze verandert de verschijnregels van de andere personages niet.

**Solo boss** houdt andere Digimon van de kaart en blokkeert vluchten. De keuzelijst is dan vergrendeld. Zet je Solo boss in hetzelfde venster aan en weer uit, dan komt je vorige keuze terug. Een opgeslagen soloprofiel bewaart geen afzonderlijke keuze voor de gewone vorm. Als je zo’n profiel opnieuw opent en Solo boss uitschakelt, kijk dan voor het opslaan of de standaardkeuze **Allowed** past.

## Twee afgebroken speltests

Een ouder Boss-project doorstond het opslaan en openen. Bij **Play** verscheen alleen een algemene startfout. De uitleg stond in de technische details. R41 toont direct waar je de verschijnregels kunt bijwerken. Kies de bewuste tegenstander in **Scene**, gebruik **Use spawn settings** of **Update spawn rules**, controleer **Spawn rules** en sla opnieuw op. Ik heb dit met de proefkaart gedaan. De bewaarde oude NPC-lijst kwam overeen met de controlesom in de herstelmap. Een tweede omzetting op een kopie leverde exact dezelfde nieuwe gegevens op.

Tijdens de volgende voorbereiding wijzigde een tweede proef het opgeslagen profiel op diezelfde testkaart. De controle op gelijktijdige wijzigingen stopte het starten. R41 meldt nu dat de kaart of Player Spawn intussen veranderd is en adviseert de actuele gegevens te heropenen en te controleren. De oorspronkelijke diagnostiek blijft beschikbaar. Ik heb de tests daarna gescheiden en het profiel opnieuw gecontroleerd.

## Annuleren en opnieuw starten

R41 liet twee opties om te annuleren zien. De bovenste zat in de vergrendelde werkbalk. Twee pogingen daar hadden geen effect. De onderste knop stopte de voorbereiding op een veilig moment. In R42 verdwijnt de onbruikbare optie tijdens de vergrendeling. De bestaande knop **Cancel test (Alt+C)** onder de kaart is ook met het toetsenbord bereikbaar.

In de Windows-versie van R42 heb ik de voorbereiding met Alt+C gestopt. **Play** kwam terug. Ik startte dezelfde opgeslagen kaart opnieuw. Play meldde dat het de voorbereide bestanden gebruikte. Vanaf het aanklikken tot de bevestigde start op kaart 256 duurde het ongeveer 63 seconden. Voor een nieuwe build van deze kaart was eerder ruim tien minuten nodig. De tijden komen uit een gedeelde testomgeving met andere lopende controles. De 100 gecontroleerde projectbestanden waren zowel na het annuleren als na terugkeer uit het spel identiek. Tijdelijke vergrendelingen en de voorbeeldcache vielen buiten die vergelijking.

## Boss Trial in het spel

Ik gebruikte een kopie van een eigen lege kaart en het originele startprofiel van Goburimon, model 80. Deze Boss heet in de editor Gatekeeper. Solo boss stond uit en vluchten was geblokkeerd. Het was de enige tegenstander op kaart 256. De eerste succesvolle speltest begon in de al geopende R40-editor. De herhaling startte vanuit de verpakte R41-editor.

In de eerste proef verscheen de tegenstander op (−550, 0, −50). F3 toonde de naam Gatekeeper. Het gesprek gebruikte de soortnaam Goburimon en de tekst “No retreat. Defend the gate!”. De spatie na de punt oogt in het spel erg smal. De gecodeerde spatie staat wel in het script. De vluchtopdracht was niet selecteerbaar. Ook na meerdere pogingen bleef **Your Call** geselecteerd.

Na de overwinning liet het beloningsscherm 321 Bits zien. Het spelersmenu bevestigde dat bedrag. De maxima en eigenschappen van Agumon kwamen overeen met de aangekondigde winst.

| Eigenschap | Voor | Na |
| --- | ---: | ---: |
| HP | 800 | 800 |
| MP | 600 | 603 |
| Offense | 80 | 81 |
| Defense | 60 | 62 |
| Speed | 70 | 71 |
| Brains | 70 | 71 |

F3 telde na de overwinning twee personages op dezelfde kaart. Er lag een voorwerp op de grond. Na het oppakken toonde de inventaris één Meat. Dit bevestigt één uitkomst. Een exacte kansverdeling voor buit is nog niet onderzocht.

In het Windows-venster van R41 heb ik **Allowed** gekozen en opgeslagen, het venster heropend en de vergrendeling met Solo boss bekeken. Daarna heb ik Solo boss weer uitgezet, **Blocked** gekozen en opgeslagen. Na normalisatie van de Windows-regelafbrekingen kwam de hele NPC-lijst byte voor byte overeen met de eerste proef.

De nieuwe controle in **verify_encounter_map.py** leest een voorbereide kaart voor één stilstaande tegenstander met de kaartlezer uit de editor. Bij Gatekeeper zijn de huidige en maximale HP 165 en de huidige en maximale MP 1.500. De andere waarden zijn 25, 100, 60 en 50 voor de vier eigenschappen en 321 Bits. Ook het model, de positie, de kijkrichting, de vier aanvalsvakken en de bijbehorende gewichten kloppen. De HP van de tegenstander zijn in het spel alleen als balk zichtbaar. Veertien gerichte wijzigingen op tijdelijke kopieën werden door de controle afgewezen.

Bij de tweede proef met R41 begon de speler met 0 Bits en een lege inventaris. De MAP, TFS, het script en de contactgegevens waren identiek aan de eerste proef. Na de overwinning stond de teller op 321 Bits. Offense bleef volgens zowel het beloningsscherm als het statusmenu op 80. Bij de overige vijf eigenschappen was de winst gelijk aan de eerste proef.

In R42 startte dezelfde kaart na de annulering. Ook hier bleef **Your Call** geselecteerd bij de vluchtpoging. De teller stond na de overwinning op 321 Bits. Het statusmenu liet achtereenvolgens 801, 603, 81, 62, 71 en 70 zien. Dat komt overeen met de in deze proef aangekondigde groei. Na het oppakken van de buit stond één Meat in de inventaris. In alle drie de gevechten bevestigden de logboeken het model, de positie, resultaat 1, herstelde selectie en twee overblijvende personages op dezelfde kaart.

## Geluid

Een virtuele stereo-uitgang mat het signaal en bewaarde uitsluitend getallen over het niveau. Een controle met stilte gaf nul. In de derde sessie hadden 912 van de 921 meetblokken een meetbare signaalsterkte. In alle drie de proeven bereikte het signaal af en toe de grenswaarden van het meetbereik. Dat vraagt een luistertest op een echte uitgang. De meting zegt niets over de juiste klank, eventuele vervorming of de keuze van een specifiek geluid.

## Resultaten op R41 en R42

- In de tussenversie R41 zijn voor 51 modellen alle 370 originele startprofielen als Enemy en als Boss op een testkaart opgeslagen en opnieuw geopend. Alle 740 combinaties behielden de gegevens en de scriptkoppeling. In R42 is de controle herhaald voor één profiel per model en per rol, samen 102 combinaties. Het gaat hier om bewerken en opslaan.
- De test van het echte statistiekvenster op twee tijdelijke kaarten controleerde beide rollen, annuleren, de Solo boss-vergrendeling, de keuze na uitschakelen, opslaan, ongedaan maken, opnieuw uitvoeren en heropenen. Ik controleerde ook de bediening met de pijltjestoetsen bij 100%, 125%, 150% en 200% met een scherm van 1600 × 1000 pixels. Bij 200% is verticaal scrollen nodig voor de onderste rijen.
- Op R42 slaagden 102 regressietests, zeven tests van Play-voortgang en foutmeldingen, zeven gesprekstests, acht titeltests en zeven voorwerptests. Bij 1.648 meldingen uit 54 lokale werklogboeken verloor het paneel geen eerder bevestigde telling binnen dezelfde bouwfase.
- R41 doorliep alle 27 interactieve scenario’s onder Wine met 292 controles. Daaronder vallen originele en eigen kaarten, vensterherstel, spawnpunten, scripts, gebeurtenissen, vertakkingen, eigen voorwerpen, projecten met NPC’s, bronnen en de visuele editor. Tussen R41 en R42 veranderde binnen de editor alleen het voortgangspaneel. In R42 zijn vier scenario’s opnieuw doorlopen, met 42 geslaagde controles van paneelherstel, spawnpunten en originele en eigen kaarten.
- De zelfstandige controle verifieerde 72 modules en 798 hulpmiddelen. De pakketcontrole verifieerde 6.812 runtimebestanden. Herbouw van de editor gaf byte voor byte dezelfde uitvoer.

Twee experimentele proefscripts die een extra wachtronde voor annulering midden in een kaartbewerking invoegden, faalden op slepen of selectie. Tijdens die extra ronde ging het onderliggende scenario al verder. Ik heb die proeven buiten de telling gehouden. De afzonderlijke annuleringstest, de daadwerkelijke annulering in de Windows-app en de ongewijzigde scenario’s voor kaartbewerking slaagden.

## Wat nog openstaat

- De navigatieproef in de Windows-editor onder Wine omvatte 100 selecties en 50 geopende kaarten, gelijk verdeeld over originele en eigen kaarten. Bij opening 10, 30 en 50 telde de meting telkens 462 Qt-objecten en nul achtergebleven editorpagina’s. Het resident geheugen bedroeg respectievelijk 391,71, 414,97 en 439,54 MiB. Dit verdient verder onderzoek. De meting bewijst geen geheugenlek en ook geen stabiliteit over een hele werkdag.
- De spelproeven onderzochten één Boss met een aangepast profiel. De volledige verzameling combinaties van modellen, beloningen, tijdvensters, groepsgevechten en scripts is niet in het spel doorlopen. De drie dubbelzinnige scriptsecties van originele kaarten blijven beschermd tegen onbedoeld overschrijven.
- De compiler meldde waarschuwingen in onder andere de meegeleverde beeldbibliotheek en de code voor originele personages. De builds zijn voltooid. De gevolgen van die waarschuwingen en de eerder gemelde beeldstoring tijdens de intro zijn nog niet vastgesteld. De Windows-binaries zijn getest onder Wine. Een fysieke Windows 10- of 11-machine en een hoorbare uitgang zijn nog nodig voor een volledige beoordeling.
- De reis met installatie, spelen, opslaan en hervatten via de launcher staat in het [verslag van R38](R38-Testverslag.md). Deze ronde gebruikte Play in Map Maker. De start via de launcher met een nieuw geëxporteerde Boss-kaart is hiermee niet aangetoond.
- De twee lokale spelbibliotheken bevatten dezelfde 818 bronbestanden. BIN en CUE kwamen na de proeven overeen met het aangeleverde archief. De pakketten bevatten geen testdisc, privékaart, opgeslagen spel of schermafbeeldingen van deze spelproeven.

SHA-256 van het Windows-pakket

`8ae051266b3e64313e9a94eb0a28e1563ab2044a0d0b8ecc90c6ed56fa9fd655`
