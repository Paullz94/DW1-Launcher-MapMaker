# DW1 Studio R61 · Decorstukken, automatisch opslaan en opdrachten zoeken

Pak het Windows-pakket uit in een nieuwe schrijfbare map en start **DW1 Launcher.exe**. Open **Map Maker** met Ctrl+M. Gebruik je eigen ondersteunde Amerikaanse spelbestanden. Houd een reservekopie van je projecten bij. R58 tot en met R60 waren interne proeven.

## Wanneer slaat de editor op?

Tijdens een open keuzemenu stelt de editor automatisch opslaan uit. Na tien seconden controleert hij opnieuw of hij mag opslaan. Op originele kaarten wacht hij ook als je bezig bent met een voorwerppunt, een eigenschap van een beeld of een kleur. Dit geldt ook als er al een eerdere aanpassing klaarstaat om te bewaren. De handmatige opdracht **Save Changes** werkt zoals in R57.

In R57 kon de timer de opslag starten terwijl een menu openstond. Ik heb dit met een open Qt-menu gereproduceerd. In R61 is dezelfde proef uitgevoerd met een origineel en een eigen kaartproject. De versie onder test gebruikt de verpakte editormodules met een tijdelijke werkmap. Ik liet de editor een NPC verplaatsen, controleerde het uitstel en verkortte vervolgens de timer om de normale automatische opslag uit te voeren. Voor de drie nog niet afgemaakte invoervelden van de originele kaart gebruikte de test gesimuleerde bewerkingsstatussen.

Op beide kaarten heb ik na het opslaan een wijziging ongedaan gemaakt. Daarna liet ik een andere schrijfactie een extra regeleinde aan het tijdelijke bestand toevoegen. De editor meldde dat automatisch opslaan mislukte en verwees voor de oorzaak naar handmatig opslaan, liet de externe inhoud staan en behield de lokale wijziging. Na herstel van het testbestand werkte **Redo** nog. Bij heropening kwamen de opgeslagen gegevens van de originele kaart en de NPC-gegevens van de eigen kaart exact overeen met de eerdere momentopnamen.

## Instellingen herstellen

Een beschadigd bestand met voorkeuren schakelt automatisch opslaan uit. Bij een bestand groter dan 4 KiB kon R57 na **Save** telkens opnieuw melden dat iemand anders het had gewijzigd. Dit was reproduceerbaar met 4.097 bytes. Het ging om `autosave.json`. Kaarten en projecten hebben deze groottebeperking niet.

- Open **Tools → Autosave…**, stel je voorkeuren in en kies **Save**. **Cancel** laat het beschadigde bestand ongemoeid. Een gelijktijdige wijziging krijgt voorrang.
- Bij een onleesbaar of gekoppeld bestand, een map op dezelfde plaats of een bestand groter dan 1 MiB toont de editor het pad. Controleer de toegang of bewaar het bestand apart en open de instellingen opnieuw. De editor overschrijft dit bestand niet.
- De grens van 1 MiB beperkt de hoeveelheid gegevens die de editor voor herstel leest. De geldigheidsgrens van 4 KiB voor het instellingenbestand is hetzelfde gebleven.

## Ctrl+K

Een menu kon tijdens het zoeken worden vernieuwd. In R57 veroorzaakte de volgende zoekopdracht in een test met een verwijderd menu-item een fout van Qt. R61 leest bij iedere zoekopdracht de huidige menu’s. Als de gekozen opdracht verdwenen, hernoemd of uitgeschakeld is, blijft het zoekvenster open. Je ziet de bijgewerkte resultaten en kiest zelf opnieuw.

Exacte namen en sneltoetsen krijgen voorrang. Daarna volgen namen die met de zoektekst beginnen. Bij een proef met **Autosave** en **Save Changes** in die volgorde kwam **Save Changes** bij het zoeken op `save` bovenaan. Ook `Ctrl + S` met spaties werkte.

## Objecten uit de eigen disc

Bij controle met de Amerikaanse spelbestanden konden in de interne versie R59 slechts 124 van de 347 beschikbare objecten een voorbeeld tonen. Dat probleem was ook bij een gewone controle van de kaartweergave en de zoekfunctie onopgemerkt gebleven.

| Proef | Geslaagd | Geweigerd |
| --- | ---: | ---: |
| R59 met de meegeleverde Windows-bibliotheken onder Wine | 124 | 223 |
| Eerste correctie van het PNG-palet, op Linux | 342 | 5 |
| R61 met overeenkomende versies van de beeldbibliotheken op Linux | 347 | 0 |
| R61 met de meegeleverde Windows-bibliotheken onder Wine | 347 | 0 |

De test vraagt elk voorbeeld tweemaal op, eerst met een lege tijdelijke cache en daarna nogmaals uit die cache. Afmetingen en pixels moeten overeenkomen. Hiervoor is de bibliotheekcode uit het verpakte programma gebruikt, met Pillow 12.3.0, NumPy 2.3.5 en zlib-ng 2.3.3. De compilaties van de beeldbibliotheken kunnen invloed hebben op de exacte PNG-bytes.

- Bij 200 afwerkingen en 18 liften klopten de pixels. De PNG-schrijver vulde het palet van 56 tot 256 kleuren aan. De 600 extra bytes zorgden voor afwijzing. R61 bewaart de 55 gebruikte kleuren en één transparante positie. De bestaande controles van bestanden en pixels blijven actief.
- De kachel uit Freezeland en vier afwerkingen hadden een ander probleem. Het bronbeeld van de kachel doorstond de controle. De meegeleverde bewerking leverde voor de uitsnede van 105 bij 126 pixels een ander beeld dan de oude registratie verwachtte. Met de oorspronkelijke spelbestanden leverden Windows onder Wine en Linux voor elk van de vijf beelden exact dezelfde pixels en PNG-bestanden op. Ik heb de vijf beelden bekeken en ze een eigen versienummer en vaste controlesommen gegeven.
- De oude registraties blijven herkenbaar. Het programma vervangt geen bestaande afbeeldingen in projecten. Het opnieuw opbouwen van een ontbrekend historisch beeld met de oude controlesom is niet aangetoond.
- Op een tijdelijke kopie van Brook Path blokkeerde de editor een plaatsing bij een start- of aankomstpunt. Op vrij terrein kon ik de vijf uitvoeringen uit de bibliotheek selecteren en plaatsen. Ik heb de dieptevolgorde en de vorm van het grondvlak gecontroleerd, de laatste plaatsing teruggedraaid en opnieuw uitgevoerd. Alle vijf de beelden en hun plaatsingsgegevens waren na opslaan en heropenen gelijk.

Ik heb de kamer ook als bewerkbare **.dw1map** naar een afzonderlijk project overgebracht. In de eerste poging wees de testomgeving naar een andere versie van de beeldbibliotheken en weigerde de editor het eerste beeld. Na correctie las mijn vergelijkingsscript eerst een verkeerde veldnaam. Met de juiste bibliotheken en het opgeslagen veld `png_world_registry` kwamen het register, de plaatsingen en de vijf bronbestanden exact overeen. De controle stopt voortaan direct bij een fout in de voorbeeldweergave.

De voorbeelden komen uit de eigen disc. De download bevat geen van deze spelbeelden.

Twee onafhankelijke imports op Linux voegden telkens alle 347 objecten aan één tijdelijke kamer toe. Per object vergeleek ik de PNG-controlesom en de afmetingen met de catalogus en controleerde ik de vermelding in de projectbibliotheek. Beide keren leverde het heropenen van die bibliotheek 347 verschillende beelden op. Deze proef controleert de bibliotheek. Voor de vijf kachels heb ik ook plaatsing op het speelveld en kaartuitwisseling gecontroleerd.

## Gebouwen en gebruiksvakken

Ik heb de bestaande bediening voor **Toilet service** getest op tijdelijke kopieën van een eigen buitenkaart. Als testafbeelding diende een lokaal uit de disc gelezen houten hek. Een eerste poging met het verstelbare aanzicht uit de bibliotheek werd geweigerd. De editor meldde dat het oorspronkelijke vaste aanzicht nodig was en liet het object staan. Ik heb het vaste PNG-beeld via **Structures** ingevoerd. De testbestanden zitten niet in de download.

1. Ik plaatste het object en koos **Set up toilet…**. Na de eerste klik op een ingang stelde de editor automatisch opslaan uit. Ik annuleerde de instelling en koos daarna de ingang en de binnenpositie opnieuw.
2. Ik vergrootte het gebied tot twee bij twee vakken, maakte de laatste verandering ongedaan en herhaalde die. Na **Save** en heropenen kwamen kaartnummer, gebouw, positie, ingangen en vakken overeen. De eerste controle vergeleek ook de volgorde van de vakken. De editor slaat ze per kolom op terwijl het scherm ze per rij levert. De nieuwe controle vergelijkt de opgeslagen velden en controleert afzonderlijk de vier locaties.
3. De compilatie van het looprooster veranderde precies vier van de 10.000 vakken in interactiewaarde 120. Ik exporteerde de kaart als bewerkbare **.dw1map**. In twee afzonderlijke projecten bleven de gegevens behouden. In een aanvullende proef importeerde ik dezelfde kaart tweemaal in hetzelfde project. Elke kopie had een eigen kaartnummer met de juiste koppeling naar het gebouw.
4. Ik verwijderde de functie, maakte dit ongedaan, herhaalde de verwijdering en sloeg opnieuw op. Na heropenen stond het gebouw er nog en was de functie verwijderd.

Dit controleert de bediening, opslag, bewerkbare uitwisseling en de voorbereiding van het rooster. Het gebruik van de voorziening door een Digimon in het draaiende spel is hiermee nog niet bewezen.

## Wat is in de Windows-app doorlopen?

De Windows-app van R61 draaide onder Wine. De uitslagen hieronder komen uit de afzonderlijke testverslagen van deze versie. Eén controle kan uit verschillende muis- of toetsenbordhandelingen bestaan. De namen in de laatste kolom zijn ook de opties voor het testprogramma in de broncode.

| Onderdeel | Scenario’s | Controles | Testnamen |
| --- | ---: | ---: | --- |
| Start, kaartbibliotheek en zoekopdrachten | 3 | 30 | `application`, `browser-readiness`, `resources` |
| Navigatie, vensters en panelen | 3 | 32 | `navigation`, `navigation-stress`, `layout-persistence` |
| Originele kaarten, disc en scripts | 3 | 23 | `vanilla-map`, `vanilla-disc`, `vanilla-scripts` |
| Eigen kaarten, eiland en kamerinstellingen | 4 | 52 | `expansion-map`, `island`, `specialists`, `room-scripts` |
| Gebeurtenissen, invoervelden en vertakkingen | 4 | 36 | `events`, `event-fields`, `graph-branches`, `graph-performance` |
| Voorgrond, beeldlagen en weer | 4 | 63 | `foreground-map`, `foreground-wizard`, `weather-map`, `standalone-visual` |
| Camera, diepte en objecten | 3 | 33 | `camera-assets`, `depth-assets`, `objects-profile` |
| Personages, verschijnpunten en eigen voorwerpen | 3 | 26 | `npc-project`, `spawn-points`, `custom-items` |
| **Totaal** | **27** | **295** | |

De eerste testreeks doorliep 26 van de 27 scenario’s. De duurproef bleef bij het opstarten hangen terwijl ook andere tests liepen. Na tien momentopnamen zonder een eerste kaartmeting heb ik dat testproces beëindigd. De precieze oorzaak staat niet vast. De aparte herhaling op hetzelfde programma leverde alle 50 metingen op. De bovenstaande telling bevat alleen de geslaagde herhaling. De 27 controlelijsten zijn gelijk aan die van R54.

In de afzonderlijke proef op R61 wisselde ik 25 keer naar de originele en 25 keer naar de eigen testkaart. Bij geen van de 50 sluitingen bleef een oude editorpagina achter. Het resident geheugen steeg van 390,87 MiB bij opening 10 naar 403,18 MiB bij opening 50. Het aantal Qt-objecten in het hoofdvenster was op beide meetpunten 462.

| Bewerking onder Wine | Metingen | Mediaan |
| --- | ---: | ---: |
| Originele testkaart openen | 25 | 3,08 s |
| Eigen testkaart openen | 25 | 8,42 s |
| Selecteren en zoomen op de kaart | 1.000 | 5,13 ms |
| Selecteren in de galerij | 100 | 0,26 ms |

Vooral het openen van de eigen testkaart verdient verder onderzoek. Deze tijden zijn gemeten op een gedeelde testmachine onder Wine. Ze voorspellen de laadtijd op een fysieke Windows-pc niet.

## Langere werksessies

Ik heb de ongewijzigde editor van R57 met extra meetpunten op Linux getest. De proef wisselde 500 keer naar dezelfde originele kaart en 500 keer naar dezelfde eigen kaart. Bij alle 1.000 sluitingen controleerde de test of de oude kaartpagina was vrijgegeven. Geen enkele pagina bleef achter. De 818 bronbestanden bleven gelijk. Deze duurproef controleerde herhaald wisselen tussen twee kaarten. De aparte discproef behandelt de 241 bruikbare originele kaarten.

Het hoofdvenster telde vanaf opening 10 steeds 462 Qt-objecten. Bij alle honderd metingen per tien openingen bleef het aantal widgets op 203. Ik vond geen achtergebleven menuacties of losse boomregels. Voor en na elk van de 99 opschoonmomenten controleerde ik onder meer het weergegeven beeld, de selectie, de afmetingen en de toetsenbordfocus. Ze bleven gelijk.

| Meting in MiB, mediaan | Openingen 11–30 | Openingen 981–1.000 |
| --- | ---: | ---: |
| Toegewezen geheugen | 62,09 | 88,60 |
| Resident procesgeheugen | 280,96 | 312,50 |

De stijging is meetbaar. Het testprogramma bewaart tijdens deze proef uitgebreidere meetgegevens dan bij normaal gebruik. Om de rol van de beeldcache te onderzoeken, heb ik op R59 twee extra proeven met andere meetinstellingen uitgevoerd.

- Bij 250 openingen bewaarde de proef minder oude meetgegevens en maakte ik de Qt-beeldcache zes keer leeg. Het toegewezen geheugen steeg tussen de eerste en laatste reeks van twintig metingen na opwarming van 61,81 naar 62,78 MiB.
- Bij 180 openingen liet ik oude meetgegevens en de geschiedenis van de dag- en nachtmetingen los. De beeldcache bleef tot het einde actief. Het toegewezen geheugen steeg van 61,85 naar 67,28 MiB. Toen ik de cache direct na de laatste meting leegmaakte, daalde de momentopname van 68.399 naar 64.020 KiB. De ingestelde bovengrens voor deze cache is 64 MiB.

In beide aanvullende proeven bleef het aantal widgets vanaf opening tien stabiel. Het leegmaken gebeurde uitsluitend tijdens de test. De normale beeldcache is ongewijzigd. De proeven verklaren een deel van de geheugengroei. Ze geven geen garantie voor een volledige werkdag.

## Overige controles

- De 129 basistests omvatten 22 hersteltests, 17 controles van launcherkoppelingen en logbestanden, acht tests van de grafische launcher, dertien pakkettests, negen disctests en vier reeksen van vijftien interfacecontroles op 100%, 125%, 150% en 200%.
- Daarnaast slaagden 39 controles van gesprekken, kaarttitels, voorwerpen, voortgang, tijdelijke menuonderdelen en gevechten. De vijf nieuwe controles van automatisch opslaan en instellingen en de twee kaartproeven zijn afzonderlijk uitgevoerd. De paneelproef doorliep tien controles. Op originele kaarten 3, 53 en 106 is per kaart twintig keer gewisseld tussen herhaalde scriptingangen.
- De tien uitwisselingstests omvatten het bewerken, compileren, exporteren en opnieuw inlezen van een tegel op elk van de 241 bruikbare originele kaarten. De twee dialoogtests omvatten een tekstbewerking per beschikbare kaartcontext. De grotere proef met alle 4.227 tekstvakken staat in het verslag van R57.
- Alle 12.067 pakketvermeldingen zijn vergeleken met R57. De editor, de versiecontrole van de editor en de koppeling van de launcher aan de editor zijn veranderd. De spelruntime, de knoppen en de overige bestanden zijn gelijk gebleven. Opnieuw bouwen gaf dezelfde editor. De Windows-ZIP bevat geen persoonlijke spelbestanden, geheugenkaarten, mods of proefprojecten. Ik heb de BIN en CUE opnieuw vergeleken met de aangeleverde ZIP.

## Grenzen van het bewijs

Het laatste spel met een eerder opgeslagen kaart staat in het verslag van R57. De installatie van een eindbaas, het vluchtverbod en de beloning van 321 Bits zijn in R47 getest. De speelbare exportmogelijkheden blijven beperkt tot de combinaties in de handleiding. De tests van R61 bewijzen geen volledige speelbeurt voor iedere combinatie van kaart, gebeurtenis, tijdstip, personage, weer en beloning.

Een werkdag op een fysieke Windows 10- of 11-pc, hoorbare geluidskwaliteit, de korte lijn bij het vergroten van het spelvenster onder Wine en testen door een nieuwe gebruiker blijven open. De twee compilerwaarschuwingen uit het verslag van R52 blijven van toepassing.

SHA-256 van het Windows-pakket is `5c003c2ad19667c4ff2b3a08c47bc3b8b0bb406a5bbd84ef0add1bb872258b56`.
