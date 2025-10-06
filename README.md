# Extract-table-from-image
API simples para extrair tabelas de imagens usando Tesseract + FastAPI.

## Instalação local
```bash
git clone https://github.com/daltonosjacintodagama03/Extract-table-from-image.git
cd Hackathon-RCS
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
sudo apt install tesseract-ocr
uvicorn app.main:app --reload

