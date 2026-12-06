from engine import generate
from main import Request
from copy import deepcopy
stock={'雞蛋':{'name':'雞蛋','quantity':2,'unit':'顆'}}
valid={'recipes':[{'name':'煮蛋','minutes':10,'servings':2,'amounts':[{'name':'雞蛋','quantity':2,'unit':'顆'}],'steps':['煮至全熟']}]}
def test_retry():
    bad=deepcopy(valid);bad['recipes'][0]['minutes']=99
    responses=iter([bad,valid]);r=generate(stock,Request(),set(),lambda p:next(responses));assert [x['status'] for x in r['trace']]==['retry','pass']
def test_shortage():
    bad=deepcopy(valid);bad['recipes'][0]['amounts'][0]['quantity']=3
    assert not generate(stock,Request(allow_missing=False),set(),lambda p:bad)['recipes']
    assert generate(stock,Request(),set(),lambda p:bad)['recipes'][0]['missing']==['雞蛋']
def test_empty():
    assert len(generate(stock,Request(),set(),lambda p:{'recipes':[]})['trace'])==3
def test_exclusion():
    assert not generate(stock,Request(exclusions=['雞蛋']),set(),lambda p:valid)['recipes']
def test_expired():
    assert not generate(stock,Request(),{'雞蛋'},lambda p:valid)['recipes']
def test_provider_error():
    def fail(p):raise RuntimeError('secret')
    r=generate(stock,Request(),set(),fail);assert len(r['trace'])==3 and 'secret' not in str(r)
