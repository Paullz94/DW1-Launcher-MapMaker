# DW1 Studio R33 · Voorwerpen en speltests

Deze privéversie bevat de verbeteringen van R31 en de aanpassingen uit de tussenversie R32. Pak de ZIP volledig uit in een nieuwe map en bewaar een reservekopie van je projecten. Start **DW1 Launcher.exe** en kies **Map Maker** of druk Ctrl+M. Voor speltests is de ondersteunde Amerikaanse disc nodig.

## Wat is hersteld?

- In de eigenschappen van een voorwerp bleef de kans op een lege plek tijdens het typen achter. Bij een verandering van 70% en 30% naar 50% en 30% bleef er bijvoorbeeld 0% staan. R32 toont meteen 20%, terwijl de bewerking nog openstaat.
- Bij een totaal boven 100% zie je direct het totaal en de bovengrens. De editor blijft een ongeldige verdeling weigeren. Een fout over de percentages verdwijnt zodra je ze corrigeert. Een fout over een ontbrekende afbeelding blijft staan.
- Een uitgeschakeld punt kon ten onrechte “Nothing · 0%” tonen. De eigenschappen geven nu aan dat er niets verschijnt. Punten met alleen nulkansen en uitgeschakelde punten zijn gedimd. De aanwijzer boven een punt toont de totale kans en eventuele uren. Een tijdvenster dat over middernacht loopt vermeldt dat het de volgende dag eindigt.
- Bij te weinig schijfruimte gaf Play alleen een algemene fout. De oorzaak stond onder **Show Details**. R33 toont nu de oorzaak en de oplossing meteen. De oorspronkelijke diagnose blijft beschikbaar.

## Zo test je een tijdvenster

1. Klik met rechts op een bereikbare tegel op vlakke grond, minstens twee tegels van **Player Spawn**. Kies **Add item…**.
2. Kies één of meer voorwerpen en geef elk een kans. Eén punt levert maximaal één voorwerp per binnenkomst. De overblijvende kans levert niets op.
3. Open **Time of day** en vink **Only during these hours** aan. Het beginuur telt mee, het einduur valt buiten het venster.
4. Sla de kaart op. Kies **Play**, vink **Set start time** aan en stel de gewenste tijd in. In de 12-uursweergave is 12.00 AM middernacht en 12.00 PM de middag.
5. Start voor een ander tijdstip een nieuwe proef. De keuze wordt gemaakt wanneer je de kaart betreedt. Een al verschenen voorwerp blijft liggen tot je het oppakt of de kaart verlaat.

## Vijf starts op Clock Garden

Voor de proef heb ik een aparte eigen kaart gemaakt met acht punten. Twee punten waren altijd actief. Eén daarvan had een keuze tussen twee voorwerpen met kansen van 70% en 30%. Twee punten waren nooit actief, één door een nulkans en één door de optie **Enabled** uit te zetten. De vier overige punten waren afhankelijk van de tijd. De kaart werd als **.dw1map** in een nieuw project geïmporteerd.

| Starttijd | Versie | Actieve tijdvensters | Verwacht | Gezien |
|---|---|---|---:|---:|
| 00.00 | R33 | Nacht (21–06) | 3 | 3 |
| 06.00 | R33 | Dag (06–21) | 3 | 3 |
| 12.00 | R32 | Dag en 12–13 | 4 | 4 |
| 13.00 | R33 | Dag en 13–14 | 4 | 4 |
| 21.00 | R33 | Nacht (21–06) | 3 | 3 |

Ik heb telkens de toegepaste starttijd, kaart 257 en de startpositie gecontroleerd. De vijf proeven gebruikten hetzelfde gecompileerde spelbestand en snelstartslot 7. De voorwerpen lagen op de verwachte plekken. Om 12.00 uur verdween het voorwerp bij het oppakken van de plek met de twee keuzemogelijkheden. Om middernacht heb ik het nachtvoorwerp opgepakt en de inventaris geopend. Daar stond één sm.recovery. Na het sluiten van het spel verscheen Clock Garden opnieuw in de editor.

Deze vijf starts bevestigen de tijdvensters voor deze kaart. De verdeling van willekeurige uitkomsten over veel spelstarts is daarmee nog niet gemeten.

## Schijfruimte en herstel

Bij de eerste poging op R31 lukte het compileren, maar kon de editor het resultaat niet klaarzetten. Er was circa 1,9 GiB vrij. Na het opruimen van identieke tijdelijke kopieën kon de Windows-editor op R32 de voorbereide bestanden gebruiken en de kaart starten. De eerste geslaagde start duurde hier ongeveer vier minuten. Bij de volgende tests met dezelfde kaart en dezelfde spelversie was de wachttijd vanaf **Start test** ongeveer 35 tot 45 seconden. Andere hardware en nieuwe spelversies kunnen meer tijd vragen.

De oorspronkelijke controle verlangt ruimte voor het resultaat plus een reserve van 2 GiB op de schijf van de testbestanden. Die controle blijft actief. R33 controleert de reserve eerder wanneer een gewijzigd pakket de enige bestaande kaartversie zou vervangen. Bij te weinig ruimte kan de editor dan al vóór de compilatie stoppen. De vroege controle schat de grootte van de nieuwe bestanden niet. De definitieve ruimtecontrole kan dus nog afgaan. Bij een bruikbare bestaande versie of een onduidelijke situatie beslist de bestaande procedure.

De nieuwe foutweergave en de vroege controle zijn met nagebootste ruimtegebreken getest. Daarbij zijn ook een herbruikbare versie, meerdere versies, mislukte metingen en een ongerelateerde hoofdfout met schijfruimte in de details gecontroleerd. De echte fout trad op in R31. Ik heb de schijf voor R33 niet opnieuw vol laten lopen.

## Controles op R33

- 102 regressietests slaagden. Dat waren 22 tests voor herstel en foutmeldingen, 4 padtests, 9 pakkettests, 3 launchertests, 4 disctests en 15 interfacetests op elk van vier schaalfactoren.
- 7 extra tests voor voorwerpen en 5 voor laadtitels slaagden. De tests voor het script controleerden 552 tijdvensters op alle 24 uren, 5.151 verdelingen voor twee voorwerpen met elk van de 100 mogelijke trekkingswaarden en een combinatie van actieve en inactieve punten. De tests lezen het gecompileerde script terug en volgen de instructies voor de gekozen waarden. Ze meten de toevalsgenerator van het spel niet.
- Op de Windows-editor onder Wine 10 slaagden de 34 stappen voor een eigen kaart, een originele kaart en verschijnpunten voor personages. De drie proeven bevestigden dat de 818 bestanden per proef intact bleven. De persoonlijke BIN en CUE kwamen overeen met het aangeleverde archief.
- De pakketcontrole verifieerde 6.812 runtimebestanden, de koppeling van de editor aan de launcher en de bestaande afbeeldingen. De ingebouwde zelfcontrole slaagde. De ZIP bevat geen persoonlijke spelgegevens, testkaarten of geheugenkaarten. Er zijn geen nieuwe afbeeldingen of knoppen toegevoegd.

## Openstaande controles

De tests gebruikten Wine. Windows 10 en 11 op een echte Windows-installatie, hoorbaar geluid en langdurig geheugengebruik op Windows blijven onbevestigd. Ook de eerdere compilerwaarschuwing in stb_image.h, de waarschuwing voor de verouderde functie std::filesystem::u8path en de korte beeldstoring tijdens een eerdere spelintro zijn nog niet opgelost. Op drie originele kaarten houdt de editor de schrijfbeveiliging voor dubbelzinnige scriptnummers aan.

De proeven van deze ronde zijn uitgevoerd via **Play** in de editor. Installatie en spelen van een mod via de launcher zijn eerder getest. Niet elke combinatie van vijanden, gebeurtenissen, weersomstandigheden en vertakkingen is in het spel doorlopen. De uitgebreide eerdere resultaten staan in het verslag van R31 in de broncode. Deze versie is nog niet volledig gevalideerd voor openbare verspreiding.

SHA-256 van het Windows-pakket

`98a905cad500797bd23ece0938ff652824a5ab88888e8c41d6baa0137adc9db5`
