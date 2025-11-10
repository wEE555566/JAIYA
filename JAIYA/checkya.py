from fastapi import FastAPI
import requests

app = FastAPI()

def normalize(name):
    return name.strip().lower().replace(" ", "-")

@app.get("/fast-check")
def fast_check(drug1: str, drug2: str):
    drug1_url = normalize(drug1)
    drug2_check = drug2.strip().lower()

    url = f"https://www.drugs.com/drug-interactions/{drug1_url}-index.html"

    try:
        res = requests.get(url, timeout=10)
        if res.status_code != 200:
            return "ไม่เจอ"

        html = res.text.lower()

        if drug2_check in html:
            return "ไม่ได้"
        else:
            return "ได้"

    except:
        return "ไม่เจอ"