# DW1 Studio R57 · Profielkeuze en hervatten

Pak de Windows-ZIP uit in een nieuwe schrijfbare map. Open **DW1 Launcher.exe** en kies **Map Maker**. Gebruik je eigen ondersteunde Amerikaanse spelbestanden. Bewaar een reservekopie van je projecten. Deze versie is voor privégebruik. R55 en R56 waren interne proeven.

## Wat er in de launcher verandert

| Situatie | Gedrag in R57 |
| --- | --- |
| Een ander profiel kiezen | Zodra de keuze is opgeslagen, toont de lijst de instellingen van dat profiel. De pakketcontrole gaat op de achtergrond verder. De selectie en de zoektekst blijven behouden. |
| De launcher kan de keuze niet opslaan | De keuzelijst springt terug naar het vorige profiel. De foutmelding verschijnt met de juiste profielnaam al in beeld. |
| De keuze is opgeslagen en de controle mislukt | De opgeslagen keuze blijft in beeld. De launcher blokkeert starten en het in- of uitschakelen van mods tot de controle slaagt. Druk op **F5** of kies **Refresh** om opnieuw te controleren. |
| Een nieuw profiel maken | Het gekozen profiel verschijnt direct in de lijst. Een extra selectie tijdens de lopende controle verandert de keuze niet. |
| Profielen hebben dezelfde naam | De automatisch toegevoegde nummers slaan bestaande namen over. Een zelfgekozen naam zoals **Trial (1)** blijft aan het juiste profiel gekoppeld. De opgeslagen namen en identificatienummers blijven gelijk. |

In R54 kon de keuzelijst het nieuwe profiel tonen terwijl de onderliggende lijst nog **Vanilla · Mods off** meldde. Ik heb dit bij het overschakelen naar het profiel met Brook Path gezien. Drie aanvullende proeven met een vertraagde achtergrondtaak, een geweigerde schrijfactie en een mislukte leesactie gaven op R54 alle drie een fout. In de eerste tussenversie slaagden deze proeven. Een extra proef maakte acht vermeldingen waarvan er maar zes uniek waren. R57 geeft alle acht een eigen label. Ook het kiezen en teruglezen van de profielen is getest.

## Spelproef op R54

Ik startte vanuit de launcher onder Wine twee keer het profiel met alleen Brook Path 0.1.3. Beide keren koos ik **Continue Game** en de eerste opslag van de eerste geheugenkaart. Die opslag was in een eerdere test gemaakt.

1. De speler verscheen op Brook Path. Het opgeslagen kaartnummer 256, de fysieke kamer 51, de uitgang, de vorige doorgang, de controlesom en de vingerafdruk kwamen overeen met het opslaglog. De voortgang had revisie 3.
2. Patamon en Tokomon waren beide zichtbaar. Patamon gebruikte het vervolggesprek over het kalme water.
3. De speler ging via de uitgang naar Native Forest en keerde via uitgang 9 terug. De zichtbare titels waren achtereenvolgens **Native Forest** en **Brook Path**. Beide gidsen verschenen opnieuw.
4. Patamon gaf opnieuw het vervolggesprek. Tokomon gaf de eigen aanwijzing over de oversteek.

De eerste keer sloot ik het spel toen de tekst van de tweede gids al zichtbaar was. De registratie van het afsluiten van dit gesprek ontbrak. Bij de tweede proef wachtte ik tot de speler weer kon bewegen. Toen waren de drie gespreksparen volledig. De nieuwe broncontrole `verify_launcher_resume.py` verwierp het eerste log en accepteerde het tweede. De zichtbare teksten en titels heb ik afzonderlijk gecontroleerd. De twee geheugenkaarten waren na beide proeven byte voor byte ongewijzigd. De controle heeft ook 77 wijzigingen aan velden in lokale kopieën van de testlogs geweigerd.

## Geluid en intro

Bij de eerste proef meldde het geluidsproces een actieve, niet-gedempte stereostream van het spel op 44,1 kHz. De virtuele testuitgang werkte op 48 kHz. De niveaumeter las één piekwaarde per seconde. In 201 van de 239 metingen tussen het openen en sluiten van het spel was het signaal groter dan nul. De hoogste waarde was 0,849 op een schaal tot 1. Dit toont aan dat de game geluid uitstuurde. Klank, vervorming, synchronisatie en weergave via luidsprekers zijn met deze proef niet beoordeeld.

Ik liet de intro tweemaal afspelen. Tijdens de tweede proef bleven vier meetstroken boven de video zwart in 1.463 schermmetingen tussen seconde 6 en 127. Daarnaast heb ik 112 verkleinde beeldmonsters met voldoende contrast vergeleken met de best passende videobeelden uit OP1 op de eigen disc. De groene tekst boven het landschap komt ook in het bronbeeld voor. In het onderzochte beeld viel 97,8% van de duidelijk groene pixels binnen twee pixels van een groene bronpixel na uitlijning op 320 bij 176 pixels. De vergelijking is benaderend door schaalverschillen en timing. De eerder gemelde korte storing aan de bovenrand kon ik niet eenduidig reproduceren. Direct bij het openen, vóór de video, liet de vensteruitlezing twee keer een dunne lichte lijn rechtsboven zien. Dit is apart onderzocht.

## Spelproef op R57

In de Windows-launcher selecteerde ik Brook Path 0.1.3. Meteen na het kiezen van het testprofiel stond alleen deze versie aan. De oudere versie 0.1.1 en de twee andere mods bleven uit. Tijdens de controle verscheen een melding om te wachten. De spatiebalk werd pas als bediening getoond toen de versie was gecontroleerd en **Play Digimon World** beschikbaar was.

Via Play ben ik opnieuw het spel ingegaan. Ik heb ditmaal de intro overgeslagen en de opgeslagen kaart geopend via **Continue Game**. Patamon gaf het vervolggesprek, de titels van Native Forest en Brook Path verschenen tijdens de reis en na terugkomst slaagden de gesprekken met beide gidsen. Alle drie de gesprekken werden afgesloten. De nieuwe controle van het opslaglog en de hervatte sessie slaagde. De geheugenkaarten bleven ongewijzigd.

Bij de eerste poging om tegelijk het spelvenster en het volledige scherm uit te lezen veranderde het venster van formaat. De meettool stopte met een X11-fout. De tweede meting volgde bij iedere stap het zichtbare deel van het venster. Het spel ging onder Wine van 1.333 × 999 naar 1.600 × 976 pixels op een virtueel scherm van 1.600 × 1.000 pixels. Zowel in het spelvenster als op het volledige scherm was na 0,169 seconde een lichte lijn te zien op de plaats van de oude rechterrand. Bij de volgende meting na 0,274 seconde was die verdwenen. Het eerste zichtbare videobeeld volgde pas na 9,675 seconden. Dit verschijnsel valt samen met het vergroten van het venster. Of de eerdere melding dezelfde oorzaak had en of de lijn op Windows 10 of 11 zichtbaar is, blijft open. De spelruntime is ongewijzigd.

Na terugschakelen naar **Vanilla** meldde de launcher dat alle mods uitstonden. De launcherinstellingen en beide geheugenkaarten waren byte voor byte gelijk aan de bestanden vóór de speelproeven.

## Pakketcontrole en regressietests

Alle 12.067 vermeldingen van de beide Windows-pakketten zijn vergeleken. Alleen de twee Python-bestanden voor de launcher zijn veranderd sinds R54. De editor, compiler, runtime, knoppen en overige bestanden zijn byte voor byte gelijk gebleven. Opnieuw bouwen van de editor gaf dezelfde bytes. Alle 6.812 runtimebestanden zijn gecontroleerd. De ZIP bevat geen persoonlijke spelbestanden, testprojecten, mods of geheugenkaarten. Er zijn geen nieuwe illustraties of gegenereerde spelbeelden toegevoegd.

De uitgebreide dialoogproef op R54 wijzigde elk van de 4.227 tekstvakken in 225 kaartcontexten afzonderlijk, verdeeld over 2.490 unieke bereiken in de spelbestanden. Na het bewaren, opnieuw openen en compileren bleven de wijzigingen beperkt tot het gekozen tekstvak. Dit is een controle van de bestanden. De speluitkomsten van al die gesprekken zijn niet afzonderlijk getest.

Op R57 slaagden acht tests van de grafische launcher, zeventien tests van de koppelingen en logcontroles, elf pakkettests en 22 hersteltests. De Windows-zelftest controleerde 72 modules en 798 hulpmiddelen. Drie interactieve scenario’s zijn in deze versie herhaald met de Windows-app onder Wine. De opstart- en navigatieproef doorliep tien controles, de discproef vijf en de eigen kaart veertien. De discproef vergeleek alle 818 geïmporteerde spelbestanden met de disc. De BIN en CUE kwamen overeen met de aangeleverde ZIP. De volledige reeks van 27 scenario’s met 295 controles is beschreven in [R54](R54-Testverslag.md).

## Resterende vragen

De Windows-app is getest onder Wine. Een volledige werkdag op een fysieke Windows 10- of 11-machine en beoordeling via luidsprekers ontbreken. De twee compilerwaarschuwingen uit [R52](R52-Testverslag.md) blijven van toepassing. De ondersteunde exportmogelijkheden staan in de meegeleverde handleiding. Niet alle combinaties van scripts, weertypen, gevechten, tijdstippen, voorwerpen en beloningen zijn in het spel doorlopen.

SHA-256 van het Windows-pakket is `892a53bba80529dc2a778966c6b50ffbd1a809b5c572bd7520c7bfff4e4a3f52`.
