from fastapi.testclient import TestClient
from main import app

def test_flow(tmp_path,monkeypatch):
    monkeypatch.setenv('FRIDGE_DB',str(tmp_path/'test.db'))
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    c=TestClient(app)
    assert c.get('/').status_code==200
    for name in ['番茄','雞蛋']:
        r=c.post('/api/ingredients',json={'name':name,'quantity':2,'unit':'個'});assert r.status_code==200
    rows=c.get('/api/ingredients').json();assert len(rows)==2
    r=c.post('/api/recipes',json={'minutes':10}).json();assert r['mode']=='demo';assert r['recipes'][0]['missing']==[]
    assert c.post('/api/recipes',json={'minutes':10,'exclusions':['雞蛋']}).json()['recipes']==[]
    id=rows[0]['id'];assert c.put(f'/api/ingredients/{id}',json={'name':rows[0]['name'],'quantity':3,'unit':'個'}).status_code==200
    assert c.delete(f'/api/ingredients/{id}').status_code==200
    assert len(c.get('/api/ingredients').json())==1
