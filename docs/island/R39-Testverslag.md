# DW1 Studio R39 · Kaart en eigenschappen op een klein scherm

Pak de Windows-ZIP uit in een nieuwe schrijfbare map. Start **DW1 Launcher.exe** en kies **Map Maker**. Maak voor belangrijke projecten een reservekopie. R39 gebruikt dezelfde projectindeling als R38. Voor deze vensterwijziging hoef je mods niet opnieuw te exporteren. Voor de eerdere correctie van ontbrekende personages blijft het [advies voor bestaande mods](R38-Testverslag.md) gelden.

## De bediening

Onder 910 logische pixels editorbreedte zet R39 **Scene and assets** boven **Inspector** in één kolom rechts. Versleep de scheiding om meer plaats te geven aan de lijst of de eigenschappen. Op een breed scherm staan beide panelen weer aan weerszijden van de kaart.

| Taak | Bediening op de kaart |
| --- | --- |
| Scène en objecten tonen of verbergen | Ctrl+1 |
| Eigenschappen tonen of verbergen | Ctrl+2 |
| Alle ruimte voor de kaart gebruiken | Sluit beide panelen |
| Indeling herstellen | **Panels → Reset layout** of Ctrl+K en zoek **reset layout** |
| Eigenschappen geopend houden | **Panels → Keep inspector open** |

De toetsen en zoekresultaten gebruiken de bestaande menuacties. Er zijn geen nieuwe knoppen of illustraties toegevoegd. De grens van 910 pixels is gekozen om minstens 390 pixels voor de kaart te laten bij twee zichtbare panelen. De weergave voor kleine schermen bewaart de horizontale breedtes voor een breed venster apart. De hoogteverdeling van de gestapelde panelen wordt niet als persoonlijke voorkeur opgeslagen.

## Vensters en bediening

De tabel geeft de gemeten breedte van de kaart in logische pixels met een echte originele kaart in de Qt-editor. De vermelde schermformaten zijn de maten van de virtuele schermen.

| Scherm | R38 met twee panelen | R39 met twee panelen | R39 met beide dicht |
| --- | ---: | ---: | ---: |
| 800 × 800 | 284 | 472 | 782 |
| 860 × 650 | 344 | 532 | 842 |

- De Windows-editor onder Wine slaagde op beide kleine schermen en op 1440 × 900 voor alle acht stappen van de indelingstest. De test controleert echte modelvoorbeelden, de beschikbare ruimte, opslag van de horizontale breedtes en herstel in een tweede venster. Een extra Qt-proef hield een leestaak open. Beide kleine schermen wachtten bij afsluiten tot die taak klaar was.
- Met Qt testte ik de menu’s via muisklikken op beide kleine schermen. De nieuwe toetsentest in de broncode doorliep negen controles per scherm op 800 × 800, 860 × 650, 926 × 720 en 1440 × 900. De vier opdrachten voor de panelen stonden elk één keer in de zoekresultaten.
- Ik testte apart 18 breedtewissels, een reeks met ingeklapte panelen en 24 breedtewissels rond de omschakeling. Bij 910 pixels editorbreedte bleef 402 pixels over. Bij 909 pixels stonden de panelen boven elkaar. Na terugkeer naar het brede venster waren de panelen bereikbaar.
- De standaardproef voor eigen kaarten opent zelf een groot venster. Voor de twee extra proeven beperkte ik het venster tot 784 × 760 en 844 × 610. Beide doorliepen alle 14 stappen met echte kaartdata. Daaronder vallen een NPC en een voorwerp verplaatsen, het startpunt wijzigen, ongedaan maken en opnieuw uitvoeren, een vertakte interactie, opslaan, heropenen en een wijziging van buitenaf beschermen.

## Profielen voor gevechten

Op de Amerikaanse testdisc vond ik 370 startprofielen voor 51 verschillende modelnummers. De nieuwe broncontrole importeert een lege eigen kaart in een tijdelijke bibliotheek per rol. Elk profiel wordt afzonderlijk toegepast. De controle vergelijkt de rol, het model, deelname aan het gevecht en het hele profiel met de gekozen gegevens. Daarna slaat ze de kaart op, opent ze die opnieuw en vergelijkt ze het personage en de scriptkoppeling.

Alle 370 profielen doorliepen de controle als **Enemy** en als **Boss**. De 740 combinaties werden ook op een kopie van een bestaand project gecontroleerd. De proeven betreffen bewerkingen en opslag. Het daadwerkelijke verloop van elk gevecht in het spel is hiermee nog niet getest.

## Functies en bewijs

| Onderdeel | Wat is gecontroleerd | Grens van deze controle |
| --- | --- | --- |
| Originele kaarten | R39 doorliep de 241 originele werkruimtes, de compiler, koppelingen en de bibliotheek. De Windows-proef van een originele kaart haalde 14 stappen. | De volledige wijziging en herimport van één tegel op elke kaart is uitgevoerd op R38. |
| Eigen kaarten | R39 haalde in de Windows-proef 14 stappen. Tien uitwisselingstests controleerden onder meer versies, dubbele namen en conflicten. | De tegelproef binnen de uitwisseling gebruikte deze ronde vijf originele kaarten. |
| Verschijnpunten | De Windows-proef haalde zes stappen. Controle van personages, tijdstippen, statistieken en beloningen in de editor. | De spelproeven voor voorwerpen en dagdelen staan in [R33](R33-Testverslag.md). |
| Scripts en gesprekken | Zeven gesprekstests en twee tests van originele dialoog. De catalogus telt 4.227 tekstvakken in 225 kaartcontexten. R39 testte een tekstbewerking per beschikbare context. | Alle 4.227 bestandsbewerkingen zijn eerder gecontroleerd op R38. De speluitkomst van elk script blijft onbewezen. |
| Navigatie | 60 rondes langs 14 gereedschappen zonder disc. De 840 wissels en 840 zoekopdrachten slaagden. Na elke ronde bleven vier pagina’s en 266 widgets over. | Het openen van kaarten met spelbestanden is afzonderlijk gemeten. |
| Opslag en herstel | 22 hersteltests plus heropenen en uitgesteld afsluiten. De bewerkbare kaart en het project zijn afzonderlijk gecontroleerd. | Geen simulatie van iedere stroomstoring of bestandssysteemfout. |
| Export en installatie | Alle 180 modelnummers opnieuw getoetst, inclusief de 53 alternatieve modelnummers. De speelbare exportcode is sinds R38 onveranderd. | De laatste volledige reis met installatie, gesprek, opslaan, herstart en terugreis staat in [R38](R38-Testverslag.md). Die spelreis is in R39 niet herhaald. |

De dubbele scriptnummers zijn opnieuw nagegaan. Op kaart 3 wijst sectie 6 naar posities 1182 en 1246. Op kaart 53 wijst sectie 81 naar 410 en 630. Op kaart 106 wijst sectie 81 naar 34 en 2532. De posities zijn relatief aan elk script. Bewerking via de dialoogprojecten blijft op die drie kaarten geblokkeerd.

## Langere navigatieproef

De Windows-editor onder Wine selecteerde 100 keer een kaart en opende 50 keer de editor, even vaak in de originele als de eigen kaartenbibliotheek. Deze proef hergebruikt testkaarten. Ze meet in- en uitzoomen, selecteren, voorbeelden op andere tijdstippen en weer sluiten. Na de eerste tien openingen bleef er bij de metingen geen gesloten editorpagina achter. Het gemeten werkgeheugen varieerde van 390,0 tot 438,0 MiB. Dit valt binnen de toegestane variatie van 64 MiB. Het geheugen nam nog toe. Een blijvende stabilisatie is daarmee niet aangetoond.

Over R37, R38 en R39 zijn 27 verschillende Windows-scenario’s met in totaal 292 controles geslaagd. Voor het overzicht telt per scenario de meest recente geslaagde versie. Daarvan zijn vijf scenario’s met 49 controles opnieuw op R39 uitgevoerd, twaalf op R38 en tien op R37. De extra schermproeven tellen hierin niet dubbel.

## Pakket en regressie

De 102 regressietests slaagden, inclusief vier schermschalen van 100 tot 200 procent. Daarnaast slaagden acht titeltests, zeven voorwerptests en de hierboven genoemde gesprekstests. De zelfcontrole vond 72 modules en 798 hulpmiddelen. Alle 6.812 runtimebestanden zijn gecontroleerd. De editor was na herbouw byte voor byte identiek. De twee lokale bibliotheken bevatten elk dezelfde 818 bronbestanden. BIN en CUE kwamen na afloop overeen met het aangeleverde archief. De testdisc, privéprojecten, spelstanden, testbeelden en mods zijn buiten beide ZIP-bestanden gehouden.

## Wat nog niet is aangetoond

De Windows-programma’s draaiden onder Wine. Aanvullende tests draaiden op Linux met Python en de Qt-modules uit de Windows-editor. Installatie op fysieke Windows 10- en 11-machines, hoorbaar geluid, een urenlange gebruikerssessie en alle combinaties van gevechten, tijdvensters, scripts en kaartovergangen zijn niet volledig geverifieerd. De eerder gemelde korte beeldstoring tijdens de intro en compilerwaarschuwingen blijven open. De beperkingen voor kaarten met meerdere vloeren, aangepaste gevechten en niet-ondersteunde exports in de meegeleverde handleiding blijven gelden. Dit is een privétestversie.

SHA-256 van het Windows-pakket

`82dd607576b9d0f5b71346e100f4013ab8554ca4b3ee0affe439da61d53e63a2`
