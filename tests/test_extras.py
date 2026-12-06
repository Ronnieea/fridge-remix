from fastapi.testclient import TestClient
from main import app
from extras import nutrition

def test_nutrition():
    n=nutrition([dict(name='雞胸肉',quantity=200,unit='g'),dict(name='雞蛋',quantity=1,unit='顆')],2)
    assert n['protein']==22.5 and not n['complete']
def test_persistence_and_cook(tmp_path,monkeypatch):
    monkeypatch.setenv('FRIDGE_DB',str(tmp_path/'db.sqlite'))
    c=TestClient(app)
    a=c.post('/api/ingredients',json=dict(name='番茄',quantity=3,unit='顆')).json()['id']
    b=c.post('/api/ingredients',json=dict(name='雞蛋',quantity=2,unit='顆')).json()['id']
    payload=dict(name='料理',token='test-token',used=[dict(id=a,quantity=1,unit='顆'),dict(id=b,quantity=3,unit='顆')])
    assert c.post('/api/cook',json=payload).status_code==409
    assert next(x for x in c.get('/api/ingredients').json() if x['id']==a)['quantity']==3
    payload['used'][1]['quantity']=2
    assert c.post('/api/cook',json=payload).status_code==200
    assert c.post('/api/cook',json=payload).json()['duplicate']
    assert len(c.get('/api/history').json())==1
    assert c.get('/api/ingredients').json()[0]['quantity']==2
    assert c.post('/api/favorites',json={'recipe':{'name':'料理'},'mode':'demo'}).status_code==200
    assert len(c.get('/api/favorites').json())==1
    assert c.post('/api/shopping',json={'name':'雞蛋','quantity':2,'unit':'顆'}).status_code==200
    assert c.get('/api/shopping').json()[0]['quantity']==2
