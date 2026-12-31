# DW1 Studio R54 · Kaartvoorbeelden en lange werksessies

Pak de Windows-ZIP uit in een nieuwe schrijfbare map. Open **DW1 Launcher.exe** en kies **Map Maker**. Gebruik je eigen ondersteunde Amerikaanse spelbestanden. Bewaar een reservekopie van je projecten. Deze versie is voor privégebruik. R53 was een interne proef.

## Objectlagen

Een eigen kaart kan originele objecten als referentie tonen. Bij het openen van de kaart las de editor voor elke zichtbare pixel de textuur en het kleurenpalet opnieuw uit. Voor elke lichtvariant herhaalde hij dat werk. R54 leest de zichtbare delen per rij, bewaart de kleuren tijdens één tekenopdracht en mengt de lagen in de oorspronkelijke volgorde. De kaartbestanden en de spelcompiler blijven ongewijzigd.

Voor de snelheidsmeting draaiden beide tekenfuncties na elkaar op dezelfde ingevoerde gegevens onder Linux. De gebruikte tussenversie bevatte exact dezelfde twee tekenmodules als de uiteindelijke Windows-versie. De oorspronkelijke module komt byte voor byte overeen met die uit R52.

| Onderdeel | R52 | R54 |
| --- | ---: | ---: |
| Mediane tijd per laagpaar | 172,02 ms | 13,16 ms |
| Totale tekentijd van 1.024 laagparen | 205,32 s | 14,47 s |

De meting omvat 241 originele kaarten, samen 512 combinaties van kaart en palet. Per combinatie zijn zowel het eerste frame als het eerste tekenbare frame gebruikt. Alle 1.024 vergelijkingen gaven identieke pixels met en zonder ondergrond en identieke aantallen getekende, verborgen en overgeslagen objecten. Er waren 29.726 getekende objecten en 76 gevallen zonder getekende objecten. Een kaart openen omvat ook andere taken, waaronder het inlezen en controleren van de bibliotheek.

De tests van het pakket controleren alle 262.144 combinaties van twee kleurwaarden en vier mengmethoden. Een aparte test controleert uitsneden aan de beeldrand, doorschijnende en onzichtbare delen, overlappende objecten, beide paletformaten en ongeldige verwijzingen. Een aanvullende lokale proef met 4.000 willekeurig samengestelde voorbeelden gaf ook telkens hetzelfde resultaat.

## Kaarten sluiten

Tijdens de vorige duurtest steeg het geheugenverbruik telkens als de editor een kaart sloot. Een kleine proef met alleen bewerkbare keuzelijsten liet zien dat Qt stijlinformatie bleef bewaren nadat de bedieningselementen waren verdwenen. De editor ruimt die informatie nu op zodra minstens tien kaartpagina’s zijn gesloten en de bibliotheek daar gelegenheid voor biedt. Bij een openstaande kaart, een laadtaak, een nog verdwijnende pagina, een menu of een modaal venster wacht de editor op een volgende sluiting.

De nieuwe test kiest in een lijst van honderd regels een regel buiten het eerste scherm. Na het opruimen zijn de selectie, schuifpositie, kleuren, tekststijl, toetsenbordfocus en het getoonde beeld gelijk gebleven. Dezelfde test controleert uitstel tijdens het openen, bewerken en sluiten van een kaart en tijdens het afsluiten van de toepassing.

## Tweehonderd kaartopeningen

Onder Linux met PySide 6.9.3 zijn dezelfde originele kaart en eigen kaart afwisselend elk honderd keer geopend. Beide versies doorliepen alle openingen, honderd selecties in de galerij en vierduizend handelingen met selecteren en zoomen. Alle 818 spelbestanden waren na afloop ongewijzigd. Bij geen enkele meting bleef een gesloten kaartpagina achter.

| Mediaan | R52 | R54 |
| --- | ---: | ---: |
| Originele kaart openen | 0,95 s | 0,96 s |
| Eigen kaart openen | 3,87 s | 2,94 s |
| Selecteren en zoomen | 3,55 ms | 3,62 ms |
| Toegewezen geheugen bij opening 11–30 | 65,10 MiB | 63,08 MiB |
| Toegewezen geheugen bij opening 181–200 | 79,96 MiB | 68,34 MiB |
| Resident geheugen bij opening 11–30 | 278,67 MiB | 282,53 MiB |
| Resident geheugen bij opening 181–200 | 290,86 MiB | 289,12 MiB |

De toename van het toegewezen geheugen tussen beide meetvensters daalde van 14,86 naar 5,26 MiB. Bij het totale residente geheugen daalde het verschil van 12,19 naar 6,59 MiB. De test gebruikt jemalloc en de verpakte editormodules met een langere proef, extra meetpunten en aangepaste telling van tijdelijke testobjecten. De duurtest zelf bewaart ook resultaten in het geheugen. De cijfers bewijzen geen vaste bovengrens voor een werkdag.

De editor ruimde in deze proef negentien keer op. De mediaan bedroeg 1,4 ms en de langste meting 2,1 ms. Voor en na alle negentien momenten bleven het getoonde beeld, de selectie, de schuifposities, de vensterafmetingen, de kleuren, de tekststijl en de toetsenbordfocus gelijk. Er waren nog andere taken actief op de testmachine. De tijden kunnen per computer en werksessie verschillen.

## Windows-versie onder Wine

De ongewijzigde Windows-app opende de originele testkaart en de eigen testkaart elk 25 keer. De proef omvatte ook honderd galerijselecties en duizend acties met selecteren en zoomen. Dit is een afzonderlijke meting van de volledige editor.

| Meting | R52 | R54 |
| --- | ---: | ---: |
| Mediane openingstijd originele kaart | 3,24 s | 3,16 s |
| Mediane openingstijd eigen kaart | 10,14 s | 8,42 s |
| Mediane tijd voor selecteren en zoomen | 5,45 ms | 5,26 ms |
| Resident geheugen bij opening 10 | 392,37 MiB | 390,89 MiB |
| Resident geheugen bij opening 50 | 440,80 MiB | 402,64 MiB |
| Verschil tussen laagste en hoogste waarde vanaf opening 10 | 51,44 MiB | 13,12 MiB |
| Achtergebleven kaartpagina’s | 0 | 0 |

De eigen testkaart opende in deze proef ongeveer 17% sneller. Wine rapporteerde nul voor privégeheugen. Het rapport toont daarom het residente geheugen van het proces. Beide versies bleven binnen de testgrens van 64 MiB verschil tussen de laagste en hoogste meting. In beide versies telde het hoofdvenster bij opening 10 en opening 50 telkens 462 Qt-objecten.

## Bewerken, herstellen en uitwisselen

- Alle 241 originele kaarten zijn zonder bewerking opnieuw gecompileerd met identieke bytes. Ook de 446 directe kaartbestemmingen zijn gecontroleerd. De aanvullende schakelaar `--all-layers` bij `verify_disc.py` herhaalt de volledige vergelijking van objectlagen. De gewone proef gebruikt vier kaarten.
- Per originele kaart veranderde de begaanbaarheid van één vak in een tijdelijke kopie. Na opslaan, heropenen, export en import gaf de compiler dezelfde kaart als vóór de uitwisseling. De tien uitwisselingstests omvatten ook een eigen kaart, projectnamen, gelijknamige projecten, een gewijzigde bestemming en herstel na het mislukken van een schrijfactie.
- De twee dialoogtests omvatten één wijziging per toepasselijke kaart in 225 kaartcontexten. Op kaarten 3, 53 en 106 bleven de dubbelzinnige scriptingangen tegen schrijven beschermd. Bij zestig wissels tussen die ingangen bleven geen oude grafiekvensters achter.
- De proef met een tijdelijke eigen kaart en een originele kaart controleerde het koppelen en losmaken van uitgangen vanuit beide richtingen. Gewijzigde bestanden bleven bij een verouderd verzoek intact.
- De 117 regressietests bestonden uit 22 hersteltests, 12 tests van koppelingen en rapporten, 3 launchertests, 11 pakkettests, 9 tests met originele kaarten en 60 interfacecontroles op 100%, 125%, 150% en 200%. Daarnaast slaagden 38 controles van tijdelijke objecten, gesprekken, voortgang, kaarttitels, items en gevechten. De afzonderlijke paneelproef doorliep tien controles, waaronder Ctrl+K, verbergen en terughalen van NPC’s en herstel van de vensterindeling.

## Scenariocontroles en pakket

Alle 27 interactieve scenario’s met 295 controles slaagden op dezelfde R54-versie onder Wine. De controles per scenario kwamen overeen met R52. De wizard maakte alle drie de voorbeelden, opende ze opnieuw en controleerde herstel na verwijdering. De uitgebreide controle van de objectlagen op de definitieve R54-versie slaagde ook.

De disccontrole vergeleek 818 bestanden met de disc, inclusief vier bestanden met volledige videosectoren. Daarnaast zijn de BIN en CUE vergeleken met de aangeleverde ZIP. De pakketcontrole verifieerde alle 6.812 runtimebestanden en de Windows-zelftest controleerde 72 modules en 798 hulpmiddelen. Herbouw van de editor vanuit de oorspronkelijke Test 2-uitgave gaf byte voor byte dezelfde uitvoer.

De Windows-ZIP bevat geen persoonlijke spelbestanden, geheugenkaarten, eigen projecten of testmods. Er is geen nieuw beeldmateriaal toegevoegd. De objectlagen worden lokaal opgebouwd uit de eigen spelbestanden.

## Wat nog openstaat

Er is voor R54 nog geen volledige nieuwe speelproef met een geïnstalleerde mod uitgevoerd. De speelproeven met opslaan en hervatten en met reizen en vechten zijn beschreven in de verslagen van [R38](R38-Testverslag.md) en [R47](R47-Testverslag.md). De korte beeldstoring tijdens de intro, hoorbaar geluid, een werkdag in de editor en uitvoering op een fysieke Windows 10- of 11-machine verdienen nog controle. Ook de twee compilerwaarschuwingen uit [R52](R52-Testverslag.md) blijven van toepassing.

De bewerkings- en uitwisselingstests bewijzen geen speelbaarheid van alle mogelijke combinaties van kaarten, gebeurtenissen, tijdstippen, beloningen en gevechten. De exportbeperkingen uit de handleiding blijven gelden. Een `.dw1map` is bestemd voor verder bewerken. Gebruik **Playable mod for Launcher…** voor een ondersteunde speelbare export.

SHA-256 van het Windows-pakket is `fda37fdd4be53aece37f0611470001eb6442511031b46d6c6e0afce21b895542`.
