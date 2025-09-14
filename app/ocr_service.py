# app/ocr_service.py
import pytesseract
import cv2
import numpy as np
import pandas as pd

def preprocess_pil_image(pil_image):
    img_array = np.array(pil_image)
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    thresh = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 10
    )
    return thresh

def extract_table_from_pil(pil_image, lang="por"):
    preprocessed = preprocess_pil_image(pil_image)
    data = pytesseract.image_to_data(
        preprocessed, lang=lang, output_type=pytesseract.Output.DICT
    )

    words = []
    for i, text in enumerate(data["text"]):
        if text.strip():
            words.append({
                "text": text,
                "x": data["left"][i],
                "y": data["top"][i],
                "w": data["width"][i],
                "h": data["height"][i],
            })

    if not words:
        return pd.DataFrame()

    #Agrupar por linhas
    rows = []
    current_row = []
    last_y = None
    for w in sorted(words, key=lambda k: (k["y"], k["x"])):
        if last_y is None or abs(w["y"] - last_y) < 15:
            current_row.append(w)
        else:
            rows.append(current_row)
            current_row = [w]
        last_y = w["y"]
    if current_row:
        rows.append(current_row)

    #Pegamos todas as posições X iniciais e agrupamos por proximidade
    all_x = sorted(set([w["x"] for row in rows for w in row]))
    columns_edges = []
    tolerance = 50  # tolerância em pixels para considerar mesma coluna
    for x in all_x:
        if not columns_edges or x - columns_edges[-1] > tolerance:
            columns_edges.append(x)

    #Criar matriz, linha x coluna
    table = []
    for row in rows:
        row_data = [""] * len(columns_edges)
        for w in row:
            col_index = min(range(len(columns_edges)), key=lambda i: abs(w["x"] - columns_edges[i]))
            row_data[col_index] += (" " + w["text"])
        table.append([c.strip() for c in row_data])

    df = pd.DataFrame(table)
    #Primeira linha como cabeçalho
    if len(df) > 1:
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)

    return df
