# Presentazione Portale SLA

File pubblicati (dentro il portale, cartella `frontend/public/presentazione/`):

| File | Uso |
|---|---|
| `/presentazione/index.html` | Slide per il proiettore. → avanti, ← indietro, F schermo intero, A voce + sottotitoli, S sottotitoli |
| `/presentazione/index.html?auto=1` | Parte da sola con voce e sottotitoli (premi "Avvia") |
| `/presentazione/relatore.html` | Testo per il relatore, stampabile |
| `/presentazione/presentazione-portale-sla.mp4` | Video da mandare a chi non c'era (5 minuti) |

Rigenerare (solo ambiente di sviluppo, dalla cartella `backend`):
1. `python ../presentazione/seed_demo.py seed`: crea i dati di esempio (`clean` per toglierli)
2. `python ../presentazione/cattura.py`: schermate del portale
3. `EMERGENT_LLM_KEY=... python ../presentazione/tts.py`: voce (solo se cambiano i testi)
4. `python ../presentazione/build.py`: slide e testo relatore
5. `python ../presentazione/video.py`: video MP4

I testi stanno tutti in `contenuti.py`.
