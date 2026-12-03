"""Double-averaged twelve-class binary and 24-class Golomb window inequalities."""
from fractions import Fraction as F
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent
J=BASE.parent/"dec04_joint"
DUAL=BASE.parent/"dec04_coverage_dual"
sys.path[:0]=[str(J),str(DUAL)]
import golomb
import boundary

T=44000
B=2152
BG=16380

def correlations():
    w=[i*(T+1-i)*((T+1)**2+i*(T+1-i)) for i in range(1,T+1)]
    initial=[sum(u*v for u,v in zip(w,w[d:])) for d in range(10)]
    delta=[]
    while initial:
        delta.append(initial[0])
        initial=[v-u for u,v in zip(initial,initial[1:])]
    C=[]
    for _ in range(T):
        C.append(delta[0])
        for i in range(9):delta[i]+=delta[i+1]
    if not all(x>y>0 for x,y in zip(C,C[1:])):raise ValueError("outer lag weight")
    return C

def parameters():
    spec=spec_from_file_location("cross_lag",BASE.parent/"dec04_cross_lag"/"verify.py")
    cross=module_from_spec(spec);spec.loader.exec_module(cross)
    d=golomb.read_inputs()
    den=int(d["window_denominator"])
    r=list(map(int,d["window_correlations"]))
    # The autocorrelations used below are computed from the raw rational tables.
    golomb.load_and_verify_window(d["table_ascii"],d["rational_window_inputs"],den,r,F(d["window_table_excess"]))
    C=correlations();mass=sum(C[1:])
    db=F(sum(i*v for i,v in enumerate(C)),mass)
    theta=F(sum((u-v)*cross.cap(i,3) for i,(u,v) in enumerate(zip(C[1:],C[2:]+[0]),1)),mass)
    r.append(0)
    a=[(B-i)*r[j]+i*r[j+1] for j in range(200) for i in range(B)]
    nonzero=sum(a[1:]);a0=F(a[0],den*B*B)
    if 2*nonzero+a[0]!=den*B*B:raise ValueError("inner normalization")
    hb=F(sum(i*v for i,v in enumerate(a)),nonzero)
    theta_b=F(sum(max(0,u-v)*cross.cap(i,2) for i,(u,v) in enumerate(zip(a[1:],a[2:]+[0]),1)),nonzero)
    Nb,Lb,_=boundary.certify(d,DUAL/"pooled_filters.json",B,F(1))
    Ng,Lg,_=boundary.certify(d,BASE/"deep_filters.json",BG,F(1))
    return db,theta,F(C[0],mass),hb,theta_b,a0,F(r[0],BG*den),Nb,Lb,Ng,Lg

def score(n,params):
    db,theta,zero,hb,theta_b,a0,b0,Nb,Lb,Ng,Lg=params
    if n-T-200*B<=2*260*BG+200*BG:raise ValueError("end bands overlap")
    p=n-db
    k=(p-3*n*zero/2)/48
    cost=theta*Lb/12
    if k<=cost or 2*(k-cost)<=(p+Nb)*a0:raise ValueError("first quadratic")
    g=((k-cost)**2/(p+Nb)-k*a0)/(2*(1-a0))
    cost2=theta*theta_b*Lg/24
    if g<=cost2 or 2*(g-cost2)<=(p-hb+Ng)*b0:raise ValueError("second quadratic")
    return (g-cost2)**2-(p-hb+Ng)*(1+(g-1)*b0)
if __name__=="__main__":
    params=parameters()
    for n,target in ((21927573,776042),(21927572,-252376)):
        val=score(n,params)
        if val*10**6//1!=target:raise ValueError("decisive margin")
        print(n,val)
