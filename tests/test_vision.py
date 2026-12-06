import base64,io
from PIL import Image
from fastapi.testclient import TestClient
from main import app
import vision

def photo():
    b=io.BytesIO();Image.new('RGB',(20,20)).save(b,'PNG');return {'image':base64.b64encode(b.getvalue()).decode()}
def test_manual(monkeypatch):
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    assert TestClient(app).post('/api/vision',json=photo()).json()['mode']=='manual'
def test_invalid():
    assert TestClient(app).post('/api/vision',json={'image':'bad'}).status_code==422
def test_ai(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','fake');monkeypatch.setattr(vision,'provider',lambda _: {'items':[{'name':'番茄','category':'蔬果'}]*2})
    assert len(TestClient(app).post('/api/vision',json=photo()).json()['items'])==1
def test_batch_atomic(monkeypatch,tmp_path):
    monkeypatch.setenv('FRIDGE_DB',str(tmp_path/'test.db'));c=TestClient(app);a={'name':'蛋','quantity':2,'unit':'顆'}
    assert c.post('/api/ingredients/batch',json=[a,a]).status_code==409
    assert c.get('/api/ingredients').json()==[]
    assert c.post('/api/ingredients/batch',json=[a]).json()['added']==1
