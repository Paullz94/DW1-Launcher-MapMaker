# DW1 Studio R47 · Uitgangen tussen originele en eigen kaarten

Pak de Windows-ZIP uit in een nieuwe schrijfbare map. Open **DW1 Launcher.exe** en kies **Map Maker**. Bewaar een reservekopie van je projecten. Gebruik je eigen ondersteunde Amerikaanse spelbestanden. Dit is een privétestversie.

De spelproef hieronder is uitgevoerd met tussenversie R45. R47 bevat dezelfde launcher en kaartfuncties. Ik heb de modules van de editor en de inhoudsopgave van beide pakketten vergeleken. Alleen de controle voor originele kaarten en de bijbehorende versiegegevens verschillen. De SHA-256 van het Windows-pakket is `a78309b16a086d7460df1ab1d0803fc1dced1de0a799e92877bc8c42610959fc`.

## Een kaart koppelen

1. Open je eigen kaart en kies een vrije uitgang onder **Warps**. Selecteer de originele kaart bij **Destination**. Het uitklapmenu heeft nu meer ruimte voor lange namen en kaartnummers. **Show on map** brengt de geselecteerde uitgang in beeld.
2. Staat er **No free warps** bij **Arrival**, open de bestemming dan met het pijltje. Controleer bij **Map Settings** of je in hetzelfde project werkt. Klik met de rechtermuisknop op een begaanbaar vak, kies **Add warp…** en dan **Place unlinked warp**. Sla op met **Ctrl+S**.
3. Kies de andere kaart en de vrije uitgang bij **Arrival**. **Link** slaat de verbinding op beide kaarten op. Controleer de twee aankomstpunten. Met **Unlink** maak je beide uitgangen vrij. De bestemming blijft ingevuld als voorstel. De doorgang is dan inactief.
4. Via **File → Export → Playable mod for Launcher…** maak je een speelbaar pakket. Installeer dat in de launcher met **Ctrl+I** en activeer het in een eigen profiel. **Ctrl+O** opent op de startpagina het bestandsvenster. Vanuit de editor ga je daarmee naar de kaartkeuze. **File → Open or import…** opent daar een bestand.

## Reproductie en herstel

Ik heb de testkaart Boss Trial als losse kaart geëxporteerd en als Gate Trial in een nieuw project geïmporteerd. De achtergrond bestaat uit één vlakke kleur. De geïmporteerde uitgang begon zonder actieve koppeling. In Native Forest heb ik uitgang 9 geplaatst, de plaatsing ongedaan gemaakt en opnieuw een uitgang geplaatst op vak 49,79. Daarna heb ik de kaart opgeslagen.

Op R44 stopte **Link** vanuit Native Forest met een fout over het ontbrekende veld `saves`. De oorspronkelijke kaart gebruikt een andere opslagmethode dan een eigen kaart. De twee bestanden behielden hun vrije uitgangen. R45 gebruikt de controle op een actieve bouwtaak die de originele kaart ook bij opslaan gebruikt. De bestaande controles op de actieve pagina, onopgeslagen wijzigingen en externe bestandswijzigingen blijven gelden.

In de Windows-app onder Wine heb ik vanaf Native Forest gekoppeld en losgemaakt. Ik heb de eigen kaart via de pijl geopend en de twee handelingen vanaf die kant herhaald. Na terugkeer op de originele kaart heb ik de kaarten opnieuw gekoppeld en de bestemming geopend. De verbinding stond na het herladen op beide kaarten. Alle drie de koppelingen leverden dezelfde projectbestanden op. Ook buiten de grafische interface lukten koppelen en losmaken vanaf beide kanten op tijdelijke kopieën.

| Controle | Uitkomst |
| --- | --- |
| Native Forest, kaart 0 | Uitgang 9 verwijst naar Gate Trial, projectnummer 258 en aankomstpunt 0. |
| Gate Trial | Uitgang 9 op vak 50,43 verwijst naar kaart 0 en aankomstpunt 2. |
| Losmaken | Beide koppelingen verdwijnen en de uitgangen zijn weer vrij. |
| Beveiliging tegen verlies van wijzigingen | De regressietest blokkeert een onopgeslagen wijziging, een actieve bouwtaak en een afwijkende bestandscontrole. |
| Lange namen | Namen zoals Ancient Glacial Region zijn in het uitklapmenu leesbaar met hun nummer. De test controleert de breedte van het menu bij het openen van de bestemming. |

## Export en installatie

De Windows-editor heeft Gate Trial 0.1.1 als .dw1mod geëxporteerd. Het manifest verbindt de uitgang op de originele kaart met de juiste eigen kamer. De opgeslagen kaart, personages en originele kaartwijziging kwamen inhoudelijk overeen met de gegevens in het pakket. De launcher heeft het bestand ongewijzigd geïnstalleerd. Het nieuwe testprofiel Gate45 activeerde alleen deze versie en behield de juiste SHA-256. De vijf bestaande profielen bleven intact.

De compiler voor opgeslagen vijanden uit de launcher heeft de kaart uit het pakket verwerkt en opnieuw gevalideerd. Er is één tegenstander met model 80 op (-550, 0, -50). Huidige en maximale HP zijn 165 en huidige en maximale MP zijn 1.500. De vier eigenschappen hebben de waarden 25, 100, 60 en 50. De aanvalsvakken hebben de waarden 46, 47, 48 en 255 en de gewichten 40, 20, 40 en 0. De beloning is 321 Bits en vluchten is geblokkeerd. Ook de terugweg staat in de verwerkte kaart. Een eerste losse proef met de compiler voor personages met eigen voortgang wees deze gevechtskaart terecht af.

## Langere werksessies

De editor liet weggehaalde menuacties, scheidingslijnen en losse objectregels in het geheugen achter. Vier nieuwe controles testen telkens vijftig tijdelijke objecten. Ze controleren ook de volgorde en werking van de menuacties, het verplaatsen van een regel en het behoud van de gegevens bij het opnieuw vullen van een groep. R42 hield in elk van de vier controles alle vijftig objecten vast. Een vroege versie van de correctie had een probleem met de laadvolgorde van de objectenbibliotheek. Op R44 en R45 slagen alle vier de controles.

In een afzonderlijke meting heb ik de verpakte modules onder Linux met Qt geladen en afwisselend vijf originele en vijf eigen kaarten geopend. Na de tiende sluiting telde ik in R42 nog 25 oude menuacties en vijf losse regels. Op R44 waren beide aantallen nul. Op R44 bleven na zestig rondes met veertien gereedschappen, samen 840 wissels en 840 zoekopdrachten, telkens 266 interface-elementen en vier pagina’s aanwezig.

## Praktijktest van Play

In de Windows-app van tussenversie R44 heb ik op Boss Trial de gebeurtenis bij aankomst geopend. Daarna heb ik via **Tools** een Item Computer toegevoegd, de bewerking ongedaan gemaakt, opnieuw uitgevoerd en opnieuw ongedaan gemaakt. De scène, de objectlijst en de aanduiding voor niet-opgeslagen wijzigingen volgden deze handelingen. Het verwijderde object was ook tijdens Play afwezig.

De tegenstander verscheen op de verwachte plek. De vluchtpoging liet **Your Call** geselecteerd. Het beloningsscherm en daarna het spelersmenu toonden 321 Bits. Het statusmenu liet 800 HP, 603 maximale MP en de vier eigenschappen 80, 62, 71 en 71 zien. Het log bevestigde resultaat 1, herstelde selectie en twee overblijvende personages in plaats van drie. De 100 gecontroleerde projectbestanden waren na Play ongewijzigd. Deze proef vond plaats vóór de export van de losse kaart.

## Resultaten van de controles

- R45 doorliep 102 regressietests. Daaronder vallen 22 hersteltests, 4 algemene tests, 3 launchertests, 9 pakkettests en 4 disctests. De resterende 60 zijn 15 interfacetests op 100%, 125%, 150% en 200%. De disctests openen en hercompileren alle 241 originele kaarten. De test op Native Forest controleert nu ook de voorbereiding van beide bewerkingen op een uitgang.
- Op een tijdelijke kopie controleerde ik de nieuwe test **verify_warp_pair.py**. Beide richtingen leveren dezelfde bestanden op en laten bij losmaken de gekozen uitgangen vrij. Een verouderde bestandscontrole blokkeert de wijziging. De twee kaartbestanden bleven bij elk van die geweigerde handelingen intact.
- Op R45 slaagden ook 4 tests van tijdelijke objecten, 7 van de Play-voortgang, 7 van gesprekken, 8 van titels, 7 van voorwerpen en 3 van gevechtsinstellingen. Voor elk van de 51 modellen is één startprofiel opgeslagen en heropend als Enemy en als Boss. Deze 102 profielcombinaties zijn gecontroleerd in de editor. Bij 1.670 voortgangsmeldingen uit 56 werklogboeken bleef de bevestigde telling binnen elke bouwfase behouden.
- De Windows-app controleerde zelf 72 modules en 798 hulpmiddelen. De pakketcontrole verifieerde alle 6.812 runtimebestanden. Herbouw van de editor gaf byte voor byte dezelfde uitvoer.
- De interactieve Windows-proef op R45 haalde alle zeven controles voor 100 galerijselecties en 50 geopende kaarten, 25 originele en 25 eigen. Na geen enkele sluiting bleef de editorpagina in het geheugen achter. Bij opening 10, 30 en 50 telde de proef telkens 462 Qt-objecten en respectievelijk 391,66, 416,00 en 439,84 MiB resident geheugen. De stijging is vergelijkbaar met die op R41. Dat blijft een aandachtspunt voor lange sessies.
- De eerdere duurproeven op tussenversies R43 en R44 bereikten onder gelijktijdige belasting de interne tijdslimiet na respectievelijk 43 en 45 openingen. Ik tel die twee runs als mislukt. Op R44 slaagden de controles van de paneelindeling, verschijnpunten en originele en eigen kaarten. De extra Windows-reeks op R45 bevestigde de paneelindeling. Bij de proceslimiet van de testomgeving is de reeks onderbroken bij de test van verschijnpunten. Het volledige pakket van 27 interactieve scenario’s is voor het laatst op R41 doorlopen.

## Nieuw spel met de geïnstalleerde kaart

De launcher kende Gate Trial nummer 256 toe binnen het eigen profiel. Het oorspronkelijke project gebruikte nummer 258. Ik heb de twee uiteindelijke MAP-bestanden uit de launcherbuild opnieuw ingelezen. Uitgang 9 op kaart 0 wijst naar kaart 256 en aankomstpunt 0. De terugweg wijst naar kaart 0 en aankomstpunt 2. Beide vakken hebben de verwachte waarde 119. Ook de positie, statistieken en beloning van de eindbaas kloppen na het toekennen van het profielnummer.

De eerste compilatie stopte toen de Wine-testomgeving geen nieuwe processen meer kon starten. Bij de tweede poging heb ik de verwerking van beëindigde testprocessen aangepast en de compilatie met beperkte gelijktijdigheid gestart. De resterende 283 stappen werden afgerond. Dit is een aanpassing van de testomgeving. De Windows-ZIP bevat deze lokale testvoorzieningen niet.

1. De launcher startte het spel met Gate Trial actief. Ik koos **New Game** en **No Memory Card**. Na de eerste verplichte overwinning kon ik vanuit File City door Native Forest verder spelen.
2. De nieuwe uitgang op Native Forest bracht de speler naar Gate Trial. Ik kon via de uitgang van de eigen kaart terug naar Native Forest en opnieuw binnenkomen. De zichtbare titels bij de terugkeer en het tweede bezoek waren **Native Forest** en **Gate Trial**.
3. Bij beide bezoeken registreerde het spel model 80 op plaats 2. Bij het tweede bezoek verscheen het ingestelde gesprek van de tegenstander. Bij de vluchtpoging bleef **Your Call** geselecteerd. Het beloningsscherm toonde na de overwinning 321 Bits. De tegenstander verdween en de speler keerde terug naar de kaart.
4. De nieuwe controle **verify_launcher_battle.py** bevestigde beide aankomsten, de terugweg, de titels in het log, de gevechtsstart, resultaat 1 en de herstelde selectie. Een eerste negatieve test liet zien dat de controle een verkeerd nummer tijdens een tussenstap kon missen. Na aanscherping herkende de controle alle 23 gerichte wijzigingen in tijdelijke kopieën van het log.
5. Beide geheugenkaartbestanden waren na de proef ongewijzigd. Na terugschakelen naar **Vanilla** meldde de launcher dat alle mods uit stonden. Het instellingenbestand kwam byte voor byte overeen met de situatie vóór de proef. Opslaan en hervatten met een eigen kaart is eerder met Brook Path getest, zie [R38](R38-Testverslag.md).

## Opslagconflicten op een originele kaart

De herhaling op R45 slaagde voor verschijnpunten, eigen kaarten, navigatie en het toepassingsvenster. Op de originele kaart las de proef de opgeslagen positie correct terug. Daarna verplaatste de proef het personage opnieuw en wijzigde hij hetzelfde bestand buiten de editor. De waarschuwing van de editor opende een dialoogvenster. Een tweede controle van de oude positie tijdens dat venster meldde ten onrechte een fout bij het heropenen.

In R46 voorkwam ik de dubbele controle. De proef bleef wachten op het dialoogvenster. Het bleek dat de test de waarschuwing opving in een andere module dan waar de oorspronkelijke opslagfunctie die aanroept. R47 koppelt de controle tijdelijk aan de juiste opslagfunctie. De gewone editor blijft zelf de waarschuwing tonen. Alle oorspronkelijke controles en tijdslimieten zijn behouden.

De eerste losse proef miste de gegevensmap naast het testprogramma en brak af voor de eerste controle. Met de juiste gegevensmap slaagde de proef op Linux met Qt. De verpakte Windows-app onder Wine slaagde daarna tweemaal voor alle 14 stappen met vijf zichtbare modellen. De opgeslagen positie en het verschijnpunt kwamen correct terug. Het bestand met de externe wijziging bleef intact en de eigen bewerking bleef als onopgeslagen gemarkeerd. Annuleren hield de kaart open. Verwerpen liet de externe wijziging ongemoeid. Sluiten wachtte op het einde van een leesopdracht. De proef vergeleek alle 818 bronbestanden voor en na afloop.

Samen leveren de geslaagde herhalingen op R45 en R47 zeven verschillende Windows-scenario’s met 76 controles op. Een herhaling van hetzelfde scenario telt daarbij één keer.

## Gebeurtenissen en scripts

Op R47 slaagden zes extra scenario’s in de Windows-app met samen 51 controles. De eerste vier gebruiken kunstmatige testgegevens. Ze behandelen gebeurtenissen, invoervelden, de prestaties van het schema en vertakkingen. De laatste twee gebruiken de eigen spelbestanden.

- Op een originele kaart kon ik het gesprek van een personage bekijken en een inactieve uitbreiding toevoegen, wijzigen en verwijderen zonder het origineel te veranderen. De proef opende een opgeslagen concept voor een bord in Freezeland opnieuw met de oorspronkelijke tekst intact.
- De proef voor eigen kamers weigerde ongeldige invoer, volgde beide takken van een gesprek, controleerde de koppeling met hetzelfde script en opende de opgeslagen inhoud opnieuw. Een extern bewerkt bestand bleef behouden. Ook het script in het gemaakte pakket is gecontroleerd.

## Projecten en hulpmiddelen

Zes andere Windows-scenario’s op R47 doorliepen 64 controles.

| Onderdeel | Aantal | Enkele geteste handelingen |
| --- | ---: | --- |
| Personages | 10 | Een eigen project maken, wijzigingen terugdraaien en opgeslagen gegevens opnieuw openen. |
| Eigen voorwerpen | 10 | Effecten en winkelprijzen instellen, een ongeldig effect weigeren en het opgeslagen voorwerp teruglezen. |
| Objecten en profiel | 13 | Een Item Computer plaatsen, verwijderen, terugzetten en herladen. |
| Kaartkeuze | 8 | Zoeken en verversen met behoud van selectie. Controleren dat het overzicht bewerkbaarheid en speelbaarheid onderscheidt. |
| Bronnen | 12 | Kleurpaletten en TIM-bestanden bekijken, zoeken en de catalogus opnieuw laden. |
| Eiland | 11 | Kamers toevoegen en verwijderen, een ongeldige ingang weigeren en het opgeslagen eiland heropenen. |

## Achtergronden en kamerinstellingen

De achtergrondeditor doorliep 14 controles op R47. De proef bewerkte een deel van een achtergrond, las het geëxporteerde resultaat opnieuw in en heropende een opgeslagen compositie. Ook de zes referentieweergaven zijn geopend. De 16 controles van de kamerinstellingen omvatten de camera, drie lichtbronnen, objecten, de keuze van een geluidsspoor, uitgangen en het heropenen van de bewerkte kaart. De controle van de spoorkeuze zegt niets over de hoorbare uitvoer.

## Stand van de verificatie

- R47 slaagde voor de 102 regressietests, waaronder de 60 interfacecontroles op vier schermschalen. De afzonderlijke tests van de tijdelijke objecten, voortgang, gesprekken, kaarttitels, voorwerpen en gevechtsinstellingen slaagden ook. Dat zijn samen 36 aanvullende tests. De Windows-zelftest controleerde 72 modules en 798 hulpmiddelen. De herbouw van de editor gaf byte voor byte hetzelfde programma.
- Over R45 en R47 samen zijn 21 verschillende interactieve Windows-scenario’s met 221 controles geslaagd. Daarvan draaiden er 15 met 159 controles op R47 zelf. De overige zes van de 27 beschikbare scenario’s zijn in deze versiecyclus nog niet herhaald. Het gaat om voorgrondbewerking, de bijbehorende wizard, camera- en dieptebestanden, weer en export naar een kopie van de disc.
- De proef met vijftig kaartopeningen laat nog groei in het geheugengebruik zien. Een werkdag op een fysieke Windows 10- of 11-machine en een hoorbare geluidsuitgang zijn nog niet getest. De eerdere korte beeldstoring tijdens de intro en waarschuwingen bij de compilatie verdienen verder onderzoek.
- De originele kaarten 3, 53 en 106 hebben elk een dubbelzinnige scriptverwijzing. Die dialoogprojecten blijven tegen schrijven beschermd. Niet alle combinaties van scripts, beloningen, tijdstippen, modellen en gevechten zijn getest.
- Er is geen nieuw beeldmateriaal gemaakt. Het Windows-pakket bevat geen persoonlijke spelbestanden, geheugenkaarten, eigen testprojecten of testmods. Gebruik de bestanden privé.
