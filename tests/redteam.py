"""Extra independent checks. Run python3 -B tests/redteam.py."""
import copy
import itertools
import json
import math
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from pathlib import Path
from random import Random
import subprocess
import sys
import tempfile
from time import monotonic
here = Path(__file__).resolve().parent
module = here.parent
sys.path.insert(0, str(module))
from algebra import Value, radical
from plans import Game, Curve, ZERO, ONE, all_plans, subset_plans
from solver import pair, score, solve, _row_maxima
getcontext().prec = 83
rng = Random(753592)
cases = []
def dec(f):
    return D(f.numerator) / D(f.denominator)
def approx(val):
    f, r, j = val.base, val.rad, val.n
    return dec(f) + (dec(r)**(D(1)/j) if r else 0)
def checkclose(x,y):
    assert abs(x-y)<D("1e-62"), (x,y)

def replay(g,plan,s):
    # Recurse over conditional question and probe outcomes. Given that the
    # earlier tests were true, untested answers alone determine terminal harm.
    def play(i,truth,live):
        step=plan[i]
        if step=="book":
            return g.R + (ONE-g.p)*truth*g.H
        if step=="stop":
            return truth*g.H
        if step=="?":
            return g.R + g.d + (ONE-g.p)*play(i+1,truth,ONE)
        if step=="rescue":
            return live*g.B+(ONE-live)*truth*g.H
        return g.c[step]+g.t[step]*play(i+1,(truth/g.t[step] if g.t[step] else ZERO),live*s)
    return play(0,math.prod(g.t),ZERO)

def games():
    steps=0
    count=0
    for n,reps in enumerate([0,12,15,12,9,5]):
        for rep in range(reps):
            for h in range(n+2):
                def draw(a,b):
                    return str(F(rng.randint(a,b),rng.randint(1,6)))
                t=[str(F(rng.randint(0 if rep%4==0 else 5,9),9)) for _ in range(n)]
                params=dict(t=t, c=[draw(0,12) for _ in t],R=draw(0,12),
                            p=str(F(rng.randint(0,8),8)),d=draw(0,2),B=draw(0,20),H=draw(0,450),h=h)
                g=Game.parse(params)
                short=subset_plans(g)
                full=list(all_plans(g))
                cheap={}
                for r in full:
                    steps+=1
                    for s in (ZERO,F(2,7),ONE):
                        assert r.at(s)==replay(g,r.plan,s), (params,s,r)
                    if r.j>0 and r.w<=0: continue
                    cheap[(r.j,r.w)]=min(cheap.get((r.j,r.w),r.a),r.a)
                assert {(r.j,r.w):r.a for r in short}==cheap, (params,short,cheap)
                assert set(short).issubset(full)
                lo,hi=sorted([F(rng.randint(0,4),4),F(rng.randint(0,4),4)])
                item=dict(game=params,lo=str(ONE-hi),hi=str(ONE-lo))
                result=solve(item)
                if n<4:
                    fast,_=score(short,lo,hi)
                    fullscore,_=score(full,lo,hi)
                    assert min(p.gap for p in fullscore.values())==fast[result['plan']].gap
                    assert str(fast[result['plan']].gap)==result['worst_regret']
                count+=1
    print("Replay and subset DP:",count,"games,",steps,"plans, 3 exact points per plan")
def control(rows,lo,hi):
    opt,calls=score(rows,lo,hi)
    iscores={}
    mapped={r.plan:r for r in rows}
    coefficients={r.plan:(dec(r.a),dec(r.w),r.j) for r in rows}
    def cost(r,s):
        b,w,j=coefficients[r.plan]
        return b-w*(s**j if j else D(1))
    low,high=dec(lo),dec(hi)
    bounds=[(s,min(cost(r,s) for r in rows)) for s in (low,high)]
    # Independent direct evaluation at stationary points, without
    # substitution of the closed-form peak value used by solver.pair.
    for row in rows:
        best=max(cost(row,s)-base for s,base in bounds)
        a,w,j=coefficients[row.plan]
        for rival in rows:
            b,v,k=coefficients[rival.plan]
            if j!=k and j*k and w*v>0:
                st=(D(k)*v/(j*w))**(D(1)/(j-k))
                if low<st<high:
                    best=max(best,cost(row,st)-cost(rival,st))
        gold=opt[row.plan]
        x=approx(gold.survival)
        assert low-D('1e-68')<=x<=high+D('1e-68')
        checkclose(approx(gold.gap),best)
        checkclose(cost(row,x)-cost(mapped[gold.rival],x),best)
        checkclose(cost(mapped[gold.rival],x),min(cost(r,x) for r in rows))
    return calls
def order():
    ncurves=0
    ncalls=0
    for trial in range(135):
        # Nonbeneficial curves here are dominated by stop, like those
        # legitimately formed in the game.
        rows=[Curve(("stop",),ZERO,ZERO,0), Curve(("bad",),ONE,-ONE,4)]
        for i in range(rng.randrange(2,20)):
            t=F(rng.randint(1,5),rng.choice([1,1,3,5]))
            a=F(rng.randint(-3,4),rng.choice([1,3]))
            j=rng.randint(1,10)
            rows.append(Curve((i,),a,t,j))
            if i%6==0: rows.append(Curve((i,"duplicate"),a,t,j))
        rng.shuffle(rows)
        lo,hi=sorted([F(rng.randint(0,4),4),F(rng.randint(0,4),4)]) if trial%2 else (ZERO,ONE)
        ncalls+=control(rows,lo,hi)
        ncurves+=len(rows)
    print("Direct Decimal oracle:",135,"shuffled inputs,",ncurves,"curves,",ncalls,"optimized pair calls")
    entries=0
    for n in range(1,22):
        for m in [1,2,3,5,10,23]:
            j=rng.randint(2,10); k=rng.randint(1,j-1)
            rows=sorted([Curve((i,),F(rng.randrange(3)),F(rng.randrange(1,6)),j) for i in range(n)],key=lambda r:r.w)
            cols=sorted([Curve((i,),F(rng.randrange(3)),F(rng.randrange(1,6)),k) for i in range(m)],key=lambda r:-r.w)
            # Force repeated exact full-row maximizers.
            if n%3==0: cols=[Curve((i,),ONE,ONE,k) for i in range(m)]
            lo,hi=sorted([F(rng.randint(0,4),4),F(rng.randint(0,4),4)])
            found={}
            probes=[]
            def evaluate(row,col):
                probes.append((row.plan,col.plan))
                return pair(row,col,lo,hi)
            _row_maxima(rows,cols,evaluate,lambda row,p:found.update({row.plan:p}))
            golden=[max([pair(row,col,lo,hi) for col in cols],key=lambda p:p.gap) for row in rows]
            assert [found[r.plan] for r in rows]==golden
            assert [p.rival for p in golden]==sorted((p.rival for p in golden),key=lambda t:cols.index(next(c for c in cols if c.plan==t)))
            assert len(probes)<=20*(n+m)
            entries+=n*m
    print("Leftmost tie and comparison bound:",entries,"matrix entries")
def radicals():
    assert radical(F(9),F(4,9),2)==Value(F(29,3))
    assert radical(F(9),2,2)==radical(F(9),8,6)
    assert radical(F(9),2,2)<radical(F(9),F(8)+F(1,2**410),6)
    assert radical(F(9),2,2)<radical(F(9)+F(1,2**700),2,2)
    try: radical(ZERO,2,2)<radical(F(1,2**6500),2,2)
    except ArithmeticError: print("Unresolved 6500-bit offset refused as documented")
    else: print("6500-bit offset now resolved")
    p=pair(Curve(("x",),0,3,2),Curve(("y",),0,1,1),ZERO,ONE)
    print("Helper integer inputs yield exact 1/6:",p.survival==Value(F(1,6)))
    for s in [ZERO,F(1,6),ONE]:
        u=pair(Curve(("x",),ZERO,F(3),2),Curve(("y",),ZERO,F(1),1),s,s)
        assert u.survival==Value(s)
    for lo,hi in [(ZERO,F(1,6)),(F(1,6),ONE),(ZERO,ONE)]:
        u=pair(Curve(("x",),ZERO,F(3),2),Curve(("y",),ZERO,F(1),1),lo,hi)
        assert u.survival==Value(F(1,6)) and u.gap==Value(F(1,12))
def malformed():
    base=dict(game=dict(t=['1/3'],c=['7'],R='2',p='4/5',d='0',B='4',H='200',h=2),lo='0',hi='1')
    bad=[b'{"game":1,"game":{}}',b'\xff',b'0'*16385,b'['*1200+b']'*1200,b'{"lo":0}',b'{}',b'[NaN]',b'{"h":Infinity}']
    for key,vals in [('h',[True,-1,3,1.0]),('t',[['0.3'],['2'],['1/0'],[],[1],None]),('c',[[],['-1'],['1e-3'],['9'*33],['01']]),('H',[50,True,float('nan')]),('p',['2','1/03']),('lo',['2',False]),('hi',['-1',' 0'])]:
        for v in vals:
            tmp=copy.deepcopy(base)
            (tmp if key in ['lo','hi'] else tmp['game'])[key]=v
            bad.append(json.dumps(tmp).encode())
    bad.append(json.dumps(dict(base,lo="2/3",hi="1/3")).encode())
    with tempfile.TemporaryDirectory() as path:
        arg=Path(path)/'case'
        for payload in bad:
            arg.write_bytes(payload)
            proc=subprocess.run([sys.executable,'-BS',str(module/'solver.py'),str(arg)],capture_output=True)
            assert proc.returncode!=0 and b"No decision." in proc.stderr and b"Traceback" not in proc.stderr and not proc.stdout, (payload[:100],proc)
    print("Rejected malformed inputs:",len(bad))
def large():
    # Pairwise distinct denominators, all positive exposures, maximal h.
    primes=[11,13,17,19,23,29,31,37,41,43]
    g=Game.parse(dict(t=[str(F(t-1,t)) for t in primes],c=['0']*10,p='3/4',R='2',d='0',B='49',H='10000',h=11))
    st=monotonic()
    rows=subset_plans(g)
    assert len(rows)==1+10*2**9
    res,calls=score(rows,ZERO,ONE)
    elapsed=monotonic()-st
    cnt=[sum(r.j==j for r in rows) for j in range(1,11)]
    bound=sum(20*(cnt[j]+cnt[k]) for j in range(10) for k in range(j))
    assert calls<=bound
    print("n=10:",len(rows),"retained,",calls,"pair calls <=",bound, "elapsed seconds",round(elapsed,2))
if __name__=="__main__":
    for f in [radicals,malformed,order,games,large]:
        f()
