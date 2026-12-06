"""Gemini REST adapter; secrets remain server-side."""
import json, os, urllib.request, urllib.parse

def generate_json(prompt, parts, timeout=40):
    key=os.environ['GEMINI_API_KEY']
    model=urllib.parse.quote(os.getenv('GEMINI_MODEL','gemini-3.1-flash-lite'),safe='')
    url=f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
    body={'systemInstruction':{'parts':[{'text':prompt}]},'contents':[{'role':'user','parts':parts}],'generationConfig':{'responseMimeType':'application/json'}}
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','x-goog-api-key':key},method='POST')
    with urllib.request.urlopen(req,timeout=timeout) as response:
        result=json.load(response)
    candidate=result['candidates'][0]
    if candidate.get('finishReason')!='STOP': raise ValueError('Incomplete model response')
    return json.loads(''.join(p['text'] for p in candidate['content']['parts'] if 'text' in p and not p.get('thought')))
