# Speech Firmware

In deze map vind je de firmware en tooling voor de **Speech** assistant van het project.
De broncode, trainingscode en modellen zijn opgesplitst in aparte submappen voor overzicht en onderhoudbaarheid.  

## Mappenstructuur

- `src/`  
  Bevat de runtime code van de speech assistant.   

- `models/`  
  Bevat de getrainde modelbestanden die door de code in `src` worden ingeladen.  

## Vereisten

- Python **3.10** geïnstalleerd op je systeem. 
- Pip (wordt normaal meegeleverd met recente Python‑installaties).  
- Alle Python‑dependencies staan opgesomd in `requirements.txt` in deze map.   

## Omgeving opzetten

1. Navigeer naar de Speech map:
```bash
cd firmware/Speech
```

2. Installeer alle benodigde libraries uit `requirements.txt`:
```bash
pip install -r requirements.txt
```

Deze instructie installeert alle vereiste Python‑pakketten voor de speech assistant en de trainingsscripts.  

## Speech assistant runnen

1. Navigeer naar de `src` map:
```bash
cd src
```

2. Start de speech assistant:
```bash
python3.10 smart_assistant.py
```

Hierbij wordt het model uit de `models` map geladen zoals gedefinieerd in de code.

## Model trainen of hertrainen

1. Navigeer naar de `src` map:
```bash
cd src
```

2. Voer het trainingsscript uit:
```bash
python3.10 train.py
```

3. Het getrainde model wordt in de `models` map geplaatst of overschreven, afhankelijk van de implementatie.  
