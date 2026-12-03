# Hårdvaru-BOM för SYNC 2 APIM

Fotogranskning av huvudkortet `A2C73521900`, baserad på alla 61 bilder från den 29 november 2026. Bildnumren följer uppladdningsordningen. Tabellen anger vad som går att läsa på exemplaret och vilka funktioner tillverkarnas datablad belägger. För elektriska förbindelser saknas schema och kontinuitetsmätningar.

## Vilken enhet visar bilderna?

| Bilder | Avläst märkning |
|---|---|
| 1–2 | `DS7T-14F239-CJ`, Continental `AFS28STF02000`, datum 2016-01-28. |
| 3–6, 10–12 | Typgodkännandets modell `KMH-SYNCG2`. |
| 7–8 | `ES7T-14D212-FA`, Continental `AFS200M018000` (TJN) och `AFS200M118000` (NOG). Etiketten har samma serienummer och datum som i bild 1–2. |
| 19–21, 29 | Kortets eget tryck är `A2C73521900`. Den sista nollan syns tydligast i bild 21 och 29. |

Bild 9 är en rörelseoskärpt översikt av höljet. Bild 27 visar arbetsbänken. Övriga bilder ger en eller flera detaljvyer av enheten.

## Huvudkretsar

| Ref. | Märkning på kortet eller kapseln | Identifiering och belägg | Bilder |
|---|---|---|---|
| U1 | `MCIMX516AJM6C`, `M77X`, Freescale | **i.MX516 för fordonsbruk**, ARM Cortex-A8, specificerad upp till 600 MHz. Hela artikelnumret och maskversionen går att läsa i snett ljus. Tabell 1 anger att 516-varianten har hårdvarukodekar för video. Vilken kodek en viss app använder kräver en separat kontroll. Bilen kör Windows CE 6.0. Tidtagning av en beräkningsslinga gav ett estimat på 599–600 MHz. En direkt mätning av CPU-cykler saknas. [Freescales datablad, tabell 1](https://www.nxp.com/docs/en/data-sheet/IMX51AEC.pdf#page=2) · [Körlogg](P1-TESTLOG.md) | 28–29, 34–37, 45–61, särskilt 54–57 |
| U2, U3, U10, U11 | `5YB17`, **`D9LRG`** på alla fyra | Micron `MT46H64M16LFBF-5 IT:B`, mobilt DDR-arbetsminne (LPDDR). Varje kapsel är 64 M × 16 bit = 128 MiB. **Fyra kapslar ger 512 MiB monterat RAM.** [Microns märkningstabell, s. 166](https://static6.arrow.com/aropdfconversion/3586d2f02ff8bdf3c705c1963408382dfa8a3528/fbga-microntechnologyinc..pdf#page=166) · [Microns produktpost](https://www.micron.com/products/memory/lpddr-components/lpddr/part-catalog/part-detail/mt46h64m16lfbf-5-it-b) | 13–18 för U2/U3. 28, 34–35, 47, 61 för U10/U11 |
| U4 | Micron `29F16G08ABABA`, `WP`, `AIT B` | **2 GiB SLC NAND-flash** (16 Gbit, ×8), `MT29F16G08ABABAWP-AIT:B`. Detta är nominell lagringskapacitet före reserverade områden och filsystem. [Microns datablad](https://www.mouser.com/catalog/specsheets/mict-s-a0011461518-1.pdf) | 13–14, 19–21 |
| U29 | **`SC900892VL`**, `CTPE1548J`, Freescale | Trolig strömförsörjningskrets (PMIC). Fyra spolar sitter intill kapseln. I bilens körlogg klarade register 7 identitetskontrollen för MC13892. En tillverkarkälla som knyter just toppmärkningen till MC13892 saknas. [Projektets registeravläsning](CLOCK-MODULE-CAPTURE-2026-11-16.md) | 34, 38–44, särskilt 42 |
| U36 | `MC9S12XEP100CAG`, `1N35H` | Freescale S12XE, 16-bitars mikrokontroller i LQFP-144. Kretsen har stöd för CAN. Dess ansvar för väckning, ström och omstart i detta APIM är obekräftat. [NXP:s produktdata](https://www.nxp.com/products/S12XE?tab=Package_Quality_Tab) | 28–31 |
| U39, U60 | NXP `TJA1041AT/C` | Transceivrar för höghastighets-CAN med vilolägen. Vilken fordonsbuss som hör till respektive krets kräver kopplingsunderlag. [NXP:s beskrivning](https://www.nxp.com/docs/en/application-note/AN00094.pdf) | 20 för U39, 24–26 för U60 |
| U33 | Cirrus Logic `CS42448-DQZ` | Flerkanalig ljudcodec med sex A/D- och åtta D/A-kanaler. Vilka av dem Ford använder för mikrofon och ljudutgång framgår först av signaldragningen. [Cirrus Logic](https://www.cirrus.com/products/cs42448) | 32–33 |
| U51 och gruppen nära U29 | TI `WE245Q` | **SN74AVC8T245-Q1**, dubbelmatad 8-bitars nivåomvandlare med styrbar riktning. U51 syns vid CN8. Nära U29 sitter ytterligare fyra liknande kapslar, varav U73, U74 och U85 kan lokaliseras. Märkningen och referensen för den fjärde i gruppen är osäkra. Kapslarnas kontakter på fyra sidor stämmer med VQFN-24. [TI:s datablad och märkningstabell](https://www.ti.com/lit/ds/symlink/sn74avc8t245-q1.pdf#page=23) | 22, 34–35, 38–44 |
| U103 | TI `4T245Q` | **SN74AVC4T245-Q1**, 4-bitars nivåomvandlare i VQFN-16. [TI:s märkningstabell](https://www.ti.com/lit/ds/sces792a/sces792a.pdf#page=24) | 22–23 |
| U5, U6, U8 | onsemi `MC33` / `204` | **MC33204**, fyrdubbel operationsförstärkare. Tillverkarens märkdiagram motsvarar TSSOP-14. [Onsemis datablad](https://www.onsemi.com/download/data-sheet/pdf/mc33201-d.pdf) | 22–23 för U8, 32 för U5 och 33 för U6 |
| U95 | `MITSUMI`, `1610102233` | Metallkapslad modul. Exakt modell och funktion är obekräftade. | 13–14, 19–21 |
| U35, U44 | Svag eller oläslig text | U35 har NXP-logotyp och sju ben per sida. U44 sitter intill Y3. Exakta artikelnummer är öppna. | 24–26, 38–44 |
| U15 | 24 numrerade lödpaddar och en central metallyta | Obestyckad komponentplats med synliga paddar. | 28–29, 35, 45–48 |
| Övriga småkretsar | Bland annat U9, U23 och U83 | Komponenterna syns, men identifieringen är öppen. | 22–23, 32–33 |

## Vad Windows CE själv rapporterar

Tre foton av skärmen i Kontrollpanelen → System i bilen, tagna den 30 november 2026. Vilka program som var igång när bilderna togs är inte antecknat.

| Flik | Avläst | Kommentar |
|---|---|---|
| General | Microsoft Windows CE, version 6.00. Processortyp `Freescale, ArmCortexA…` (fältet är avkortat på skärmen). Minne **495084 KB RAM**. | Stämmer med U1 ovan och med körloggens 483 MB. Monterat RAM är 512 MiB = 524288 KB, så 29204 KB (cirka 28,5 MiB) syns inte för Windows CE. Troligen reserveras det före systemstarten, till exempel för bildminne, men det är inte kontrollerat. |
| Memory | Programminne: allokerat **494956 KB**, använt **323744 KB** (cirka 65 %, alltså cirka 167 MiB ledigt). Lagringsminne: allokerat **128 KB**, använt visas som **−321616 KB**. | Nästan allt RAM är programminne. Lagringsminnet har bara 128 KB allokerat. Det negativa talet är en orimlig avläsning, troligen ett visningsfel i kontrollpanelen. Orsaken är inte utredd. |
| Device Name | Enhetsnamnet är `SYNC_` följt av enhetens serienummer. Beskrivningsfältet är tomt. | Samma serienummer som `s2am`-jobben tar med `--serial`. |

## Kristaller och strömdelar

| Del | Vad bilderna visar | Bilder |
|---|---|---|
| Y3, Y1, Y4 | Y3 är märkt `DA552C`. Y1 och platsen Y4 syns också. Frekvenserna är obekräftade. | 37, 39–44, 47–48 |
| L29 och spolen nära U33 | L29 är märkt `473` och `D`. Vid U33 finns en Coilcraft-spole märkt `153` och `D`. Koderna motsvarar normalt 47 respektive 15 µH. [Coilcrafts värdetabell](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/sd/sd43/) | 29–33 |
| Spolar vid U29 | Tre märkta `222D`, en märkt `152D`. Trolig tolkning är 2,2 respektive 1,5 µH. Vilka spänningsmatningar de hör till är okänt. | 38–44 |
| Elektrolytkondensatorer | Bild 29 visar fyra större Nichicon-kondensatorer vid U36. På läsbara toppar står `680 µF` och `35 V`. Två mindre har texten `330V` och `WZ`. Enligt Nichicons märkschema är de 330 µF, 35 V. [Nichicons UWZ-datablad](https://www.nichicon.com/en-us/datasheet/4254/) | 28–31, 36–37 |
| Gula kondensatorer | Polariserade komponenter med plusmarkering, bland annat `107A` i närheten av U33. Tantal är en möjlig komponenttyp. | 32–33 |
| Q23, Q26 | SO-8 med Siliconix-logotyp och märkning som stämmer med `Q4401E`. Trolig identifiering är Vishay **SQ4401EY**, P-kanals MOSFET. Dess uppgift på kortet är okänd. [Vishays produktdata](https://www.vishay.com/en/product/65901/) | 24–26 |
| D35, D36, D65 | Bestyckade diodplatser. Typnummer och skyddsfunktion är obekräftade. | 24–26 |

## Kontakter, obestyckade platser och testpunkter

| Ref. | Vad bilderna belägger | Bilder |
|---|---|---|
| CN9, CN3 | Monterad stor flerradig kontakt samt en mindre kontakt i skyddshus. Stiftfunktionerna och CN3:s destination kräver kopplingsunderlag. | 1–2, 30–33 |
| CN2, CN6 | Obestyckade kontaktplatser med korttrycken `USB2` och `1394` (FireWire). Stöd i programvara och kringkomponenter är obekräftat. | 32–33 |
| CN7, CN8 | CN7 är den obestyckade kontaktytan vid `DEBUG`. CN8 sitter vid en monterad kontakt på andra sidan kortet. | 22–24, 32–33 |
| CN5, CN4 | Två hål vardera vid `EOL` respektive `W-DOG`. | 28–31, 47–48 |
| CN1, CN11 | CN1 har ytmonteringspaddar. Det separata femhålsfältet är **CN11**. Funktionerna är okända. | 19–21, 29 |
| TP16, TP18, TP21 | Numrerade testpunkter. Signalerna är okända. | 28–29 |

**Omstarterna i #7.** `W-DOG` talar för en watchdog-relaterad funktion vid CN4. För att knyta den till omstarterna behövs belägg för vilken krets och signal hålen är anslutna till, samt vad som faktiskt initierar omstarten. Bilderna ger inget stöd för att CN4 kan stänga av en watchdog.
