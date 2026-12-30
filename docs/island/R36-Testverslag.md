# DW1 Studio R36 · Personages op eigen kaarten

Pak dit privétestpakket uit in een nieuwe map en maak een reservekopie van je projecten. Start **DW1 Launcher.exe** en open **Map Maker**. Voor een speltest is de ondersteunde Amerikaanse disc nodig. De eerste start kan meerdere minuten duren.

## Wat is veranderd?

Bij sommige Digimon bevat de disc twee modellen met dezelfde naam. De kaartschrijver kiest de variant voor een personage in de omgeving. Het script voor het betreden van die kaart kon nog naar het andere model verwijzen. Een personage dat in de editor zichtbaar was, kon daardoor ontbreken in het spel.

Bij de proef op Brook Path was Patamon met nummer 31 toegevoegd. De kaart gebruikte de gelijknamige variant 151. R36 gebruikt tijdens de voorbereiding van **Play** voor het laden en plaatsen van vriendelijke personages dezelfde modelkeuze als de kaart. Het opgeslagen project blijft intact. De normale modelkiezer toonde al de variant voor de kaart. Deze correctie is vooral relevant voor projecten die een ander nummer bevatten. De correctie geldt voor de afzonderlijke speltest. De export voor de launcher is niet gewijzigd.

Deze versie bevat ook de eerdere verbeteringen aan het schrijven van gesprekken en de laadtitel. De editor wijst het eerste teken aan dat het spel niet kan weergeven, met regel, kolom en waar mogelijk een vervanging. Het aantal tekstpagina’s en een voorbeeld van de eerste drie pagina’s helpen bij het indelen. Bij een kaart met een vertakt gesprek en een verbinding met de originele wereld bleef de eigen naam nu ook bij de terugreis zichtbaar.

## Speelproef op Brook Path

Ik heb dezelfde opgeslagen kaart als in R35 gebruikt. In het gecompileerde script van 469 bytes verschilden twee bytes, beide voor de modelkeuze 31 → 151. Het kaartbestand en het bestand met de geregistreerde kaartnaam waren identiek. De eerste voorbereiding en spelstart duurden in deze omgeving samen circa 10 minuten en 15 seconden. De compilatie zelf duurde daarvan 104,8 seconden.

In **Play** startte het spel op kaart 256 om 06.00 uur. De controle van de spelerpositie slaagde. F3 telde vier personages. Het spel plaatste de westelijke gids op (−550, 0, −50) en de oostelijke op (650, 0, −50). In R35 waren alleen de speler, de partner en de oostelijke gids aanwezig.

| Handeling | Waargenomen resultaat |
| --- | --- |
| Spreek Patamon aan | “First visit. Cross the stream here.” |
| Sluit het gesprek en spreek Patamon weer aan | “Welcome back. The water is calm.” |
| Spreek Tokomon aan | “East gate. The crossing is safe.” |
| Loop van Brook Path naar kaart 0 | De laadtitel is “Native Forest”. |
| Ga via uitgang 9 terug naar kaart 256 | De laadtitel is “Brook Path”. Beide gidsen zijn aanwezig. |
| Spreek Patamon aan na de kaartwissel | “Welcome back. The water is calm.” |
| Sluit de speltest | De editor keert terug naar Brook Path. |

Het spellog bevestigde vier voltooide gesprekken en de juiste heen- en terugreis. De tekst en de namen op het scherm heb ik apart gecontroleerd. De spelweergave gebruikt de naam van de Digimon als spreker. De diagnostische weergave van de editor toont de namen River Guide en East Guide.

De tweede start van dezelfde kaart duurde circa 55 seconden. Opnieuw waren beide gidsen, de speler en zijn partner aanwezig. Patamon begon weer met “First visit”. Dat is de verwachte werking van een nieuwe test met de afzonderlijke testback-up. Dit is geen bewijs voor het bewaren van voortgang op een reguliere geheugenkaart.

## Aanvullende controles

- De 102 regressietests slaagden op R36. Daarin zitten de ongewijzigde herbouw van 241 originele kaarten, de controles voor herstel, paden, pakket en launcher en een reeks van 15 interfacetests op vier schermschalen.
- Alle 59 stappen van de zes proeven in de Windows-editor slaagden. Ze bestreken gebeurtenissen, velden, vertakkingen, ruimtescripts, een eigen kaart en verschijnpunten. De proeven met spelgegevens controleerden ook alle 818 bronbestanden per proef.
- Acht tests voor titels, zeven voor voorwerpen en zeven voor gesprekken slaagden. De 180 modelnummers van de Amerikaanse disc zijn gecontroleerd. De kaartschrijver kiest voor 53 daarvan een andere variant. Voor elk nummer zijn de laad- en plaatsingsopdrachten gecontroleerd. De test bewaakte ook de uitsluiting van gevechtsrollen en het herstel na een onderbroken compilatie. Na herimport van het bewerkbare project zijn ook de instructies voor het laden en plaatsen van één en twee personages uitgelezen.
- De nieuwe logcontrole vond in het eerdere spelverslag van R34 de ontbrekende gids. Vijf aanvullende controles op complete en aangepaste logfragmenten controleerden de volgorde van de gebeurtenissen, de bestemming, de titel en het aantal aanwezige personages.
- Bij een tweede opbouw was het editorbestand byte voor byte identiek. De zelfcontrole verifieerde 72 modules en 798 bestanden. De pakketcontrole verifieerde 6.812 runtimebestanden en de koppeling met de launcher. De eigen BIN, CUE, projecten, spelvoortgang en testbeelden zijn niet meegeleverd.

## Wat nog openstaat

De Windows-programma’s draaiden onder Wine 10. De overige tests draaiden met de gebundelde modules via Python en Qt. Native Windows 10 en 11, hoorbaar geluid, een langdurige werksessie met een gebruiker en alle combinaties van gebeurtenissen, gevechten, weersomstandigheden en kaartwissels zijn nog niet volledig getest. Bij een eerdere duurproef met het openen en sluiten van volledige kaarten onder Wine schommelde het geheugengebruik na de eerste tien openingen tussen circa 390 en 438 MiB. De navigatieproef van R34 volgt een andere route en verklaart dat verloop niet.

De eerder gemelde compilerwaarschuwingen in `stb_image.h` en bij `std::filesystem::u8path` en de korte beeldstoring tijdens een eerdere spelintro blijven open. Installatie en spelen via de launcher zijn eerder getest met R13 en R14. De huidige speelproef gebruikt **Play** in de editor. Het Windows-pakket bevat geen persoonlijke spelbestanden, testprojecten of opgeslagen voortgang. Er zijn geen beelden of knoppen toegevoegd.

SHA-256 van het Windows-pakket

`5ac8b79a9f928f5ceebb16c30153c3eb08b87eab911580de32d3c93d41e0269a`
