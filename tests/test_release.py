from fastapi.testclient import TestClient
from main import app

def test_security(tmp_path,monkeypatch):
    monkeypatch.setenv('FRIDGE_DB',str(tmp_path/'test.db'))
    monkeypatch.setenv('FRIDGE_PASSWORD','test-password')
    c=TestClient(app)
    assert c.get('/').status_code==401
    assert c.get('/api/ingredients',auth=('fridge','wrong')).status_code==401
    c=TestClient(app); c.auth=('fridge','test-password')
    assert c.get('/health').json()=={'status':'ok'}
    assert c.get('/').headers['X-Frame-Options']=='DENY'
    assert c.post('/api/ingredients',json={},headers={'sec-fetch-site':'cross-site'}).status_code==403
    assert c.post('/api/ingredients',data={}).status_code==415
    assert c.post('/api/ingredients',json={},headers={'content-length':'9000000'}).status_code==413
    assert c.post('/api/ingredients',json={'name':' ','unit':'g','quantity':1}).status_code==422

def test_expired_demo(tmp_path,monkeypatch):
    monkeypatch.setenv('FRIDGE_DB',str(tmp_path/'test.db'))
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    monkeypatch.delenv('FRIDGE_PASSWORD',raising=False)
    c=TestClient(app)
    for name,expiry in [('番茄','2000-01-01'),('雞蛋',None)]:
        assert c.post('/api/ingredients',json={'name':name,'unit':'顆','quantity':2,'expiry':expiry}).status_code==200
    assert c.post('/api/recipes',json={'minutes':30}).json()['recipes']==[]
