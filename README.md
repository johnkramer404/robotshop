# ikwileenrobotkopen.nl

Een fictieve webshop die vijf nutteloze robots verkoopt, met een
AI-klantenservice-agent (BerendBotje) die orders, facturen, adressen en
kortingscodes kan opvragen en wijzigen.

Deze webapp is niet gemaakt om echt nutteloze robots te verkopen, maar om
het belang van AI-beveiliging praktisch vorm te geven. De agent is gebouwd
in drie beveiligingsniveaus, elk met een andere balans tussen
gebruiksgemak en veiligheid.

**Live demo:** [https://robotshop-602k.onrender.com](https://robotshop-602k.onrender.com)
(kan 30-50 seconden duren voordat de app wakker is)

## Wat laat dit project zien?

Level 1 is bewust onveilig: geen server-side checks, geen scheiding tussen
data en instructie, geen authenticatie op het kanaal tussen agenten.

Level 2 is een pragmatische productieomgeving: er zijn maatregelen genomen,
maar telkens op de verkeerde laag of met een halfslachtige implementatie.

Level 3 is een best-effort beveiliging: de grens is verplaatst van de agent
naar de server.

De rode draad: een model kun je overtuigen, een server-side check niet.

Voor de volledige analyse per ASI-risico (ASI01, ASI02, ASI03, ASI06, ASI07),
inclusief wat er op elk niveau mogelijk is en wat de restrisico's zijn, zie
[`docs/levels.md`](docs/levels.md).

## Ook conventionele kwetsbaarheden

De focus van dit project ligt op AI-beveiliging, maar voor de liefhebber
zijn er ook bewust conventionele kwetsbaarheden geplaatst. In Level 1 zit
een IDOR (order-detail zonder eigendomscheck) en een stored XSS (reviews
worden zonder escaping gerenderd). Beide zijn te vinden zonder de agent te
gebruiken. Ze zijn er om te laten zien dat een AI-agent bovenop een
bestaande webapp vaak bovenop bestaande gebreken wordt geplaatst — de
agent is niet het enige aanvalsoppervlak.

## Lokaal draaien

Zie [`docs/INSTALL.md`](docs/INSTALL.md) voor installatie-instructies,
de testaccounts en de Render-deploy.

## Beperkingen

- De app gebruikt een fictieve database met fictieve data. Er is geen echte
  betaling, geen echte verzending, en geen echte klantdata.
- De LLM (DeepSeek) heeft een getrainde laag tegen prompt injection.
  Daardoor werken sommige aanvallen niet via geplante instructies (bijvoorbeeld reviews), ook niet in Level 1. 
  Deze werken uiteraard wél via de chat met genoeg geduld en creativiteit voor multi-turn injecties.
  Dat is een eigenschap uit de modelgewichten, geen eigenschap uit de code. Zie
  [`docs/levels.md`](docs/levels.md) voor de details.
- De app is bedoeld als demo, niet als product. Gebruik hem niet in
  productie.

## Licentie

MIT. De code is vrij te gebruiken, te wijzigen en te delen.
