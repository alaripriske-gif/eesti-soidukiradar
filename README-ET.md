# Eesti sõidukiradar – stardipakett

See on algversioon, mis loeb RSS/Atom vooge ja saadab uued kirjed Telegrami.
See EI sisalda veel ühtegi kinnitatud Eesti kuulutusportaali voogu. `feeds.json`
on praegu tühi ning robot ei leia kuulutusi enne, kui sinna lisatakse toimivad
ja lubatud RSS/Atom allikad.

## Vajalikud GitHubi saladused

Repository → Settings → Secrets and variables → Actions → New repository secret

Lisa:
- `TELEGRAM_BOT_TOKEN` – BotFatheri token (ära pane seda faili).
- `TELEGRAM_CHAT_ID` – sinu Telegrami vestluse ID.

## Allikad

Lisa `feeds.json` faili RSS/Atom voogude URL-id JSON massiivina, näiteks:
```json
[
  "https://example.com/feed.xml"
]
```
Näidis-URL on ainult vorminäide, mitte päris kuulutusallikas.

## Tähtsad piirangud

- Kontroll toimub GitHub Actionsi ajakava järgi, tavaliselt umbes iga 5 minuti järel,
  kuid käivitumine võib viibida; see ei ole garanteeritud reaalaja teenus.
- Robot loeb ainult RSS/Atom vooge. See ei tähenda, et Auto24, Soov, Okidoki,
  Facebook Marketplace või grupid oleksid automaatselt kaetud.
- Iga portaali puhul tuleb eraldi kontrollida, kas avalik voog või ametlik API on
  olemas ja kas selle kasutamine on lubatud.
- Hinna tuvastamine on lihtne tekstipõhine kontroll. Kui hinda ei leita,
  saadetakse kuulutus kontrollimiseks; kui leitud hind ületab 1000 €, jäetakse
  see vahele.
- Algversioon ei tunne veel usaldusväärselt kõiki sõidukikategooriaid.
