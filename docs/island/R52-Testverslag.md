# DW1 Studio R52 · Kaartlijst en lagen

Pak de Windows-ZIP uit in een nieuwe schrijfbare map. Open **DW1 Launcher.exe** en kies **Map Maker**. Gebruik je eigen ondersteunde Amerikaanse spelbestanden. Bewaar een reservekopie van je projecten. Deze versie is voor privégebruik. R51 was een interne tussenversie.

## Lagen vinden

Open een kaart en druk op **Ctrl+K**. Zoek **layers npcs** en druk op Enter om de personages te verbergen. Herhaal dit om ze weer te tonen. Op kaarten met een eigen voorgrond kun je ook zoeken naar **foreground artwork**. De resultaten gebruiken dezelfde opdrachten als het menu **Layers**. Alleen beschikbare opdrachten zijn te kiezen. De laagkeuze verandert de weergave.

## Wat er misging in de wizardproef

Bij de volledige Windows-herhaling op R50 slaagden 26 van de 27 scenario’s met 283 controles. Het derde voorbeeld in de wizardproef miste het submenu **Layers → Artwork** na het omschakelen van de achtergrond. De eerdere geslaagde proef op R47 was dus onvoldoende om R50 goed te keuren.

Ik heb de menuklik apart herhaald met de meegeleverde Python-modules en PySide 6.9.3 onder Linux. Na het opvragen van het submenu met `QAction.menu()`, aanklikken en opruimen van tijdelijke objecten verdween het bij 25 van 25 proeven. Met `QMenu.menuInAction()` bleef het 25 van 25 keer bereikbaar. Alle 25 tijdelijke submenu’s kwamen vrij na het sluiten.

R52 gebruikt die tweede aanroep bij de wizardcontrole en bij het doorzoeken van menu’s. De afzonderlijke regressietest gebruikt de echte klikfunctie van de wizard. Die faalde op R50 en slaagde op R52. Het verdwijnen is aangetoond in de testcode. Bij het gewone zoeken heb ik het probleem niet zelfstandig kunnen oproepen.

## Snelheid van de kaartlijst

De editor zocht eerder apart naar kaartbestanden en texturen. R52 leest bij elke aanvraag de mappen één keer door en splitst de bestandsnamen op in MAP en TFS. Twee gelijktijdige aanvragen delen geen bestandslijst. De volgende aanvraag ziet nieuwe, verplaatste of verwijderde bestanden. Bij een onverwachte leesfout gebruikt de editor de oorspronkelijke zoekmethode. De controles bij het lezen van de eigenlijke gegevens blijven behouden.

In een afzonderlijke meting draaiden de oude en de nieuwe functie om de beurt, elk dertien keer op dezelfde geïmporteerde spelbestanden. De Windows-versie van Python 3.12 uit het pakket draaide onder Wine. De mediaan voor de hele catalogus daalde van 345,568 naar 8,597 ms. Iedere uitkomst was identiek, inclusief de 255 vermeldingen, waarvan 241 bruikbare kaarten. Deze tijden meten alleen de catalogus. Voor het hele kaartvenster moeten onder meer modellen en afbeeldingen nog worden geladen.

De tests lezen ook een tijdelijke kaartbibliotheek na het hernoemen, verwijderen en terugplaatsen van bestanden. Ze controleren ontbrekende texturen, extra bestanden, een map met de naam van een kaart, geneste mappen en een gesimuleerde leesfout. Een tweede controle met twee gelijktijdig actieve aanvragen voor verschillende bibliotheken gaf dezelfde uitkomsten als twee aparte zoekopdrachten.

## Bewerkingen en opslag

In R51 zijn 4.227 tekstvakken in 225 kaartcontexten afzonderlijk vervangen, opgeslagen, heropend en gecompileerd. Buiten het gekozen tekstvak bleef de uitvoer byte voor byte gelijk. R52 herhaalde deze controle met één tekstvak per toepasselijke kaart. De dubbelzinnige scriptingangen op kaarten 3, 53 en 106 blijven beschermd.

Op R51 en nogmaals op R52 zijn alle 241 originele kaarten in een tijdelijk project bewerkt. Per kaart veranderde de begaanbaarheid van één vak. Na opslaan, heropenen, export en import was de gecompileerde kaart gelijk aan de bewerkte versie van voor de uitwisseling. De tien uitwisselingstests omvatten ook een eigen kaart en een bewerkbaar project.

## Bediening en weergave

De toetsproef stuurde aanvankelijk de volgende sneltoets terwijl het vorige dialoogvenster al weg was en het hoofdvenster nog geen focus had. In het log was de laag beschikbaar en werd de zoekopdracht niet geactiveerd. De test wacht nu tot de editor weer actief is. Zowel met de virtuele Qt-weergave als met een eigen X11-scherm slaagden alle tien controles. Daaronder vallen tweemaal **Ctrl+K → layers npcs**, de paneelsneltoetsen, herstel van de indeling en opnieuw openen met dezelfde voorkeuren.

De 115 regressietests bestonden uit 22 hersteltests, 12 tests van koppelingen en rapporten, 3 launchertests, 9 pakkettests, 9 tests met originele kaarten en 60 interfacecontroles op 100%, 125%, 150% en 200%. Daarnaast slaagden 37 tests van tijdelijke objecten, gesprekken, kaarttitels, voortgang, items en gevechten. Bij de 60 wissels tussen dubbele scriptingangen bleven geen oude grafiekvensters achter.

## Snelheid van de volledige editor

De Windows-duurtest opende onder Wine dezelfde originele kaart en eigen kaart ieder 25 keer. De test omvatte honderd selecties in de galerij en duizend acties met selectie en zoom. Dit zijn afzonderlijke praktijksessies en systeembelasting kan verschillen.

| Meting | R50 | R52 |
| --- | ---: | ---: |
| Mediane openingstijd originele kaart | 3,15 s | 3,24 s |
| Mediane openingstijd eigen kaart | 10,37 s | 10,14 s |
| Mediane selectie en zoom | 5,17 ms | 5,45 ms |
| Laagste tot hoogste geheugengebruik vanaf opening 10 | 47,78 MiB | 51,44 MiB |
| Achtergebleven editorpagina’s | 0 | 0 |

De winst bij het samenstellen van de lijst is goed te meten. De metingen van het volledige openen laten geen overtuigende algemene versnelling zien. Het werkgeheugen van R52 steeg van 392,37 MiB bij opening 10 naar 440,80 MiB bij opening 50. Het aantal Qt-objecten in het hoofdvenster was bij beide metingen 462. Omdat Wine voor privégeheugen overal nul rapporteerde, is de meting gebaseerd op RSS. Deze proef bleef binnen de grens van 64 MiB. Een stabiel geheugenverbruik over een werkdag is nog niet aangetoond.

## Windows-proeven en spelbestanden

Alle 27 interactieve scenario’s slaagden op dezelfde R52-versie onder Wine. De 295 stappen zijn per scenario vergeleken met de verwachte controles, inclusief de nieuwe disccontrole. Bij alle proeven met echte invoer bevestigde het rapport dat de 818 bestanden ongewijzigd waren. De tweede controle vergeleek de BIN en CUE met de aangeleverde ZIP. De wizard maakte alle drie de voorbeelden, opende ze opnieuw en controleerde ook herstel na verwijdering.

De zelftest van het pakket controleerde 72 modules en 798 hulpmiddelen. Alle 6.812 runtimebestanden zijn gecontroleerd. De editor werd vanuit de oorspronkelijke Test 2-uitgave opnieuw gebouwd en kwam byte voor byte overeen met het geteste programma. De Windows-ZIP bevat geen persoonlijke spelbestanden, testprojecten, mods of geheugenkaarten. Er zijn geen illustraties of gegenereerde spelbeelden toegevoegd.

## Compilerwaarschuwingen

Ik heb de twee meldingen afzonderlijk gereproduceerd met de meegeleverde Windows-compiler. In de eerste, minimale testomgeving ontbrak een tijdelijke map. Een tweede poging met andere tijdelijke paden stopte in Wine. Dezelfde opdracht met de werkende spelomgeving en de standaard tijdelijke map voltooide de compilatie en de proef.

- De melding over een mogelijke schrijfopdracht buiten een buffer van drie bytes in `stb_image.h` komt uit de PNG-lezer voor het venstericoon. Het betreffende pad verwerkt transparantie bij grijswaarden of RGB. De lezer behandelt paletten apart en weigert een extra transparantieveld bij een bestaand alfakanaal. In dertig kleine voorbeelden met en zonder fouten gaf de decoder het verwachte resultaat. Onder Linux meldde de extra controle met AddressSanitizer en UndefinedBehaviorSanitizer geen overtreding.
- De C++20-compiler meldt dat `std::filesystem::u8path` verouderd is. Een voorbeeldpad met een accent en Japanse tekens werd op beide systemen correct omgezet en teruggelezen.

De meldingen blijven zichtbaar. De vastgelegde runtime en de controles op de herkomst zijn ongewijzigd. De steekproeven dekken niet alle invoer.

## Wat nog openstaat

De Windows-app draaide onder Wine. Het opstartbeeld van de intro, hoorbaar geluid, een werkdag met de editor en een fysieke Windows 10- of 11-installatie zijn nog niet afdoende gecontroleerd. R52 bevat geen nieuwe volledige speelproef met een geïnstalleerde mod. De vorige proef met reizen en vechten staat in het R47-verslag. De editor ondersteunt slechts de in de handleiding beschreven exportmogelijkheden. Niet elke combinatie van kaart, gebeurtenis, tijdstip en gevecht is in het spel doorlopen.

SHA-256 van het Windows-pakket is `6c23eff0963fe04ec085e90bbfeac16b9d4e060fcf0789036f0f7ce2bdfd4020`.
