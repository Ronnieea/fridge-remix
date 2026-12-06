import io,json
import gemini,engine,vision

def test_gemini_text_and_image(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','fake-key')
    monkeypatch.setenv('GEMINI_MODEL','test-model')
    calls=[]
    def fake(req,timeout):
        calls.append(json.loads(req.data)); assert req.get_header('X-goog-api-key')=='fake-key'; assert 'test-model:generateContent' in req.full_url
        return io.BytesIO(json.dumps({'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'{"items": []}'}]}}]}).encode())
    monkeypatch.setattr(gemini.urllib.request,'urlopen',fake)
    assert engine.request_model({'request':{}})=={'items':[]}
    assert vision.provider('abc')=={'items':[]}
    assert calls[0]['generationConfig']['responseMimeType']=='application/json'
    assert calls[1]['contents'][0]['parts'][1]['inlineData']['data']=='abc'
