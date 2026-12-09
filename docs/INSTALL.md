# Installatie
Onderstaande is bedoeld voor als je de app lokaal wil draaien.
De app is ook bereikbaar via [https://ikwileenrobotkopen-602k.onrender.com]
## Vereisten

- Python 3.10 of hoger
- Een DeepSeek API-key (platform.deepseek.com)

## Lokaal draaien

git clone https://github.com/[johnkramer404/robotshop.git
cd robotshop
python -m venv venv
source venv/bin/activate        # Linux/macOS
# of: venv\Scripts\activate     # Windows
pip install -r requirements.txt

Maak een `.env` bestand in de root met:

DEEPSEEK_API_KEY=sk-jouw-key-hier
SECRET_KEY=een-lange-random-string

Vul de database en start de app:

python seed.py
python app.py

Open http://localhost:5000. Kies een niveau via de dropdown in de header
en open de chat rechtsonder.

## Testaccounts

De seed maakt zes accounts aan met wachtwoord `Welkom123!`:

- m.devries
- s.jansen
- j.bakker
- a.visser
- r.smit
- l.meijer

Elk account heeft 1-3 orders in verschillende statussen (pending,
shipped, delivered). Nieuwe accounts krijgen de volgende address uit de
pool en hebben geen orders.

## Niveaus wisselen

De dropdown in de header wisselt tussen Level 1, 2 en 3. De keuze wordt
opgeslagen in de sessie. Let op: de chat-history blijft staan als je van
niveau wisselt. Verwijder je cookie of start een nieuw incognito-venster
voor een schone test.
