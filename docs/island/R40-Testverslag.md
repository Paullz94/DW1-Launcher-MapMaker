# DW1 Studio R40 · Gevechten en voortgang bij Play

Pak het Windows-pakket in een nieuwe schrijfbare map uit. Start **DW1 Launcher.exe** en kies **Map Maker**. Houd je eigen ondersteunde Amerikaanse spelbestanden en een reservekopie van je projecten beschikbaar. De testkaart en de disc zitten niet in het pakket.

## Wat je ziet tijdens het starten

De timer bovenaan telt de hele voorbereiding. Bij langere stappen staat er onderaan hoe lang de huidige stap duurt en wanneer het laatste bericht binnenkwam. De editor kan berichten blijven ontvangen terwijl de bestandsteller stilstaat. Open **Details** om de oorspronkelijke uitvoer te lezen.

Als een compilerwaarschuwing tussen twee tellingen valt, blijft de laatst bevestigde telling zichtbaar met de aanduiding **last reported**. De editor vult ontbrekende aantallen niet zelf in. Bij een andere bouwfase of een nieuwe opdracht verdwijnt de oude telling. Meldingen voor de spelbestanden, de kaarten, de testopslag en de spelstart hebben een eigen uitleg. Ook de enkelvoudsvorm bij één model is hersteld.

In een vergelijking met dezelfde 1.410 statusregels uit 44 lokale logbestanden verloor R39 de telling bij 86 regels in achttien bestanden. Het gewijzigde paneel behield de telling in al die gevallen. De vijf nieuwe tests controleren onder meer herhaalde meldingen, annulering, herstart, geneste stappen en het wissen van oude aantallen. De programmatische aanpassing in R40 zit uitsluitend in het voortgangspaneel. De compiler en gevechtslogica zijn dezelfde als in R39.

## Praktijktest op Guard Trial

Ik importeerde een lege eigen kaart in een afzonderlijk testproject. Ik plaatste één vijand met het oorspronkelijke profiel van Goburimon, modelnummer 80, op positie (−550, 0, −50). De speler startte op (50, 0, −50). Het profiel bevat 600 HP, 1.500 MP en een beloning van 200 Bits. Vluchten is toegestaan. De contacttekst was “Stop here. Show your strength!”.

F3 toonde op kaart 256 drie personages. Het log bevestigde voor de vijand model 80, de opgeslagen positie, de gevechtsrol en plaats 2. Het spel gebruikte bij contact de soortnaam Goburimon als spreker. In de diagnostische weergave verscheen de ingestelde naam Guard. Aanvallen brachten beide partijen schade toe.

| Versie en snelheid | Handeling | Waargenomen uitkomst |
| --- | --- | --- |
| R39, normaal | Kies **Run** tijdens het gevecht | Het log bevestigde resultaat 0, herstelde selectie en vertrek naar kaart 204. De speler stond buiten bij een gebouw. |
| R40, normaal | Speel tot Agumon verliest | Resultaat −1. Het levensscherm ging naar twee harten. De speler kwam bij Jijimon terecht en het gesprek na verlies verscheen. |
| R40, ×1,5 | Controleer de nieuwe teststand en win het gevecht | Het log bevestigde de ingestelde factor 1,5. Agumon begon met drie levens, 800 HP en 600 MP. Na de overwinning was het resultaat 1. De speler kon verder lopen op kaart 256. F3 telde alleen de speler en Agumon. |

De eerste start inclusief compilatie duurde onder Wine ongeveer 10 minuten en 44 seconden. De twee volgende starts met dezelfde kaart namen elk ongeveer 51 seconden in beslag. De editor gebruikte de voorbereide bestanden opnieuw. Andere kaarten en wijzigingen in personages of scripts kunnen een nieuwe compilatie vereisen.

### Beloning na winst

Het resultatenscherm toonde 200 Bits. Ook in het spelersmenu stonden 200 Bits. De zes verhogingen zijn afzonderlijk vergeleken met het statusmenu van Agumon.

| Eigenschap | Vooraf | Verhoging | Achteraf |
| --- | ---: | ---: | ---: |
| Maximale HP | 800 | 1 | 801 |
| Maximale MP | 600 | 3 | 603 |
| Aanval | 80 | 3 | 83 |
| Verdediging | 60 | 2 | 62 |
| Snelheid | 70 | 1 | 71 |
| Intelligentie | 70 | 1 | 71 |

De levenspunten van de vijand waren na de eerste treffers al verlaagd toen de teller zichtbaar werd. De 600 HP bij aanvang zijn bevestigd in de opgeslagen instellingen. De exacte beginwaarde in het spel is niet afzonderlijk afgelezen. De vermenigvuldigingsfactor is gecontroleerd in de speluitvoer. Er is geen onafhankelijke meting van de beeldsnelheid gedaan.

De nieuwe broncontrole `verify_encounter_session.py` koppelt de modelplaats, positie, gevechtsrol en het gevechtsresultaat aan elkaar. Alle drie de spellogs slaagden. Bij de winst bevestigde de controle ook het tweede F3-moment met twee personages. Negentien foutgevallen in tijdelijke kopieën of met een verkeerde verwachte uitkomst werden afgewezen. De zichtbare tekst en beloning zijn in het spel zelf gecontroleerd.

## Geheugen en navigatie

In een aanvullende Linux-proef op de R39-modules zijn twee testkaarten afwisselend 100 keer geopend en gesloten, 50 keer per type. De test gebruikte 100 selecties in de bibliotheek. De meetcode draaide in hetzelfde proces en telde ook objecten voor diagnose. De gewone Windows-proef van 50 kaartopeningen bleef ongewijzigd.

- Na de eerste tien openingen bleven er bij de metingen 462 Qt-objecten in het venster, acht werkpools en twee voorbeelden in de cache. Er was geen gesloten editorpagina meer aanwezig.
- Het gemeten resident geheugen bij opening 50 was 336,94 MiB en bij opening 100 was het 346,58 MiB. Deze toename van 9,64 MiB bewijst op zichzelf geen geheugenlek. Een stabiel niveau over meerdere uren is nog niet aangetoond.
- De eerdere Wine-proef staat in het [verslag van R39](R39-Testverslag.md). De meetmethoden en platformen verschillen.

## Pakket en resterend onderzoek

Op R40 slaagden 102 regressietests, vijf tests van de voortgang, acht titeltests, zeven voorwerptests en zeven gesprekstests. De Windows-editor onder Wine doorliep ook de vier scenario’s voor vensterherstel, verschijnpunten, eigen kaarten en originele kaarten met samen 42 controles. De 740 combinaties van startprofielen en rollen uit R39 betroffen opslag en herstel. De drie daadwerkelijke gevechten in deze ronde gebruikten één Enemy-profiel. De overige profielen, Boss-gevechten en andere combinaties van beloningen en tijdvensters vergen aparte spelproeven.

De zelfstandige controle verifieerde 72 modules en 798 hulpmiddelen. De pakketcontrole verifieerde 6.812 runtimebestanden. Herbouw van de editor gaf byte voor byte dezelfde uitvoer. De beide bibliotheken telden dezelfde 818 bronbestanden en de BIN en CUE kwamen na afloop overeen met het aangeleverde archief. De pakketten bevatten geen testdisc, eigen mod, opgeslagen spel of schermafbeeldingen van deze spelproeven.

Dit blijft een privétestversie. De spelproeven gebruikten **Play** in de editor onder Wine. Een fysieke Windows 10- of 11-machine en hoorbare audio waren hier niet beschikbaar. Het lokale audiosysteem meldde geen standaarduitgang. De eerder gemelde beeldstoring tijdens de intro en compilerwaarschuwingen blijven aandachtspunten. De launcherreis met installatie en hervatten staat in [R38](R38-Testverslag.md). Die is in deze ronde niet opnieuw doorlopen. De drie dubbelzinnige scriptsecties uit R39 blijven beschermd.

SHA-256 van het Windows-pakket

`9d322963a42010d8513a3e8f84b2a6f13dc23088e67c66282cc287b5d2ab6673`
