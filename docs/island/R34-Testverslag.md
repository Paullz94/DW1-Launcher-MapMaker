# DW1 Studio R34 · Gesprekken en voortgang

Pak de ZIP uit in een nieuwe map. Bewaar een reservekopie van je projecten. Start **DW1 Launcher.exe** en kies **Map Maker** of druk Ctrl+M. Voor speltests is de ondersteunde Amerikaanse disc nodig. Dit is een privéversie.

## Een gesprek schrijven

Selecteer een vriendelijk personage met een eenvoudig gesprek en open **Conversation**. Bij tekst die het spel niet kan weergeven, onderstreept de editor het eerste ongeschikte teken. Je ziet de regel en kolom en waar mogelijk een vervanging. Bij ‘café’ is de suggestie bijvoorbeeld ‘e’ voor de laatste letter. Je bepaalt zelf of je die vervanging gebruikt. De tekst en de cursor blijven op hun plek. Met Escape verwerp je de hele voorlopige wijziging.

Wanneer de tekst geldig is, toont de editor het aantal dialoogpagina’s. Houd de muis boven dat aantal om de eerste drie pagina’s te bekijken. Een melding wijst je op een lege pagina of een mogelijk te brede regel. Controleer het resultaat in **Play**. De limiet van 2.000 tekens blijft gelden. Gesprekken met vertakkingen bewerk je in **Blueprint**.

Ik heb onder meer een accent, een gekrulde apostrof, een emoji, een te lange tekst, een lege pagina, een brede regel en gelijktijdige wijzigingen getest. Een verouderde versie mocht de nieuwere tekst niet overschrijven.

## Wat gebeurt er met een gekopieerd gesprek?

Ik heb met de editorfuncties een gids toegevoegd aan een kopie van een eigen testkaart. Bij het eerste gesprek controleert het script een lokale variabele, toont de begroeting en onthoudt het bezoek. Bij een volgend gesprek hoort een andere tekst.

Na opslaan en heropenen heb ik de kaart geëxporteerd en tweemaal als losse .dw1map geïmporteerd. De twee kopieën en het origineel hadden elk een eigen variabele. Zowel het lezen als het schrijven verwees binnen elke kopie naar dezelfde nieuwe variabele. Na import van het volledige bewerkbare .dw1mod-project kwam de gebeurtenis exact overeen met het origineel. Deze controles vergelijken de opgeslagen scripts. De speelproef hieronder controleert de uitvoering.

## Twee fouten in de speelproef

**De gids verschijnt niet.** Ik heb Brook Path met een vertakt gesprek om 06.00 uur gestart, eerst op R33 en daarna op R34. De editor toont River Guide links van de speler. De opgeslagen kaart bevat zijn positie en het spel laadt het script met zijn dialoog. De spelcontrole met F3 telde alleen de speler en zijn partner. Op de plaats van de gids kon ik geen gesprek beginnen. Hetzelfde gebeurde bij een extra diagnostische start. De begroeting, de voortgang in het spel en het herkennen van de speler na een terugreis zijn daardoor nog niet bewezen.

**De verkeerde titel verschijnt bij terugkomst.** Op R33 liep ik naar Native Forest en terug via uitgang 9. Het spel meldde de juiste kaartnummers 256, 0 en 256. Het toonde bij terugkomst “Grey Lord’s Mansion”. De compilatie voor deze kaart met een lokaal voortgangsscript kreeg de optie voor eigen titels mee, maar liet de titelvoorziening uitgeschakeld. Bij de eerdere speelproef met een eenvoudiger versie van dezelfde kaart werkte de titel wel.

De eerste start inclusief compilatie duurde ongeveer 11 minuten. De volgende start op R34 met dezelfde spelversie duurde ongeveer 57 seconden. Beide starts bereikten de juiste spelerpositie via snelstartslot 6. Na afsluiten verscheen Brook Path weer in de editor. Deze metingen gelden voor de testomgeving onder Wine terwijl andere controles liepen.

## Technische controles in R34

- De 102 regressietests slaagden. Daarvan gingen er 22 over herstel en foutmeldingen, 4 over bestandspaden, 3 over de launcher, 9 over het pakket en 4 over de eigen disc. De overige 60 waren 15 interfacetests op 100%, 125%, 150% en 200%. Alle 241 originele kaarten konden zonder wijzigingen byte voor byte opnieuw worden opgebouwd.
- Zes extra tests voor gesprekken, zeven voor voorwerpen en vijf voor laadtitels slaagden.
- In de Windows-editor onder Wine slaagden alle zes scenario’s. De 59 controles betroffen gebeurtenissen (11), velden (7), vertakkingen (10), ruimtescripts (11), eigen kaarten (14) en verschijnpunten (6). De drie scenario’s die de spelgegevens gebruikten, controleerden ook dat de 818 bestanden per proef ongewijzigd bleven. De andere drie werkten met kunstmatige voorbeelden.
- De zelfcontrole verifieerde 72 interfacemodules en 798 bestanden voor de speltests. De pakketcontrole controleerde ook de koppeling met de launcher en alle 6.812 runtimebestanden. Een tweede bouw van het editorbestand gaf exact dezelfde bytes. De BIN en CUE kwamen overeen met het aangeleverde archief.
- Op de originele kaarten 3, 53 en 106 hebben respectievelijk scriptsecties 6, 81 en 81 elk twee verschillende beginposities. De beveiliging tegen het overschrijven van de verkeerde dialoog blijft actief.
- De twee uitgebreide dialoogtests controleerden 4.227 verwijzingen op 225 originele kaarten, verdeeld over 2.490 unieke tekstgebieden. Na opslaan en compilatie bleven alle wijzigingen binnen het gekozen tekstvak. De tien uitwisselingstests controleerden onder meer het aanpassen van een botsingstegel en het exporteren en herimporteren van alle 241 originele kaarten.
- In de Qt-duurproef zonder spelgegevens doorliep ik 220 rondes van 14 werkruimtes, met 3.080 schermwissels en 3.080 zoekopdrachten. Na elke ronde bleven er 266 bedieningselementen en vier pagina’s over. Het resident geheugen nam tussen de eerste en laatste meting met 3,47 MiB toe.

## Wat nog openstaat

De Windows-programma’s draaiden onder Wine 10. De overige tests draaiden met de gebundelde modules via Python en Qt. Native Windows 10 en 11, hoorbaar geluid, een langdurige werksessie met een gebruiker en alle combinaties van gebeurtenissen, gevechten, weersomstandigheden en kaartwissels zijn nog niet volledig getest. Bij een eerdere duurproef met het openen en sluiten van volledige kaarten onder Wine schommelde het geheugengebruik na de eerste tien openingen tussen circa 390 en 438 MiB. De navigatieproef van deze ronde volgt een andere route en verklaart die stijging niet.

De eerder gemelde compilerwaarschuwingen in `stb_image.h` en bij `std::filesystem::u8path` en de korte beeldstoring tijdens een eerdere spelintro blijven open. Installatie en spelen via de launcher zijn eerder getest met R13 en R14. De huidige speelproef gebruikt **Play** in de editor. Het Windows-pakket bevat geen persoonlijke spelbestanden, testprojecten of opgeslagen voortgang. Er zijn geen beelden of knoppen toegevoegd.

SHA-256 van het Windows-pakket

`cdc921c2a840ff101fa46ab691df27b45b8f924873e563fbbb57ef4c541b38b4`
