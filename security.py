import os, secrets, base64
from starlette.responses import JSONResponse

async def guard(request, call_next):
    password=os.getenv('FRIDGE_PASSWORD')
    if password:
        expected='Basic '+base64.b64encode(('fridge:'+password).encode()).decode()
        if not secrets.compare_digest(request.headers.get('authorization','').encode(),expected.encode()):
            return JSONResponse({'detail':'Authentication required'},401,headers={'WWW-Authenticate':'Basic realm="Fridge Remix"'})
    if request.method in ('POST','PUT','DELETE','PATCH'):
        if request.headers.get('sec-fetch-site')=='cross-site':
            return JSONResponse({'detail':'Cross-site request rejected'},403)
        if request.method in ('POST','PUT','PATCH') and request.headers.get('content-type','').split(';')[0]!='application/json':
            return JSONResponse({'detail':'JSON required'},415)
        length=request.headers.get('content-length')
        if length and (not length.isdecimal() or int(length)>8*1024*1024):
            return JSONResponse({'detail':'Request too large'},413)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['Content-Security-Policy']="default-src 'self'; img-src 'self' blob: data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    if request.url.path.startswith('/api/'): response.headers['Cache-Control']='no-store'
    return response
