# DW1 Studio R31 · Kaartnamen bij import en in het spel

## Waarom deze correctie nodig was

Bij een praktijktest met R30 reisde ik vanuit Brook Path naar Native Forest en terug. Het spel laadde de juiste kaart, maar liet tijdens de terugreis kort “Grey Lord’s Mansion” zien. De eigen kaart had nummer 256 en gebruikte intern de plek van kaart 51. De naam Brook Path stond wel in het project. De draagbare editor gaf tijdens Play geen opdracht om de laadtitel van de eigen kaart te tekenen.

Voor de geïsoleerde Amerikaanse speltest met minstens één eigen kaart vraagt de editor nu bij het voorbereiden van de spelversie om eigen kaarttitels. Daarbij gebruikt hij de bestaande titelcontrole en het lettertype van de lokaal geïmporteerde disc. De testopdracht verandert mee met de titeloptie, zodat de editor een eerdere spelversie zonder titel kan herkennen. Een bestaande expliciete keuze, een project met alleen originele kaarten en andere spelprofielen blijven ongemoeid. De launcher gebruikt een eigen route voor laadtitels.

Het lettertype heeft een beperkte tekenset. Een accent kan wegvallen en een ontbrekend teken kan als vervangteken verschijnen. De opgeslagen projectnaam blijft behouden. Het opnieuw voorbereiden van Play kan enkele minuten duren.

## In het spel gecontroleerd op R31

In de editor startte ik Brook Path via **Play**, met **Set start time** ingesteld op 12.00 uur en snelheid 1×. Het spel meldde dat het die tijd toepaste. De eerste start met de gewijzigde editor duurde hier ongeveer 10 minuten en 12 seconden. Daarvan duurden de 393 compilatiestappen 121,5 seconden en de spelstart tot aan de gecontroleerde positie 19,963 seconden. Dit is één meting onder Wine terwijl er ook andere tests liepen. Het testspel gebruikte snelstartslot 8.

De speler en partner verschenen op de eigen kaart. Ik liep tweemaal van Brook Path naar Native Forest en terug via tegel (49, 79). Het log bevestigde beide reizen van kaart 256 naar 0 en weer naar 256. De titel van de eigen kaart werd beide keren aangemaakt. Bij de tweede terugreis kon ik ook de volledige tekst “Brook Path” tijdens het laden lezen. Na het sluiten van het spel keerde de editor terug naar de geopende kaart. De waarschuwingen bij het compileren die verderop bij R30 staan, kwamen ook bij R31 voor.

Deze proef gebruikte **Play** in de editor. De volledige installatie van een mod en een nieuw spel via de launcher zijn eerder getest. Het installatiepakket van R31 bevat dezelfde launcher met een bijgewerkte verwijzing naar het nieuwe editorbestand. Er is geen nieuwe speelsessie vanuit de launcher in deze ronde uitgevoerd.

## Wat is in R31 opnieuw gecontroleerd?

De 97 regressietests slaagden, inclusief vier schaalfactoren. Vijf extra controles dekten de keuze voor eigen titels, originele kaarten zonder uitbreidingen, het spelprofiel en de regio, expliciete instellingen en de indeling met de echte letterbreedtes. De indelingstest gebruikte onder meer Brook Path, Café du Lac, een ontbrekend teken en 120 brede letters.

Alle tien tests voor kaartuitwisseling slaagden. Op elk van de 241 originele kaarten is één botsingscel aangepast. De wijziging bleef aanwezig na opslaan, heropenen, exporteren, importeren en compileren. Ook de twee dialoogtests slaagden. Voor deze ronde is op elk van de 225 betrokken kaarten één tekstvak bewerkt en opnieuw ingelezen. De uitgebreide tekstcontrole van R29 staat verderop.

De ingebouwde controle bevestigde opnieuw de 72 interfacemodules en 798 bestanden van de testomgeving. De inventaris van de 6.812 runtimebestanden en de koppeling tussen launcher en editor zijn gecontroleerd. De twee lokale kopieën van de disc-inhoud bleven identiek. Het pakket bevat geen persoonlijke spelgegevens, testkaarten of geheugenkaarten. Deze testversie is bedoeld voor privégebruik.

Op de Windows-editor van R31 onder Wine zijn vier praktijkscenario’s herhaald. Alle 43 stappen slaagden. De wizard telde 10 stappen, het scenario met de disc 2, het bewerken van een eigen kaart 14 en de navigatie 17. Ook het wijzigen en terugzetten van een uitgang, ongeldige bestemmingen, navigatie tussen eigen en originele kaarten in hetzelfde venster en afsluiten tijdens een leesopdracht zijn gecontroleerd. De editor sloot na elke proef nadat de lopende taken waren afgerond.

## Eerdere correcties in R29 en R30

Bij het importeren van een losse kaart in een nieuw project schreef de editor altijd “Imported” als projectnaam. Een proef met drie verschillende mappen leverde drie keer dezelfde naam op. Ook een later geëxporteerd project droeg die onduidelijke titel.

R29 gebruikt de vrije mapnaam voor het nieuwe project. Bij twee imports van Brook Path zie je nu Brook Path en Brook Path (2). De kaartnamen zelf blijven behouden. De editor schrijft de projectnaam terwijl het project nog in de tijdelijke importmap staat. Mislukt dat, dan wordt er geen half project aan de bibliotheek toegevoegd. Bestaande projecten behouden hun naam en identiteit. Bij afwijkende namen toont de keuzelijst voor de import ook de projectmap. Beweeg de aanwijzer over de keuze om het pad te zien.

## Gebruik

1. Pak de volledige ZIP uit in een nieuwe map. Bewaar je oude versie en een reservekopie van je projecten.
2. Open DW1 Launcher.exe en gebruik Ctrl+M voor Map Maker. De ondersteunde Amerikaanse disc blijft nodig voor je gamebestanden.
3. Kies **File > Open or import…**. Een losse kaart heeft de extensie **.dw1map**. Kies bij **Add to** voor een nieuw of bestaand project. Controleer na import de uitgangen en koppel ze opnieuw waar nodig.
4. Via **File > Export > Editable map…** bewaar je één kaart. **File > Share editable project…** maakt lokaal een bewerkbare **.dw1mod** van alle projectkaarten. Deze is bedoeld voor import in de editor.
5. Voor een speelbare **.dw1mod** gebruik je **File > Export > Playable mod for Launcher…**. De eerder gespeelde configuratie gebruikte Exterior, Plain met de standaardkleur, 640 × 512 en de schuine Amida Forest-camera. De kaart had gekoppelde uitgangen naar en van een originele kaart. De bestaande exportcontrole blijft gelden.

## Praktijktest van R29 onder Wine

De test gebruikte een apart leeg Windows-profiel met de geïmporteerde spelbestanden. Via het echte menu zijn twee kopieën van een eigen kaart geïmporteerd. De editor kende de nummers 256 en 257 toe. In de tweede kopie werd via een rechtsklik **Add item…** gekozen. Het nieuwe punt heette Night Drop. De kans werd 70%, het tijdvenster liep van 21.00 tot 06.00 uur. Na Ctrl+S en herstart stonden beide projecten onder **Recent maps**. De tweede kaart bevatte de juiste instellingen, terwijl de eerste geen nieuw item had.

Na export via **Editable map…** werd de kaart in het eerste project ingevoegd als Brook Night. De nieuwe kaart kreeg nummer 258. Het item kreeg het juiste kaartnummer, dezelfde tegel, kans en uren. De andere twee kaarten behielden hun eigen gegevens. Een lokale export van het volledige project bevatte de twee juiste kaarten. Een afzonderlijke import in een lege bibliotheek bevestigde de inhoud. Bij herimport in de oorspronkelijke bibliotheek weigerde de editor het dubbele project. De 44 gecontroleerde JSON-bestanden bleven byte voor byte gelijk.

De proef verifieert de gegevens in de editor en in de export. Het willekeurige verschijnen van het voorwerp in het spel is hiermee nog niet aangetoond.

## Controle van de originele kaarten

Op R28 en opnieuw op R29 is voor elke van de 241 originele kaarten een tijdelijke kopie gemaakt met één aangepaste botsingscel. Na opslaan en heropenen verschilde precies één byte van de bron. Na export en import als losse kaart waren de opgeslagen bewerkingen en het opnieuw gecompileerde resultaat identiek aan de bewerkte versie. De bronbestanden bleven intact. De test gebruikte voor het uitwisselingsbestand steeds het label Exterior en controleert daarmee de kaartinhoud, niet de automatische keuze van het kaarttype.

## Aanvullende tests op R29 en R30

De editor en launcher zijn in beide builds byte voor byte gelijk. Van de 12.067 ZIP-vermeldingen verschillen alleen het startdocument en acht pagina’s van de handleiding. De handleiding van R30 beschrijft de draagbare installatie, het verschil tussen de twee soorten .dw1mod, de gekoppelde overgangen en de instellingen voor de geteste speelbare kaart. Oudere instructies voor de installatie en voor het Forest-voorbeeld waren verwarrend bij deze build.

De 97 regressietests op R30 omvatten 4 padtests, 17 herstelcontroles, 9 verpakkingscontroles, 3 launchertests, 4 disctests en 15 interfacetests op elk van vier schaalfactoren. De interface is gecontroleerd op 100%, 125%, 150% en 200%. De negen importtests en twee dialoogtests draaiden op de identieke editor van R29. De volledige inventaris van 6.812 runtimebestanden is gecontroleerd. De 19 bestaande mediabestanden en de 12 eerder gekozen Forest-knopafbeeldingen zijn behouden.

De negen tests voor uitwisseling op R29 dekken het opslaan en teruglezen van de originele kaarten, de overdracht van eigen kaarten en projecten, dubbele namen, de bestemmingskeuze, itemregels en foutafhandeling. Voor namen zijn ook tekens met accenten, Japanse tekens, het Windows-voorbehoud voor AUX, alleen verschil in hoofdletters en de grens van 120 tekens getest. De test voor lange namen draaide met de Python-modules op Linux. Hij bewijst geen ondersteuning voor elk lang pad op Windows.

Bij een gesimuleerde schrijffout bleef alleen het normale bibliotheekslot achter. Een nieuwe poging met dezelfde naam slaagde. De editor weigerde ook een gewijzigd pakket, een ondertussen hernoemd doelproject en een tweede bewerkingslaag voor dezelfde originele kaart binnen één project. Drie aanvullende proeven met twee gelijktijdige imports toonden dat de tweede aanvrager opnieuw moest proberen wanneer het nummer ondertussen was ingenomen.

Een aanvullende test op R30 controleerde de automatische versie van een bewerkbaar project. Twee exports zonder wijzigingen leverden beide versie 0.1.1 en identieke bytes op. Na het toevoegen van een voorwerp werd dit 0.1.2. Een volgende ongewijzigde export hield versie 0.1.2. De editor weigerde een bestaande export te overschrijven en liet de oorspronkelijke inhoud intact.

De 25 directe opstartproeven met de Windows-editor omvatten de startpagina, beide bibliotheken, File City, een eigen kaart, de wizard, het naslagvenster, de omgevings- en inhoudsinstellingen, overgangen, objecten, scripts, gebeurtenissen, NPC’s, voorwerpen, het eiland, het controleren van een project, de beeldbibliotheken, de compositor en alternatieve opstartnamen. Een eerste poging om de overgangeneditor te starten met een origineel kaartnummer werd geweigerd. Met het vereiste eigen projectbestand slaagde die route. Elke geldige opdracht leverde één venster met een zichtbare kop- en statusbalk. Deze controle toont aan dat de gevraagde werkruimte opent. Het volledig doorlopen van de functies is een aparte proef.

De ingebouwde controle van R30 bevestigde de herkomst van 72 interfacemodules, 798 bestanden voor de testomgeving en twee verwijzingen naar bronnen voor gebeurtenissen. De tests keurden geen openbare verspreiding goed. Het pakket bevat geen persoonlijke disc, savebestanden, testprojecten of nieuw gegenereerde afbeeldingen.

## Kaarten, dialoog en opgeslagen gegevens

Alle 241 originele kaarten zijn ook zonder bewerkingen gecompileerd. Elk resultaat kwam byte voor byte overeen met de ingelezen kaart. De editor herkende 446 directe overgangen, 297 losse aankomstpunten en 12 speciale of scriptgestuurde overgangen. Alle directe bestemmingen verwezen naar een geladen kaart en een aankomstnummer van 0 tot en met 9. Daarmee is nog niet elke reis in het spel doorlopen.

In de Amerikaanse disc bevatten kaart 3 (Native Forest), 53 (Grey Lord’s Mansion) en 106 (Beetle Land) dubbele scriptnummers. Nummer 6 op kaart 3 en nummer 81 op kaart 53 en 106 verwijzen binnen elk van die kaarten naar twee verschillende posities. De originele scripts blijven te bekijken. De editor houdt de schrijfbeveiliging voor het bijbehorende dialoogproject aan om een onbedoelde wijziging te voorkomen.

Voor 225 kaarten bevat de bewerkingscatalogus 4.227 verwijzingen naar tekstvakken. Die corresponderen met 2.490 unieke bytebereiken. De test bewerkte per verwijzing een afzonderlijke tijdelijke kopie, met synthetische tekst van de vereiste lengte. Per geval werd het project opgeslagen, heropend en gecompileerd. De nieuwe tekst was terug te lezen. Ook de lengte van het bestand en alle bytes buiten het gekozen tekstvak bleven gelijk. Deze controle oefent de lees- en schrijffuncties van de editor uit. Ze bewijst niet dat alle teksten in het menu bewerkbaar zijn of dat elk antwoord in het spel is gespeeld. Bij een te lange tekst of een elders gewijzigd bestand weigerde de editor de bewerking.

De persoonlijke BIN en CUE kwamen na afloop overeen met de oorspronkelijke bestanden in het aangeleverde archief. Beide lokale spelmappen bevatten elk 818 identieke bestanden.

## Duurtest

R28 wisselde 100 keer van selectie in de bibliotheek en opende met de modellen geladen 25 originele en 25 eigen kaarten. Bij het terugkeren bleef geen oude editorpagina in het geheugen. Vanaf de tiende opening bleef het aantal getelde Qt-objecten 462 en het aantal threadpools acht. Het door Wine gerapporteerde resident geheugen nam in die periode toe van circa 389 tot 440 MiB. De test bleef binnen de ingestelde grens van 64 MiB groei. Wine rapporteerde nul voor privégeheugen en handles. Een geheugenlek tijdens langere sessies op Windows valt hiermee niet uit te sluiten.

## Windows-scenario’s op één build onder Wine

De herhaaltest draaide volledig op de Windows-editor van R28. De 27 scenario’s zijn niet nog eens integraal doorlopen op R31. Voor R29 en R30 zijn de wijzigingen afzonderlijk gecontroleerd. De 23 scenario’s die spelbestanden gebruiken bevestigden dat alle 818 bestanden per proef ongewijzigd bleven. De andere vier scenario’s gebruikten synthetische gegevens.

| Onderdeel | Versie | Stappen | Uitkomst |
|---|---|---:|---|
| Startpagina, gereserveerde kaartnummers en wizard | R28 | 10 | Geslaagd |
| Beschikbaarheid van kaarten in de bibliotheek | R28 | 8 | Geslaagd |
| Objecten in het camerabeeld | R28 | 11 | Geslaagd |
| Eigen voorwerpen | R28 | 10 | Geslaagd |
| Diepte en overlappende objecten | R28 | 9 | Geslaagd |
| Velden en sjablonen van gebeurtenissen | R28 | 7 | Geslaagd |
| Gebeurtenissen en dialoogkeuzes | R28 | 11 | Geslaagd |
| Bewerkingen op eigen kaarten | R28 | 14 | Geslaagd |
| Voorgrond bewerken | R28 | 31 | Geslaagd |
| Voorgrond bij het maken van een nieuwe kaart | R28 | 12 | Geslaagd |
| Vertakkingen in de scriptgraaf | R28 | 10 | Geslaagd |
| Grote scriptgrafen | R28 | 8 | Geslaagd |
| Eilandweergave | R28 | 11 | Geslaagd |
| Vensters en panelen herstellen | R28 | 8 | Geslaagd |
| Navigatie tussen kaarten en koppelingen | R28 | 17 | Geslaagd |
| Herhaald openen en teruggaan | R28 | 7 | Geslaagd |
| NPC-projecten | R28 | 10 | Geslaagd |
| Objectprofielen | R28 | 13 | Geslaagd |
| Bronbestanden en hulpmiddelen | R28 | 12 | Geslaagd |
| Ruimtescripts | R28 | 11 | Geslaagd |
| Verschijnpunten, vijanden en tijdstippen | R28 | 6 | Geslaagd |
| Gespecialiseerde gereedschappen | R28 | 16 | Geslaagd |
| Visual Composer en referentieweergave | R28 | 14 | Geslaagd |
| Dialoog en uitbreiding met de testdisc | R28 | 2 | Geslaagd |
| Bewerkingen op originele kaarten | R28 | 14 | Geslaagd |
| Originele scripts en dialoog | R28 | 4 | Geslaagd |
| Weerweergave in de editor | R28 | 6 | Geslaagd |

27 van de 27 scenario’s slaagden, samen goed voor 292 controles.

## Speelproeven en grenzen

In R13 is een speelbare mod geëxporteerd en geïnstalleerd. Met R14 en de launcher is tweemaal van Native Forest naar Brook Path en terug gereisd. R28 startte in de editor met Play op Cedar Path, liet de speler bewegen en keerde na afsluiten terug naar de kaart. De launcher en het uitvoeren van Play zijn sinds R28 ongewijzigd. De wijzigingen in R29 raakten de import van losse kaarten en het dialoogvenster voor de import. De tests van de speelbare mod zijn niet opnieuw volledig gespeeld met R30.

Voor R30 startte Play op Brook Path om 12.00 uur in de instellingen, met snelheid 1×. De startopdracht bevatte die tijd. De spelklok liep zichtbaar door. De exacte tijd van het eerste spelbeeld is niet apart uitgelezen. De voorbereiding duurde hier ongeveer acht minuten, waarvan 112,2 seconden voor de 393 bouwstappen. Vanaf de spelstart duurde de controle van de kaart en de startpositie 20,439 seconden. De test gebruikte snelstartslot 9. De compiler gaf waarschuwingen voor stb_image.h (stringop-overflow) en de verouderde functie std::filesystem::u8path. De build slaagde. De oorzaak van de eerste waarschuwing is niet vastgesteld.

Vanuit de eigen kaart 256 liep de speler naar Native Forest (0) en via de nieuwe doorgang op tegel (49, 79) weer naar 256. Het spel en het log bevestigden de juiste bestemming. Tijdens de terugreis verscheen kort de foutieve titel “Grey Lord’s Mansion” van de onderliggende kaart 51. De editor had de optie voor eigen laadtitels uitgeschakeld. Bij afsluiten verscheen Brook Path weer in de editor. Deze titel is de aanleiding voor R31.

Als de launcher de spelcode opnieuw opbouwt, controleert Play het vorige werkgebied. Bij een gecontroleerde verouderde build bewaart de editor deze in een map met de naam .previous-play- gevolgd door een herkenningscode. Het opnieuw voorbereiden kan meerdere minuten duren. De tijdelijke testgeheugenkaart en de bijbehorende testback-up kunnen opnieuw aangemaakt worden. Gebruik je eigen projectback-ups voor herstel. Een testwerkmap bewaart geen reguliere spelvoortgang.

De Windows-programma’s draaiden onder Wine 10. De testomgeving gebruikte lokale bibliotheken voor zlib en de Windows C-runtime. De overige controles draaiden met de gebundelde modules via Python 3.12 en Qt. Native Windows 10 en 11, hoorbaar geluid, een lange gebruikstest met nieuwe spelers, het spelgedrag van elk weertype en alle mogelijke scriptvertakkingen blijven onbevestigd. In een eerdere spelintro was kort een grafische storing aan de bovenrand zichtbaar. Dit pakket is een privétestversie.

SHA-256 van het Windows-pakket van R31

`8601ed3ae6991f334f1ec78fd1007dfe49c676ff02a6978f460a377420ff5a8d`
