from pydantic import BaseModel, Field
from datetime import date
import json
from fastapi import HTTPException
# illustrative per 100g values: kcal, protein, fat, carbohydrate
NUTRI={'雞胸肉':(120,22.5,2.6,0),'番茄':(18,.9,.2,3.9),'洋蔥':(40,1.1,.1,9.3),'白飯':(130,2.7,.3,28.2),'雞蛋':(143,12.6,9.5,.7)}
def nutrition(amounts,servings=1):
    total=[0.0]*4; unknown=[]
    for a in amounts:
        n=a['name']; u=a['unit']; q=a['quantity']
        if n not in NUTRI or u not in ('g','克','kg','公斤'): unknown.append(n); continue
        for j,v in enumerate(NUTRI[n]):total[j]+=v*q*(1000 if u in ('kg','公斤') else 1)/100/servings
    return dict(zip(('kcal','protein','fat','carbs'),[round(x,1) for x in total]))|{'unknown':unknown,'complete':not unknown,'note':'每人份示範估算；未涵蓋食材不計入，不可視為完整營養值。'}
class Saved(BaseModel):
    recipe:dict
    mode:str=Field(max_length=20)
class Shopping(BaseModel):
    name:str=Field(min_length=1,max_length=80)
    quantity:float|None=Field(default=None,gt=0,allow_inf_nan=False)
    unit:str=Field(default='',max_length=20)
    done:bool=False
class Used(BaseModel):
    id:int
    quantity:float=Field(gt=0,allow_inf_nan=False)
    unit:str=Field(min_length=1,max_length=20)
class Cook(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    used:list[Used]=Field(min_length=1,max_length=30)
    token:str=Field(min_length=8,max_length=100)
def install(app,db):
    def tables(c):
        c.execute('CREATE TABLE IF NOT EXISTS favorites(id INTEGER PRIMARY KEY, payload TEXT NOT NULL UNIQUE)')
        c.execute('CREATE TABLE IF NOT EXISTS shopping(id INTEGER PRIMARY KEY, name TEXT, quantity REAL, unit TEXT, done INTEGER, UNIQUE(name,unit))')
        c.execute('CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, token TEXT UNIQUE, name TEXT, used TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)')
    @app.get('/api/favorites')
    def favorites():
        with db() as c:
            tables(c); return [dict(id=r['id'],**json.loads(r['payload'])) for r in c.execute('SELECT * FROM favorites ORDER BY id DESC')]
    @app.post('/api/favorites')
    def save(x:Saved):
        with db() as c:
            tables(c); c.execute('INSERT OR IGNORE INTO favorites(payload) VALUES(?)',(json.dumps(x.model_dump(),ensure_ascii=False,sort_keys=True),));return {'ok':True}
    @app.delete('/api/favorites/{id}')
    def remove(id:int):
        with db() as c: tables(c);c.execute('DELETE FROM favorites WHERE id=?',(id,));return {'ok':True}
    @app.get('/api/shopping')
    def shopping():
        with db() as c: tables(c);return [dict(r) for r in c.execute('SELECT * FROM shopping ORDER BY id')]
    @app.post('/api/shopping')
    def shop(x:Shopping):
        with db() as c:
            tables(c);c.execute('INSERT INTO shopping(name,quantity,unit,done) VALUES(?,?,?,?) ON CONFLICT(name,unit) DO UPDATE SET quantity=excluded.quantity,done=excluded.done',(x.name,x.quantity,x.unit,x.done));return {'ok':True}
    @app.delete('/api/shopping/{id}')
    def unshop(id:int):
        with db() as c:tables(c);c.execute('DELETE FROM shopping WHERE id=?',(id,));return {'ok':True}
    @app.get('/api/history')
    def history():
        with db() as c:tables(c);return [dict(id=r['id'],name=r['name'],created=r['created'],used=json.loads(r['used'])) for r in c.execute('SELECT * FROM history ORDER BY id DESC')]
    @app.post('/api/cook')
    def cook(x:Cook):
        with db() as c:
            tables(c);c.execute('BEGIN IMMEDIATE')
            if c.execute('SELECT id FROM history WHERE token=?',(x.token,)).fetchone():return {'ok':True,'duplicate':True}
            if len({u.id for u in x.used})!=len(x.used):raise HTTPException(422,'食材重複')
            used=[]
            for u in x.used:
                r=c.execute('SELECT * FROM ingredients WHERE id=?',(u.id,)).fetchone()
                if not r or r['unit']!=u.unit or r['quantity']<u.quantity or (r['expiry'] and r['expiry']<date.today().isoformat()):raise HTTPException(409,'庫存不足、單位不符或食材已過期')
                used.append({'name':r['name'],'quantity':u.quantity,'unit':u.unit})
                if r['quantity']==u.quantity:c.execute('DELETE FROM ingredients WHERE id=?',(u.id,))
                else:c.execute('UPDATE ingredients SET quantity=quantity-? WHERE id=?',(u.quantity,u.id))
            c.execute('INSERT INTO history(token,name,used) VALUES(?,?,?)',(x.token,x.name,json.dumps(used,ensure_ascii=False)));return {'ok':True}
