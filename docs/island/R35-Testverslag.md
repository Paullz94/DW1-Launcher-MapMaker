# DW1 Studio R35 · Eigen kaartnamen bij gebeurtenissen

Deze privéversie bevat de dialoogverbeteringen van R34. Pak de Windows-ZIP uit in een nieuwe map en maak eerst een reservekopie van je projecten. Start **DW1 Launcher.exe** en kies **Map Maker**. Voor de speltest heb je de ondersteunde Amerikaanse disc nodig.

## Kaartnamen bij het laden

De editor vroeg bij een eigen kaart om de gekozen naam te tonen. Bij kaarten met een vertakt gesprek volgde de voorbereiding een andere route. Daarbij werd de informatie over het lettertype en de kaartnaam niet doorgegeven. Bij de terugreis naar Brook Path verscheen in R33 de naam van de onderliggende originele kaart.

R35 gebruikt bij die voorbereiding in Play de lettertypegegevens van de eigen Amerikaanse disc. De editor controleert de identiteit van het lettertype en het aantal kaarten. De nieuwe instelling telt mee bij de keuze om een eerdere spelversie opnieuw te gebruiken. De eerste speltest na de update kan daardoor langer duren.

## Zelf controleren in Play

Druk op F3 nadat de kaart volledig geladen is. Met F4 ga je door de aanwezige personages. Tel de speler en zijn partner mee. Controleer of elke vaste bewoner op zijn plek staat. Spreek de gids aan, ga naar de originele kaart en keer terug. Kijk naar de naam tijdens het laden en spreek de gids opnieuw aan. Voor een tweede gesprek met dezelfde voortgang blijf je in dezelfde speelsessie. Een nieuwe Play-test gebruikt weer de testback-up.

De broncode bevat nu ook een controle voor het lokale spellog. Die vergelijkt het aantal personages met de verwachting en kan de heenreis, terugreis en aanmaak van de titel controleren. De leesbare tekst en identiteit van de personages moet je in het spel beoordelen.

## In het spel

**De laadtitel is hersteld.** De eerste start van Brook Path met twee gidsen duurde hier ongeveer 9 minuten en 32 seconden, waarvan 107,9 seconden voor de compilatie. Het spel gebruikte testslot 5, de gekozen tijd 06.00 uur en de juiste startpositie. Bij de terugreis van Native Forest naar Brook Path via uitgang 9 zag ik de juiste naam. De spelcontrole bevestigde de terugkeer naar kaart 256 en het aanmaken van de titel.

**Eén van de twee gidsen ontbreekt.** De oostelijke gids was aanwezig op de juiste plek. Bij aanspreken verscheen de geschreven tekst over de veilige oversteek. Ik kon het gesprek sluiten en het personage stond er nog bij terugkomst. De westelijke gids met het vertakte gesprek verscheen geen van beide keren. De automatische controle verwachtte vier personages inclusief speler en partner. Het spel meldde er drie.

In de testgegevens had de westelijke gids modelnummer 31. De kaart gebruikte de gelijknamige variant 151 voor Patamon. Het script vroeg om nummer 31. Bij de oostelijke gids gebruikten beide onderdelen nummer 30. De gewone modelkeuze in de editor biedt voor Patamon al variant 151 aan. De test gebruikte de functie voor het toevoegen van een personage op nummer. Deze proef toont dus geen fout bij alle Patamon-plaatsingen aan.

## Aanvullende controles

- De 102 regressietests slaagden op R35. Daarin zitten de ongewijzigde herbouw van 241 originele kaarten, de controles voor herstel, paden, pakket en launcher en een reeks van 15 interfacetests op vier schermschalen.
- Alle 59 stappen van de zes proeven in de Windows-editor slaagden. Ze bestreken gebeurtenissen, velden, vertakkingen, ruimtescripts, een eigen kaart en verschijnpunten. De proeven met spelgegevens controleerden ook alle 818 bronbestanden per proef.
- Acht tests voor titels, zeven voor voorwerpen en zes voor gesprekken slaagden. Na herimport van het bewerkbare project zijn ook de instructies voor het laden en plaatsen van één en twee personages uitgelezen.
- De nieuwe logcontrole vond in het eerdere spelverslag van R34 de ontbrekende gids. Vijf aanvullende controles op complete en aangepaste logfragmenten controleerden de volgorde van de gebeurtenissen, de bestemming, de titel en het aantal aanwezige personages.
- Bij een tweede opbouw was het editorbestand byte voor byte identiek. De zelfcontrole verifieerde 72 modules en 798 bestanden. De pakketcontrole verifieerde 6.812 runtimebestanden en de koppeling met de launcher. De eigen BIN, CUE, projecten, spelvoortgang en testbeelden zijn niet meegeleverd.

## Wat nog openstaat

De Windows-programma’s draaiden onder Wine 10. De overige tests draaiden met de gebundelde modules via Python en Qt. Native Windows 10 en 11, hoorbaar geluid, een langdurige werksessie met een gebruiker en alle combinaties van gebeurtenissen, gevechten, weersomstandigheden en kaartwissels zijn nog niet volledig getest. Bij een eerdere duurproef met het openen en sluiten van volledige kaarten onder Wine schommelde het geheugengebruik na de eerste tien openingen tussen circa 390 en 438 MiB. De navigatieproef van deze ronde volgt een andere route en verklaart dat verloop niet.

De eerder gemelde compilerwaarschuwingen in `stb_image.h` en bij `std::filesystem::u8path` en de korte beeldstoring tijdens een eerdere spelintro blijven open. Installatie en spelen via de launcher zijn eerder getest met R13 en R14. De huidige speelproef gebruikt **Play** in de editor. Het Windows-pakket bevat geen persoonlijke spelbestanden, testprojecten of opgeslagen voortgang. Er zijn geen beelden of knoppen toegevoegd.

SHA-256 van het Windows-pakket

`cfa39c2f490c5fe5eb5b69c2e8af436a822db8839cc778e17ac18fdba3ad9683`
