
from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import io, json, math, os
from PIL import Image

app = FastAPI(title="Rinnenheld Website & Quote API")
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

# Serve static site from /public
STATIC_DIR = os.path.join(os.path.dirname(__file__), "public")
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")

# Pricing rules
PRICING_PATH = os.path.join(os.path.dirname(__file__), "pricing_rules.json")
with open(PRICING_PATH,'r',encoding='utf-8') as f:
    PRICING = json.load(f)

def analyze_image_stub(image_bytes: bytes):
    # Simple placeholder analysis
    im = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    w,h = im.size
    stories = 1 if h < 900 else 2 if h < 1600 else 3
    est_length_m = max(8, min(40, int(w/150)))
    return dict(gutter_length_m=est_length_m, stories=stories, debris_level='mittel',
                gutter_guard=False, access_complexity='normal', confidence=0.55)

def price_from_features(feat: dict) -> dict:
    base = PRICING['base_per_meter']
    L = max(0, float(feat['gutter_length_m']))
    price = L * base
    why = [f"Grundpreis {base} €/m × {int(L)} m"]
    st = 3 if int(feat['stories']) >= 3 else int(feat['stories'])
    pct = PRICING['surcharge']['stories'][str(st)]
    price *= (1+pct)
    if pct>0: why.append(f"+{int(pct*100)}% für {st} Etagen")
    if feat['debris_level']=='hoch':
        price *= (1+PRICING['surcharge']['debris_high'])
        why.append(f"+{int(PRICING['surcharge']['debris_high']*100)}% für starke Verschmutzung")
    if feat['gutter_guard']:
        price += PRICING['surcharge']['guard_flat']
        why.append(f"+{PRICING['surcharge']['guard_flat']} € für Laubschutzgitter")
    if feat['access_complexity']=='schwer':
        price *= (1+PRICING['surcharge']['access_hard'])
        why.append(f"+{int(PRICING['surcharge']['access_hard']*100)}% für erschwerte Zugänglichkeit")
    price = max(price, PRICING['minimum_total'])
    price = int(math.ceil(price/5.0)*5)
    return dict(price_eur=price, reasoning='; '.join(why))

@app.post('/api/quote')
async def quote(image0: UploadFile, 
                image1: Optional[UploadFile] = None, image2: Optional[UploadFile] = None,
                zip: str = Form(default=''), email: str = Form(default=''),
                length_m: Optional[float] = Form(default=None),
                stories: Optional[int] = Form(default=None),
                debris: Optional[str] = Form(default=None),
                guard: Optional[str] = Form(default=None),
                access: Optional[str] = Form(default=None)):
    features = {'gutter_length_m':0,'stories':1,'debris_level':'mittel','gutter_guard':False,'access_complexity':'normal','confidence':0.0}
    for f in [image0, image1, image2]:
        if f is None: continue
        content = await f.read()
        ffeat = analyze_image_stub(content)
        features['gutter_length_m'] = max(features['gutter_length_m'], ffeat['gutter_length_m'])
        features['stories'] = max(int(features['stories']), int(ffeat['stories']))
        features['confidence'] = max(features['confidence'], ffeat['confidence'])
    if length_m is not None: features['gutter_length_m'] = float(length_m)
    if stories is not None: features['stories'] = int(stories)
    if debris is not None: features['debris_level'] = debris
    if guard is not None: features['gutter_guard'] = (guard.lower()=='ja')
    if access is not None: features['access_complexity'] = access
    quote = price_from_features(features)
    return JSONResponse({**quote, 'features': features, 'zip': zip, 'email': email})
