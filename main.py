import os, sqlite3, json
from pathlib import Path
from contextlib import contextmanager
from datetime import date
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
BASE=Path(__file__).parent
app=FastAPI(title='Fridge Remix', docs_url=None if os.getenv('FRIDGE_PASSWORD') else '/docs', redoc_url=None if os.getenv('FRIDGE_PASSWORD') else '/redoc')
from security import guard
app.middleware('http')(guard)
@app.get('/health')
def health(): return {'status':'ok'}
@contextmanager
def db():
    with sqlite3.connect(os.getenv('FRIDGE_DB',str(BASE/'fridge.db'))) as c:
        c.row_factory=sqlite3.Row
        c.execute('CREATE TABLE IF NOT EXISTS ingredients (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, quantity REAL NOT NULL, unit TEXT NOT NULL, expiry TEXT)')
        yield c
class Ingredient(BaseModel):
    name:str=Field(min_length=1,max_length=80)
    quantity:float=Field(gt=0,allow_inf_nan=False)
    unit:str=Field(min_length=1,max_length=20)
    expiry:date|None=None
    @field_validator("name","unit")
    @classmethod
    def nonblank(cls,v):
        if not v.strip(): raise ValueError("不可空白")
        return v.strip()
class Request(BaseModel):
    minutes:int=Field(default=30,ge=5,le=180)
    preference:str=Field(default='一般',max_length=200)
    exclusions:list[str]=Field(default_factory=list,max_length=20)
    servings:int=Field(default=2,ge=1,le=8)
    style:str=Field(default="不限",max_length=40)
    allow_missing:bool=True
    rescue:bool=False
class Recipe(BaseModel):
    name:str
    minutes:int=Field(gt=0)
    ingredients:list[str]=Field(min_length=1)
    steps:list[str]=Field(min_length=1)
    missing:list[str]=[]
@app.get('/api/ingredients')
def ingredients():
    with db() as c:return [dict(r) for r in c.execute('SELECT * FROM ingredients ORDER BY expiry IS NULL, expiry, name')]
@app.post('/api/ingredients')
def add(i:Ingredient):
    try:
        with db() as c:
            cur=c.execute('INSERT INTO ingredients(name,quantity,unit,expiry) VALUES(?,?,?,?)',(i.name.strip(),i.quantity,i.unit,i.expiry.isoformat() if i.expiry else None));return {'id':cur.lastrowid}
    except sqlite3.IntegrityError:raise HTTPException(409,'食材已存在，請編輯原項目')
@app.put('/api/ingredients/{id}')
def update(id:int,i:Ingredient):
    try:
        with db() as c:
            if not c.execute('UPDATE ingredients SET name=?,quantity=?,unit=?,expiry=? WHERE id=?',(i.name.strip(),i.quantity,i.unit,i.expiry.isoformat() if i.expiry else None,id)).rowcount:raise HTTPException(404,'找不到食材')
    except sqlite3.IntegrityError:raise HTTPException(409,'食材名稱重複')
    return {'ok':True}
@app.delete('/api/ingredients/{id}')
def delete(id:int):
    with db() as c:
        if not c.execute('DELETE FROM ingredients WHERE id=?',(id,)).rowcount:raise HTTPException(404,'找不到食材')
    return {'ok':True}
SAMPLES=[dict(name='番茄炒蛋',minutes=10,ingredients=['番茄','雞蛋'],steps=['番茄洗淨切塊，雞蛋打散。','以少量油炒蛋至凝固後盛起。','炒軟番茄，加入雞蛋炒至全熟。']),dict(name='洋蔥雞肉丼',minutes=25,ingredients=['雞胸肉','洋蔥','白飯'],steps=['洋蔥切絲，雞肉切小塊。','將洋蔥與雞肉加水燉煮，雞肉中心達74°C。','盛在加熱至熱透的白飯上。']),dict(name='番茄洋蔥湯',minutes=15,ingredients=['番茄','洋蔥'],steps=['洗淨番茄與洋蔥並切塊。','加水煮沸後轉小火煮至軟熟。','依喜好調味。'])]
def validate(r,available,q):
    if r.minutes>q.minutes:raise ValueError('料理時間超過限制')
    if any(x and x in ' '.join([r.name,*r.ingredients,*r.steps]) for x in q.exclusions):raise ValueError('包含排除食材')
    r.missing=[x for x in r.ingredients if x not in available]
    if not set(r.ingredients)&set(available):raise ValueError('未使用現有食材')
    return r
@app.post('/api/recipes')
def recipes(q:Request):
    all_rows=ingredients()
    expired_names={i['name'] for i in all_rows if i['expiry'] and i['expiry']<date.today().isoformat()}
    available=[i['name'] for i in all_rows if i['name'] not in expired_names]
    if not available:return {'mode':'demo','recipes':[],'note':'請先新增未過期食材'}
    if os.getenv('GEMINI_API_KEY'):
        from engine import generate
        rows=ingredients()
        stock={i['name']:i for i in rows if not i['expiry'] or i['expiry']>=date.today().isoformat()}
        expired={i['name'] for i in rows if i['expiry'] and i['expiry']<date.today().isoformat()}
        result=generate(stock,q,expired)
        from extras import nutrition
        for r in result['recipes']: r['nutrition']=nutrition(r['amounts'],r['servings'])
        if q.rescue: result['recipes'].sort(key=lambda r: -sum(1 for n in r['ingredients'] if n in stock and stock[n]['expiry'] and 0<=(date.fromisoformat(stock[n]['expiry'])-date.today()).days<=3))
        return result
    result=[]
    for sample in SAMPLES:
        try:
            if expired_names.intersection(sample["ingredients"]): continue
            r=validate(Recipe(**sample),available,q)
            if q.allow_missing or not r.missing:result.append(r)
        except ValueError:pass
    return {'mode':'demo','recipes':sorted(result,key=lambda r: (-sum(1 for i in ingredients() if q.rescue and i['name'] in r.ingredients and i['expiry'] and 0<=(date.fromisoformat(i['expiry'])-date.today()).days<=3),len(r.missing))),'note':'示範食譜，尚未使用 AI；飲食偏好、份量、風格與用量未套用。基本調味料需自行確認。'}
from vision import Photo, recognize
@app.post('/api/vision')
def vision(photo:Photo):
    return recognize(photo)

@app.post('/api/ingredients/batch')
def batch(items:list[Ingredient]):
    if not 1<=len(items)<=30: raise HTTPException(422,'請選擇 1 至 30 項食材')
    if any(not i.name.strip() or not i.unit.strip() for i in items): raise HTTPException(422,'名稱與單位不可空白')
    try:
        with db() as c:
            c.executemany('INSERT INTO ingredients(name,quantity,unit,expiry) VALUES(?,?,?,?)',[(i.name.strip(),i.quantity,i.unit.strip(),i.expiry.isoformat() if i.expiry else None) for i in items])
    except sqlite3.IntegrityError: raise HTTPException(409,'食材名稱重複，未儲存任何項目，請修改或移除重複食材')
    return {'added':len(items)}

from extras import install
install(app,db)
app.mount('/',StaticFiles(directory=BASE/'static',html=True),name='static')
