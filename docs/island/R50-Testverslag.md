# DW1 Studio R50 · Dubbele scriptingangen bekijken

Pak de Windows-ZIP uit in een nieuwe schrijfbare map. Open **DW1 Launcher.exe** en kies **Map Maker**. Gebruik je eigen ondersteunde Amerikaanse spelbestanden. Bewaar een reservekopie van je projecten. Deze versie is voor privégebruik.

## Wat je nu kunt doen

Op drie originele kaarten verwijst één sectienummer naar twee plaatsen in hetzelfde script. Vroeger kon je alleen de eerste ingang bekijken. Je kunt nu wisselen tussen de twee ingangen. De editor laat de originele scripts en je project ongemoeid.

| Kaart | Zo open je de vergelijking | Eerste ingang | Tweede ingang |
| --- | --- | ---: | ---: |
| 3 · Native Forest · Upper path | Selecteer het tweede personage in **Scene**, open **Conversation** en kies **Compare entries…** | 7 stappen | 7 stappen met verschillen |
| 53 · Grey Lord’s Mansion | Kies **Tile Events → 81 · Interact → Compare entries…** | 19 stappen | 1 stap |
| 106 · Beetle Land | Kies **Tile Events → 81 · Interact → Compare entries…** | 55 stappen | Dezelfde 55 zichtbare stappen |

Gebruik de keuzelijst boven het schema. Met de pijltjestoetsen wissel je van ingang. De toelichting bij de items geeft de positie in het script. **Return to map** brengt je terug bij het gekozen personage of de tegelgebeurtenis. De nummers van tegelgebeurtenissen staan vooraan in de lijst, zodat bijvoorbeeld 81, 82 en 83 op een smal scherm te onderscheiden zijn.

De vergelijking laat zien welke stappen de lezer vanaf elke plek kan volgen. Op Beetle Land komt de tweede route na het volgen van sprongen bij dezelfde zichtbare stappen uit. De proef bepaalt niet welke ingang het spel zelf gebruikt. Beide weergaven zijn alleen-lezen. De dialoogprojecten met dubbele nummers blijven tegen schrijven beschermd.

## Controle van de nieuwe functie

De editor leest de eerste ingang zoals voorheen. Om de tweede te bekijken geeft hij alleen dat indexrecord een vrij nummer in een tijdelijke kopie in het werkgeheugen. De instructies en hun posities blijven gelijk. Verwijzingen naar het originele nummer blijven naar de eerste ingang gaan. Bij onvoldoende informatie blijft de gewone weergave beschikbaar.

- De afzonderlijke indexproef wees onder meer een afgebroken index, een derde vermelding, een herhaalde positie en een positie buiten de gegevens af.
- Ik opende de drie originele kaarten met de verpakte R50-modules onder Linux en Qt. Op 880 × 675 wisselde ik twintig keer per kaart met de pijltjestoetsen. Alle 60 vorige weergaven waren na het wisselen vrijgegeven. De kaart bleef ongewijzigd. De eerdere weergave kwam telkens terug met dezelfde gegevens.
- Bij de gewone bediening controleerde ik de zichtbaarheid van de keuzelijst, het ontbreken van een bewerkbare grafiek en de geblokkeerde gebeurtenisexport. Bij een ander personage verscheen weer **Advanced…**. Na terugkeer bleven de gekozen rij en de twee originele scriptbestanden behouden.
- Een vroege controle eindigde terwijl een onnodig gestart editorvenster nog een leesopdracht uitvoerde. Ik heb de tests zonder venster gescheiden van die met een venster. De test met een venster wacht nu op het afronden van de taken en op het sluiten van het venster.

## Wat de disccontrole bewijst

De oude opdracht `vanilla-disc` droeg de naam van een exporttest. Het log bevatte alleen bewijs dat een originele interactie te bekijken was en dat een inactief concept kon worden toegevoegd, gewijzigd en verwijderd. De oude opdracht voor een spelkopie is verborgen in deze editor. De eerdere geslaagde melding is geen bewijs van een gemaakte spelkopie. Speelbare kaarten exporteer je via **File → Export → Playable mod for Launcher…**.

De nieuwe controle vergelijkt de bestanden uit de import met de gegevens op de disc. Voor 814 bestanden leest ze de bestandsinhoud uit de gegevenssectoren. Voor vier videobestanden controleert ze de volledige ruwe sectoren van 2.352 bytes. De controle bewaart geen nieuwe kopie van de disc. In afzonderlijke negatieve tests werden drie gesimuleerde afwijkingen in de controlesommen en een ontbrekende import afgewezen.

## Langdurig kaartwisselen

De oorspronkelijke Windows-duurtest beoordeelde het verschil tussen de hoogste en laagste waarde voor privégeheugen vanaf de tiende opening. Wine gaf bij elke meting nul terug. De nieuwe controle in **verify_interactions.py** gebruikt dan de gemeten omvang van het werkgeheugen (RSS) en vermeldt de telwijze. Als de cijfers ontbreken of deels nul zijn, faalt de controle. De limiet blijft 64 MiB. Bij herbeoordeling van de Windows-proef op R45 was het verschil over openingen 10 tot en met 50 gelijk aan 48,19 MiB.

Voor een langere meting heb ik de verpakte modules van R47 onder Linux met Qt gebruikt. Ik heb de navigatieproef uitgebreid naar honderd openingen en apart gemeten wat er gebeurt als het systeem vrijgegeven geheugen terugneemt. Deze cijfers zijn niet rechtstreeks vergelijkbaar met het Windows-programma onder Wine.

| Kaartopeningen | Werkgeheugen in MiB | Na teruggeven van vrije ruimte in MiB | Qt-objecten in het venster | Achtergebleven editorpagina’s |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 327,29 | 286,85 | 462 | 0 |
| 50 | 345,70 | 301,13 | 462 | 0 |
| 100 | 349,75 | 313,83 | 462 | 0 |

De proef maakte honderd galerijselecties en opende afwisselend vijftig keer een originele kaart en vijftig keer een eigen kaart. Bij alle tien meetpunten waren er 203 widgets, nul achtergebleven menuacties en nul losse regels in de objectenlijst. Alle 818 bronbestanden bleven intact.

De meting zelf hield ook verwijzingen vast. In een afzonderlijke Qt-proef veroorzaakte het tellen vanuit het hoofdvenster na vijftig sluitingen vijftig oude verwijzingen naar tekstkaders en vijftig naar selectiemodellen. Na sluiting van dat venster waren ze weg. Bij het tellen vanaf het tijdelijke onderdeel bleven ze niet achter. Een andere proef vond ook extra verwijzingen bij vertraagde oproepen van de duurtest. Deze uitkomsten verklaren een deel van de meetgegevens. Ze bewijzen niet dat de resterende geheugengroei tijdens een hele werkdag stopt.

## Praktijkproef in de Windows-app

Ik opende Grey Lord’s Mansion op 1600 × 1000 in de Windows-app van tussenversie R49 onder Wine. Ik koos **81 · Interact**, opende de vergelijking en schakelde via de lijst van 19 stappen naar één afsluitende stap. De pijl omhoog schakelde terug. **Fit graph** bracht de volledige route in beeld. Na **Return to map** was rij 81 nog geselecteerd. Op rij 82 verscheen weer **Advanced…**.

De statusbalk bleef daar nog naar sectie 81 verwijzen. In R50 staat de toelichting alleen bij de keuzelijst en is de extra melding verwijderd. Bij de herhaling van de 60 wissels met R50 controleerde ik ook dat die melding wegbleef.

Bij de interfaceproef op 125% bleef een testproces van R49 na de laatste controle hangen. Het log meldde dat de testomgeving geen nieuwe thread kon starten. Die proef tel ik niet mee. De herhaling op R50 draaide met minder gelijktijdige belasting en een aparte tijdelijke gebruikersmap per schermschaal.

## Controle van het pakket

R50 doorliep 112 regressietests. De reeks omvat 22 hersteltests, 12 tests van de koppeling en rapportcontrole, 3 launchertests, 9 pakkettests, 6 controles van de originele kaarten en 60 interfacecontroles op 100%, 125%, 150% en 200%. De herbouw van de editor gaf byte voor byte dezelfde uitvoer.

- Alle 241 originele kaarten konden geopend en zonder wijzigingen opnieuw gecompileerd worden. De uitvoer bleef byte voor byte gelijk aan de bron. Alle 446 directe bestemmingen verwezen naar een bekende kaart en een geldig aankomstnummer.
- De 36 afzonderlijke tests van tijdelijke objecten, Play-voortgang, gesprekken, titels, voorwerpen en gevechtsinstellingen slaagden. Ook de twee dialoogtests met één bewerkbaar tekstvak per toepasselijke kaart zijn uitgevoerd in tijdelijke projecten. De originele scripts bleven ongemoeid.
- De losse paneelproef doorliep negen controles. Daaronder vallen **Ctrl+1**, **Ctrl+2**, **Ctrl+K**, het herstellen van de indeling en het opnieuw openen van het venster met dezelfde instellingen.
- In de tien uitwisselingstests heb ik per originele kaart één vak begaanbaar of geblokkeerd gemaakt. Alle 241 kaarten zijn opgeslagen, heropend, geëxporteerd en geïmporteerd. De nieuwe compilatie kwam overeen met de bewerkte versie van vóór de export. Ook een eigen kaart en een bewerkbaar project zijn getest.
- De Windows-zelftest controleerde 72 modules en 798 hulpmiddelen. Alle 6.812 runtimebestanden zijn gecontroleerd. De nieuwe discvergelijking bevestigde 818 overeenkomende bestanden, waaronder vier ruwe bestanden. De controlesommen van de originele BIN en CUE bleven gelijk.

## Interactieve Windows-scenario’s

Alle 27 scenario’s hebben een geslaagde uitvoering met samen 295 afzonderlijke controles. Deze telling combineert versies. Vijf scenario’s met 41 controles zijn op de uiteindelijke R50 uitgevoerd. Het betreft de discvergelijking, de oorspronkelijke kaart, de scripts van originele kaarten, het hoofdvenster en het bewaren van de indeling. Voor de overige scenario’s zijn de meest recente geslaagde rapporten van R47 (18 scenario’s met 210 controles) en R45 (4 met 44 controles) gebruikt.

Voorgrondbewerking, de wizard voor nieuwe kaarten, de camera, dieptebestanden en het weer slaagden op R47. De vroegere proef voor een disc-export is vervangen door de controle van de werkelijke import en schrijfbeveiliging op R50. De testrunner controleert nu per rapport ook de verwachte testnaam, het aantal verschillende controles, de veilige afsluiting en bij privéproeven de ongewijzigde spelbestanden. Het oude rapport met slechts twee dialoogcontroles wordt afgewezen.

## Grenzen van de resultaten

De Windows-app draaide onder Wine. Een fysieke Windows 10- en 11-machine, hoorbare uitvoer, de eerder gerapporteerde korte beeldstoring tijdens de intro en een volledige werkdag zijn nog niet afdoende onderzocht. Niet alle combinaties van tijdschema’s, scripts, kaarten en gevechten zijn in het spel doorlopen. Voor de eerdere live proef met de launcher, de terugweg naar Native Forest en het gevecht op Gate Trial zie het [R47-verslag](R47-Testverslag.md).

De Windows-ZIP bevat geen persoonlijke spelbestanden, kaarten uit de testprojecten, mods of geheugenkaarten. Er zijn geen nieuwe illustraties of gegenereerde spelbeelden toegevoegd. De SHA-256 van het Windows-pakket is `19deb5f70d9ae44d7bb7848b91732eb3b39819a32120e309fab41c5a90f18c29`.
