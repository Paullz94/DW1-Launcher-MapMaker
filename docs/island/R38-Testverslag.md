# DW1 Studio R38 · Dezelfde gids in de editor en in de launcher

Dit is een privétestversie. Pak de Windows-ZIP uit in een nieuwe map en maak een reservekopie van je projecten. Voor speltests is je eigen ondersteunde Amerikaanse disc nodig. Start **DW1 Launcher.exe** en kies **Map Maker**.

**Bij een bestaande mod** open je het bewerkbare project en gebruik je opnieuw **Export for game**. Installeer de nieuwe versie met **Install mod**. Kies een eigen profiel en controleer het versienummer van de actieve mod. Een bestaand profiel kan nog de oude versie gebruiken.

## Waarom een nieuwe export nodig is

Een vriendelijke Digimon kan twee modellen met dezelfde naam hebben. De kaart gebruikte de voorkeursvariant van de disc, terwijl het script het andere model kon laden. Zo kon Patamon in de editor staan en in het spel ontbreken. R36 herstelde dit in **Play**. De eerdere speelbare export kon nog een afwijkend nummer bevatten.

De export voor de launcher corrigeert nu ook de modelkeuze voor gewone vriendelijke personages. Hij gebruikt een tijdelijke kopie, laat de originele projectbestanden intact en controleert ze op tussentijdse wijzigingen. Bewerkbare projecten en losse kaarten behouden het door de maker gekozen nummer. Gevechten en groepen met een eigen verschijnschema hebben hun eigen verwerking.

## Controle van de export

Ik exporteerde hetzelfde project Brook Path met R36 en R37 via de Windows-editor. De spelproef hieronder gebruikt de R37-export. In R38 is alleen de ingebouwde venstertest veranderd. Ik vergeleek de modules in beide versies en controleerde de exportfunctie opnieuw op R38.

| Proef | Resultaat |
| --- | --- |
| Vergelijk het oude kaartbestand met het oude script | De kaart kiest 151 en 30. Het script gebruikt 31 en 30. |
| Vergelijk de nieuwe export met de oude | Alleen het manifest, de pakketmetadata en de personagelijst verschillen. De enige inhoudelijke wijziging in die lijst is 31 → 151. Beide gespreksbestanden zijn ongewijzigd. |
| Controleer 180 modelnummers uit de US-disc | Bij 53 nummers verandert de variant. Een tweede toepassing geeft hetzelfde resultaat. Dit is een bestandscontrole, geen speelproef met 180 personages. |
| Wijzig de bron tijdens een test van het inpakken | De broncontrole weigert de wijziging. De tijdelijke kopie verdwijnt en de test herstelt het origineel. |
| Installeer 0.1.3 naast 0.1.1 en activeer alleen de nieuwe versie | De inhoud en de versie in het nieuwe profiel kloppen. De vier bestaande testprofielen blijven intact. |
| Vergelijk het script uit de echte launcherbuild met het eerder gespeelde script uit Play | Alle 469 bytes zijn gelijk. De laadinstructies en de kaart verwijzen naar dezelfde twee modellen. |

## Een nieuw spel via de launcher

De proef liep met de eigen US-disc en een lege virtuele geheugenkaart in een afzonderlijke Wine-omgeving. De eerste start met de nieuwe combinatie duurde ongeveer 4 minuten en 50 seconden. Ik koos **New Game**, startte een ongebruikt slot en liep vanuit File City naar Native Forest. De eerste verplichte strijd eindigde in een overwinning. Ik bereikte vervolgens de toegevoegde uitgang 9 op originele kaart 0.

| Handeling | Waarneming |
| --- | --- |
| Ga naar de eigen kaart | De laadtitel toont Brook Path. Het log bevestigt 256. Beide gidsen zijn zichtbaar. |
| Spreek Patamon aan | “First visit. Cross the stream here.” |
| Sluit het gesprek en spreek Patamon weer aan | “Welcome back. The water is calm.” |
| Spreek Tokomon aan | “East gate. The crossing is safe.” |
| Loop via de uitgang naar de originele kaart | Het spel toont Native Forest en bevestigt kaart 0. |
| Keer terug en spreek Patamon aan | De titel Brook Path en beide gidsen verschijnen weer. Patamon geeft opnieuw het vervolggesprek. |

De meegeleverde broncontrole `verify_launcher_trip.py` herkent beide aankomsten en de vier afgeronde gesprekken in dit log. Acht afzonderlijke fouten in tijdelijke kopieën van het log werden herkend, waaronder een ontbrekend model, een verkeerde gesprekspartner en een ontbrekende titelregistratie. Ik controleerde de zichtbare titels en teksten apart in het spel.

## Opslaan en opnieuw starten

Met **Sleep** en **Save and go** op Brook Path heeft het spel de kaart en de voortgang opgeslagen in het eerste slot. Het log bevestigt kaart 256, een hervattingsrecord van 336 bytes en een geslaagde opslag van de voortgang. De tweede geheugenkaart bleef byte voor byte gelijk aan de lege kaart.

Ik sloot het spel volledig af en startte hetzelfde profiel opnieuw. De tweede voorbereiding duurde circa 85 seconden. Na **Continue Game** verscheen de speler op Brook Path bij Patamon en Tokomon. Het kaartnummer, de controlesom, de vingerafdruk van de kaart en revisie 3 van de voortgang kwamen overeen met de opgeslagen gegevens. Patamon zei “Welcome back”. Na nog een reis naar Native Forest en terug kreeg ik opnieuw dit vervolggesprek. Beide geheugenkaartbestanden waren bij afsluiten gelijk aan de bestanden direct na het opslaan.

Na terugschakelen naar **Vanilla** toonde de launcher na de controle alle mods als uitgeschakeld. De instellingen waren weer byte voor byte gelijk aan de situatie vóór de proef.

## Test van de vensterindeling

De oude diagnose vroeg een hersteld venster om te sluiten en controleerde onmiddellijk of het verdwenen was. De editor kan eerst een lopende leestaak afwerken. In een drukke Wine-sessie leidde dit tot een foutmelding. Ik heb die fout ook gericht opgewekt door een extra leestaak te laten doorlopen.

R38 doet één sluitverzoek. De diagnose controleert daarna of het venster weg is, alle taken klaar zijn en de voorkeuren heropend kunnen worden. De bestaande tijdslimiet van 60 seconden voor het tweede venster blijft gelden. Deze wijziging betreft de meting. De editor zelf gebruikt zijn bestaande veilige afsluitprocedure.

- Met dezelfde vertraagde taak faalde de oude diagnose en slaagde de nieuwe. In het nieuwe rapport staat `second_close_deferred = true`.
- De Windows-editor onder Wine slaagde ook twee keer zonder kunstmatige vertraging. Qt-proeven op 960 × 720, 1024 × 768, 1280 × 720, 1366 × 768 en drie keer op 1440 × 900 haalden alle acht verschillende controles. Eén rapport registreerde twee van de controles dubbel. Die tel ik elk één keer.
- Op 800 × 800 en 860 × 650 blijft bij twee open zijpanelen 284 of 344 pixels over voor de kaart. Beide zijpanelen zijn zichtbaar. De strenge norm van 390 pixels wordt op die twee schermen niet gehaald.

**Tip voor een smal scherm** — Klik op het pijltje naast **Layers** en kies **Panels**. Schakel **Scene and assets** uit. De kaart kreeg in deze proef 478 of 538 pixels breedte en de inspector bleef zichtbaar. Met beide panelen ingeklapt was dat 782 of 842 pixels. Met **Panels → Reset layout** kwamen beide terug. De bediening van deze menu’s is met muisklikken via Qt gecontroleerd.

## Regressie en pakket

- In R38 slaagden de 102 regressietests. De reeks bevat onder meer herstel, launcher, pakket, herbouw van 241 originele kaarten en 15 interfacetests op elk van vier schermschalen. Ook acht tests voor titels, zeven voor voorwerpen en zeven voor gesprekken slaagden.
- De schone Windows-editor controleerde 72 modules en 798 publieke hulpmiddelen. De pakketcontrole verifieerde 6.812 runtimebestanden. Herbouw van de editor uit de vastgelegde bron leverde exact hetzelfde uitvoerbare bestand op.
- Bij een eerdere controle weigerde de zelftest een uitgepakte werkmap waarin een afzonderlijke lokale test al kaartvoorbeelden had opgeslagen. De nieuwe controle op een verse uitpak slaagde. De ZIP bevat geen dergelijke cache, persoonlijke disc, testmod, project of opgeslagen spel. Deel nooit een installatie die al met eigen speldata is gebruikt.

## Originele kaarten en gesprekken

Alle tien uitwisselingstests slaagden op R38. Voor 241 originele kaarten veranderde ik in een testproject de beloopbaarheid van één tegel dicht bij het midden. Elke wijziging doorliep opslaan, heropenen, compileren, exporteren, importeren en opnieuw compileren. Per kaart veranderde precies één byte. De herbouw na import leverde dezelfde gewijzigde kaart op. De originele kaarten bleven intact.

De twee dialoogtests slaagden. De catalogus bevat 4.227 tekstvakken in 225 kaartcontexten, met 2.490 unieke bereiken in de spelbestanden. Na de eerste steekproef per kaart zijn alle 4.227 gevallen in drie groepen gecontroleerd. De test gebruikte vervangende tekst van de juiste lengte. Na heropenen en compileren lag elke wijziging binnen het gekozen tekstvak. Dit bewijst de bestandsbewerking. De speluitkomsten van alle gesprekken zijn niet doorlopen.

## Interactieve controles

De 27 scenario’s omvatten samen 292 controles. Ik combineerde 16 scenario’s op R38 met 11 op R37. Daarbij telde ik elk scenario één keer. De mislukte diagnose van R37 voor de vensterindeling is hierboven apart vermeld en met de gewijzigde diagnose op R38 herhaald. De proeven met speldata controleerden steeds 818 bronbestanden. De originele BIN en CUE kwamen na afloop overeen met het aangeleverde archief.

Beide duurproeven gebruikten 100 selecties in de galerij en 50 geopende editors, verdeeld over 25 originele en 25 eigen kaartweergaven. Geen gesloten editorpagina bleef achter. Na de eerste tien openingen lag het gemeten werkgeheugen op R37 tussen 391,2 en 437,6 MiB en op R38 tussen 393,0 en 438,2 MiB. De toename bleef binnen de testgrens van 64 MiB. Verder onderzoek is nodig om te zien of het verbruik daarna stabiliseert.

## Wat staat nog open?

Dit is geen volledige certificering. De Windows-programma’s draaiden onder Wine. Een deel van de controles gebruikte de verpakte modules rechtstreeks in Python en Qt. Echte Windows 10- en 11-machines, hoorbaar geluid, een lange werksessie met een gebruiker en alle combinaties van scripts, gevechten, tijdschema’s en kaartwissels zijn nog niet volledig getoetst. Het hervatten is hier bewezen voor één spel, één profiel en één eigen kaart. De grenzen en uitgesloten functies in de meegeleverde handleiding blijven gelden.

De compiler meldde waarschuwingen bij `stb_image.h` en `std::filesystem::u8path`. De eerder waargenomen korte beeldstoring tijdens de intro is nog niet verklaard. Op kaarten 3, 53 en 106 verwijst hetzelfde scriptnummer naar twee posities. De originele scripts zijn te bekijken. De dialoogprojecten blijven tegen schrijven beveiligd. Er is geen nieuw beeldmateriaal toegevoegd.

SHA-256 van het Windows-pakket

`84e02bdf641a4a7a565eb7bdcb320999acf4bd1bb8cb30499fd6012fae4448c2`
