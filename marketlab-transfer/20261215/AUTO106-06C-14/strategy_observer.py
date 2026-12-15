# AUTO106-06C-03 OBSERVATION ONLY - no account or order API
from binance.strategy.runtime import node,workflow,ctx
from binance.strategy.node.capabilities import datahub_futures_symbol_list,datahub_futures_market_data,usdm_futures_exchange_info,kline_stream

_a='generation'

_b='rows'

_c='science'

_d='meta'

_e='sha256'

_h='notice'

_j='candidates'

_k='baseAsset'

_n='onboardDate'

_o='CompactRankState'

_q='batch'

_r='entry_halt'

_s='gen'

_t='items'

_u='parent'

_v='roster'

_y='changes_total'

_z='q'

_B='digest'

_D='target_seal'

_E='current'

_F='matched'

_I='chain_base'

_J='epoch'

_K='k1'

_L='quoteAsset'

_O='errors'

_Q='layout'

_S='ms'

_T='schema'

_W='last_atr'

_X='ok'

_Y='returned'

_2='state'

_3='changes'

_4='dropped'

_5='last_st'

_6='raw_len'

_9='E'

Ad='m'

Ae='contractType'

Ah='t'

Ai='c'

Aj='chain'

Am='deque'

Ao='limit'

Ar='last_flip'

M2='truncated'

M3='has_more'

M10='complete'

M18='cut_ms'

L5='received_ms'

L15='identity'

L19='book'

L20='reason'

L21='phase'

K5='symbol'

K7='status'

K8='side'

KB='error'

KF='observed_ms'

import asyncio

import copy

import math

import re

ERRS_1=(ValueError,KeyError,TypeError,AttributeError)

ERRS_2=(ValueError,KeyError,TypeError)

ERRS_3=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

ERRS_4=(ValueError,KeyError,IndexError,TypeError,OverflowError,OSError,RuntimeError,AttributeError)

ERRS_5=(ValueError,KeyError,TypeError,AttributeError,IndexError,OverflowError)

class ZAY:
 def __init__(self,state=None):
  self.s=dict(state)if state is not None else dict(run=0,d=-1,cnt=0,a=0.0,u=0.0,b=0.0,prev=0.0,last_st=0,last_atr=None)
 def update(self,h,l,c,ok):
  s=self.s
  C=s[_5]
  A=s[_W]
  if not ok:
   s.update(run=0,cnt=0,d=-1,a=0.0,last_st=0,last_atr=None)
   return(0,math.nan,math.nan,0,0,0)
  h,l,c=map(float,(h,l,c))
  D,d,F,a,u,b,G=(s[k]for k in('run','d','cnt','a','u','b','prev'))
  T=h-l if D==0 else max(h-l,abs(h-G),abs(l-G))
  I=(h+l)/2
  D+=1
  E=0
  if D<=10:
   a+=T
   if D==10:
    a/=10.0
    u=I+3*a
    b=I-3*a
    d=-1
    F=0
  else:
   a=(9*a+T)/10.0
   Q=I+3*a
   R=I-3*a
   u=min(u,Q)if d==-1 else Q if Q<u or G>u else u
   b=max(b,R)if d==1 else R if R>b or G<b else b
   L=c>u if d==-1 else c<b
   if L:
    E=d
   F=F+1 if L else 0
   if F>=2:
    d=-d
    F=0
  B=d if D>=101 else 0
  U=a if B else math.nan
  J=(b if d==1 else u)if B else math.nan
  H=E if B else 0
  P=B if B and C and(B!=C)else 0
  V=B if B and H==B and(D>=21)and(A is not None)and(A>0)and(-B*(c-J)/A>=0.5)else 0
  s.update(run=D,d=d,cnt=F,a=a,u=u,b=b,prev=c,last_st=B,last_atr=a if B else None)
  return(B,U,J,H,P,V)

import numpy as np

from collections import deque

FAST=('run','d','cnt','a','u','b')

class CompactRankState:
 def __init__(self,syms,notice):
  self.syms=list(syms)
  self.notice=np.array(notice,dtype=np.int64)
  m=len(syms)
  if self.syms!=sorted(set(syms))or self.notice.shape!=(m,):
   raise ValueError('roster')
  self.t=0
  self.cs=np.zeros(m)
  self.bad=np.zeros(m,dtype=np.int64)
  self.prefix=deque([(self.cs.copy(),self.bad.copy())],maxlen=13)
  self.rows=deque(maxlen=13)
  self.hour=deque(maxlen=4)
  self.hours=[ZAY()for _ in syms]
  self.fast=[ZAY()for _ in syms]
  self.signal={}
  self.rank=np.zeros(m,np.int8)
  self.last_flip=self.rank.copy()
  self.last_e3=self.rank.copy()
 def step(self,i,row,active):
  row=np.asarray(row,dtype=float)
  active=np.asarray(active,dtype=bool)
  m=len(self.syms)
  if i!=self.t or row.shape!=(m,6)or active.shape!=(m,):
   raise ValueError('nonsequential or shape')
  E=np.isfinite(row).all(1)
  if np.any(active&(~E|(row[:,5]<=0))):
   raise ValueError('invalid active row')
  self.cs=self.cs+np.where(active,row[:,5],0)
  self.bad=self.bad+~active
  self.hour.append((row[:,1:4].copy(),active.copy()))
  for z,f in enumerate(self.fast):
   f.update(row[z,1],row[z,2],row[z,3],active[z])
  self.t+=1
  t=self.t
  if t%16==0:
   self.prefix.append((self.cs.copy(),self.bad.copy()))
   self.rows.append((row[:,3].copy(),E.copy()))
  A=np.zeros(m,np.int8)
  B=0
  C=A.copy()
  if t%4==0:
   a=np.stack([x[0]for x in self.hour])
   P=np.stack([x[1]for x in self.hour]).all(0)
   h=a[:,:,0].max(0)
   l=a[:,:,1].min(0)
   c=a[-1,:,2]
   F=[x.update(h[z],l[z],c[z],bool(P[z]))for z,x in enumerate(self.hours)]
   self.last_flip=np.array([r[4]for r in F],dtype=np.int8)
   self.last_e3=np.array([r[5]for r in F],dtype=np.int8)
  if t%16==0 and t>=193:
   A,B=ZBJ(self)
   self.rank=A.copy()
  if t%4==1:
   C=np.where((self.last_flip==self.rank)&(t<self.notice),self.last_flip,0).astype(np.int8)
  return(A,B,C)
 def checkpoint(self):
  def safe(a):
   return np.where(np.isfinite(a),a,None).tolist()
  return dict(syms=self.syms,notice=self.notice.tolist(),t=self.t,cs=self.cs.tolist(),bad=self.bad.tolist(),prefix=[(a.tolist(),b.tolist())for a,b in self.prefix],rows=[(safe(a),b.tolist())for a,b in self.rows],hour=[(safe(a),b.tolist())for a,b in self.hour],hours=[x.s for x in self.hours],fast=[[f.s[k]for k in FAST]for f in self.fast],signal=self.signal,rank=self.rank.tolist(),last_flip=self.last_flip.tolist(),last_e3=self.last_e3.tolist())
 @classmethod
 def restore(cls,s):
  x=cls(s['syms'],s[_h])
  x.t=s[Ah]
  x.cs=np.asarray(s['cs'],float)
  x.bad=np.asarray(s['bad'],np.int64)
  x.prefix=deque([(np.asarray(a,float),np.asarray(b,np.int64))for a,b in s['prefix']],maxlen=13)
  x.rows=deque([(np.asarray(a,float),np.asarray(b,bool))for a,b in s[_b]],maxlen=13)
  x.hour=deque([(np.asarray(a,float),np.asarray(b,bool))for a,b in s['hour']],maxlen=4)
  x.hours=[ZAY(a)for a in s['hours']]
  x.signal=copy.deepcopy(s['signal'])
  ZAA(len(s['fast'])==len(x.syms),'FAST_LENGTH')
  for i,a in enumerate(s['fast']):
   f=x.fast[i].s
   ZAA(len(a)==6 and type(a[0])is int and 0<=a[0]<=x.t and a[1]in(-1,1)and a[2]in(0,1)and all(type(n)is float and math.isfinite(n)for n in a[3:])and a[3]>=0,'FAST_STATE')
   f.update(zip(FAST,a))
   if a[0]:
    ZAA(x.hour[-1][1][i],'FAST_BAR')
    f['prev']=float(x.hour[-1][0][i,2])
   if a[0]>=101:f.update(last_st=a[1],last_atr=a[3])
  x.rank=np.asarray(s['rank'],np.int8)
  x.last_flip=np.asarray(s[Ar],np.int8)
  x.last_e3=np.asarray(s['last_e3'],np.int8)
  if x.last_e3.shape!=(len(x.syms),)or not np.isin(x.last_e3,(-1,0,1)).all():
   raise ValueError('invalid E3 state')
  return x

from datetime import datetime,timezone

import hashlib

import json

SLOT_MS=900000

ZBO=86400000

ZEV=('open','high','low','close','volume','quoteVolume')

def ZDS(s):
 if not isinstance(s,str)or not s.endswith('Z'):
  raise ValueError('UTC timestamp required')
 d=datetime.fromisoformat(s[:-1]+'+00:00')-datetime(1970,1,1,tzinfo=timezone.utc)
 if d.microseconds%1000:
  raise ValueError('submillisecond time')
 return d.days*ZBO+d.seconds*1000+d.microseconds//1000

def market_scope(row,s,interval):
 return isinstance(row,dict)and row.get('symbol',s)==s and row.get('s',s)==s and row.get('timeframe',interval)==interval and row.get('interval',interval)==interval and row.get('price_type','trade')=='trade' and row.get('market_type','futures')=='futures'

def ZBY(items,syms,start,cut):
 if not(isinstance(start,int)and isinstance(cut,int)and(start%SLOT_MS==cut%SLOT_MS==0)and(0<cut-start<=500*SLOT_MS)):
  raise ValueError('window')
 if not 1<=len(syms)<=20 or len(set(syms))!=len(syms):
  raise ValueError('batch roster')
 if not isinstance(items,list):
  raise ValueError('items')
 B={}
 for G in items:
  C=G.get(K5)
  if C not in syms or C in B:
   raise ValueError('unexpected/duplicate symbol')
  if not market_scope(G,C,'15m')or not market_scope(G.get('kline'),C,'15m'):raise ValueError('MARKET_SCOPE')
  H=(G.get('kline')or{}).get('bars')
  if not isinstance(H,list):
   raise ValueError('bars missing')
  I=set()
  A={}
  E=None
  for b in H:
   if not market_scope(b,C,'15m'):raise ValueError('BAR_SCOPE')
   t=ZDS(b.get('openTime'))
   K=ZDS(b.get('closeTime'))
   if t%SLOT_MS or K!=t+SLOT_MS-1 or t in I or(E is not None and t<=E):
    raise ValueError('grid/duplicate/order')
   I.add(t)
   E=t
   if not start<=t<cut:
    continue
   F=[b.get(k)for k in ZEV]
   if any((isinstance(x,bool)or not isinstance(x,(int,float))or(not math.isfinite(x))for x in F)):
    raise ValueError('nonfinite/missing field')
   o,h,l,c,v,q=F
   if not(0<l<=min(o,c)<=max(o,c)<=h and v>=0 and(q>=0)and((v==0)==(q==0))):
    raise ValueError('invalid OHLCV/quote')
   A[t]=F
  D=list(range(start,cut,SLOT_MS))
  if list(A)!=D:
   raise ValueError('incomplete grid '+C)
  B[C]=np.asarray([A[t]for t in D],float)
 if set(B)!=set(syms):
  raise ValueError('incomplete batch')
 v=np.stack([B[s]for s in syms],axis=1)
 return(v,(v[:,:,4]>0)&(v[:,:,5]>0))

def ZBJ(x):
 t=x.t//16*16
 m=len(x.syms)
 B=np.zeros(m,np.int8)
 if t<193:
  return(B,0)
 H,F=x.prefix[-1]
 J=x.prefix[-7]
 C=x.prefix[-13]
 D=x.rows[-13]
 E=x.rows[-1]
 A=np.flatnonzero((t<x.notice)&(H-C[0]>=8000000.0)&np.array([s!='USDCUSDT' for s in x.syms],dtype=bool)&(F-C[1]==0)&x.rows[-7][1]&D[1])
 if len(A):
  r=E[0][A]/D[0][A]-1
  u=np.lexsort((A,-r))[:10]
  b=np.lexsort((A,r))[:10]
  B[A[u[r[u]>0]]]=1
  B[A[b[r[b]<0]]]=-1
 return(B,len(A))

def merge_bootstrap(parts,roster):
 if not parts or roster!=sorted(set(roster)):
  raise ValueError('roster')
 E=[s for p in parts for s in p.syms]
 if E!=roster or len({p.t for p in parts})!=1:
  raise ValueError('incomplete/misaligned chunks')
 x=CompactRankState(roster,np.concatenate([p.notice for p in parts]))
 x.t=parts[0].t
 x.cs=np.concatenate([p.cs for p in parts])
 x.bad=np.concatenate([p.bad for p in parts])
 x.last_flip=np.concatenate([p.last_flip for p in parts])
 x.last_e3=np.concatenate([p.last_e3 for p in parts])
 A=[p.prefix for p in parts]
 if len({len(p)for p in A})!=1:
  raise ValueError('state length')
 x.prefix=deque([(np.concatenate([p[i][0]for p in A],axis=0),np.concatenate([p[i][1]for p in A]))for i in range(len(A[0]))],maxlen=13)
 A=[p.rows for p in parts]
 if len({len(p)for p in A})!=1:
  raise ValueError('state length')
 x.rows=deque([(np.concatenate([p[i][0]for p in A],axis=0),np.concatenate([p[i][1]for p in A]))for i in range(len(A[0]))],maxlen=13)
 A=[p.hour for p in parts]
 if len({len(p)for p in A})!=1:
  raise ValueError('state length')
 x.hour=deque([(np.concatenate([p[i][0]for p in A],axis=-2),np.concatenate([p[i][1]for p in A]))for i in range(len(A[0]))],maxlen=4)
 x.hours=[ZAY(h.s)for p in parts for h in p.hours]
 x.fast=[ZAY(h.s)for p in parts for h in p.fast]
 x.rank,_=ZBJ(x)
 return x

class FixedCutObserver:
 def __init__(self,epoch,roster,notice):
  if not isinstance(epoch,int)or epoch%ZBO:
   raise ValueError('UTC day epoch')
  if not roster or roster!=sorted(set(roster)):
   raise ValueError('roster')
  self.epoch=epoch
  self.roster=list(roster)
  self.notice=list(notice)
  self.core=None
  if len(notice)!=len(roster):
   raise ValueError('notice')

def ZBF(payload):
 return {'sha256':fingerprint(payload),'payload':payload}

def ZAT(sealed):
 A=sealed['payload']
 if ZBF(A)[_e]!=sealed[_e]:
  raise ValueError('checkpoint digest mismatch')
 return A

def save_observer(ob):
 return ZBF({'schema':'RANK48-PAPER-ALT8-OBSERVER-V1','epoch':ob.epoch,'roster':ob.roster,'notice':ob.notice,'core':None if ob.core is None else ob.core.checkpoint()})

def restore_observer(sealed,expected_epoch,expected_roster):
 s=ZAT(sealed)
 if s[_T]!='RANK48-PAPER-ALT8-OBSERVER-V1' or s[_J]!=expected_epoch or s[_v]!=expected_roster:
  raise ValueError('observer identity mismatch')
 A=FixedCutObserver(s[_J],s[_v],s[_h])
 if s['core']is not None:
  A.core=CompactRankState.restore(s['core'])
  if A.core.syms!=A.roster or A.core.notice.tolist()!=A.notice:
   raise ValueError('core identity mismatch')
 return A

NOTICE_SENTINEL=2**62

ZBK=1000

ZAI=30

ZFI=re.compile('^\\s*-?\\d+(\\.\\d+)?([eE][-+]?\\d+)?\\s*$')

def _f(x):
 if isinstance(x,bool)or x is None:
  return None
 if isinstance(x,(int,float)):
  v=float(x)
 elif isinstance(x,str)and ZFI.match(x):
  v=float(x)
 else:
  return None
 return v if math.isfinite(v)else None

def ZAJ(x):
 return json.loads(json.dumps(x,allow_nan=False))

def ZEL(trk,side):
 s=trk['s']or{}
 B=s.get(_5,0)
 C=s.get(_W)
 D=(s.get('b')if B==1 else s.get('u'))if B else None
 A=D-B*C if B and C is not None and(C>0)else None
 if A is not None and(not math.isfinite(A)or A<=0):
  A=None
 return{'state':int(B),'e3':int(trk.get('e3',0)),'k1':A if B==side else None}

def ZAQ(side,price,level):
 return price is not None and level is not None and(side*(price-level)<=0)

CAP=900*1024

KEY=192*1024

RAW=4*1024*1024

PREFIX='a93_sc_'

ZEB='AUTO98-CAS-2'

def encode(x):
 return json.dumps(x,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(',',':'))

def sha(b):
 return hashlib.sha256(b).hexdigest()

def size(k,v):
 return len(k.encode())+len(encode(v).encode())

def mk(b):
 return PREFIX+b+'_manifest'

def ZFL(p):
 d={}
 for k,v in p:
  if k in d:
   raise ValueError('DUPLICATE_JSON_KEY')
  d[k]=v
 return d

def ZEC(s):
 raise ValueError('NONFINITE')

def digest(x):
 return isinstance(x,str)and re.fullmatch('[0-9a-f]{64}',x)is not None

ZAX='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'

ZCP={c:i for i,c in enumerate(ZAX)}

ZFG={'~f','~b','~c','~D','~T'}

def ZFF(data):
 A=[]
 n=len(data)
 for i in range(0,n-n%3,3):
  v=data[i]<<16|data[i+1]<<8|data[i+2]
  A.append(ZAX[v>>18]+ZAX[v>>12&63]+ZAX[v>>6&63]+ZAX[v&63])
 r=n%3
 if r==1:
  v=data[n-1]<<16
  A.append(ZAX[v>>18]+ZAX[v>>12&63]+'==')
 elif r==2:
  v=data[n-2]<<16|data[n-1]<<8
  A.append(ZAX[v>>18]+ZAX[v>>12&63]+ZAX[v>>6&63]+'=')
 return ''.join(A)

def ZFJ(txt):
 if not isinstance(txt,str)or len(txt)%4:
  raise ValueError('B64_LENGTH')
 B=len(txt)-len(txt.rstrip('='))
 if B>2 or '=' in txt[:len(txt)-B]:
  raise ValueError('B64_PADDING')
 A=txt[:len(txt)-B]+'A'*B
 C=bytearray()
 for i in range(0,len(A),4):
  try:
   v=ZCP[A[i]]<<18|ZCP[A[i+1]]<<12|ZCP[A[i+2]]<<6|ZCP[A[i+3]]
  except KeyError:
   raise ValueError('B64_ALPHABET')
  C+=bytes((v>>16&255,v>>8&255,v&255))
 if B:
  C=C[:len(C)-B]
 D=bytes(C)
 if ZFF(D)!=txt:
  raise ValueError('B64_NONCANONICAL')
 return D

def ZDL(items):
 t=type(items[0])
 return t in(int,str,type(None))and all((type(w)is t and w==items[0]for w in items))

def ZCV(v):
 if isinstance(v,dict):
  if any((k.startswith('~')for k in v)):
   raise ValueError('MARK_COLLISION')
  return{k:ZCV(w)for k,w in v.items()}
 if not isinstance(v,list):
  return v
 n=len(v)
 if n>=2:
  if all((type(w)is bool for w in v)):
   D=bytearray((n+7)//8)
   for i,w in enumerate(v):
    if w:
     D[i>>3]|=128>>(i&7)
   return{'~b':ZFF(bytes(D)),'n':n}
  if n>=4 and ZDL(v):
   return{'~c':v[0],'n':n}
  if all((w is None or type(w)is float for w in v))and any((type(w)is float for w in v)):
   G=np.array([np.nan if w is None else w for w in v],dtype='>f8')
   C=ZFF(G.tobytes())
   if len(C)+8<len(encode(v)):
    return{'~f':C}
   return v
  if all((isinstance(w,dict)for w in v)):
   B=list(v[0])
   if B and all((list(w)==B for w in v)):
    return{'~D':B,'c':[ZCV([w[k]for w in v])for k in B]}
  if all((isinstance(w,list)for w in v)):
   k=len(v[0])
   if k>=2 and all((len(w)==k for w in v))and all((not isinstance(c,(list,dict))for w in v for c in w)):
    return{'~T':k,'c':[ZCV([w[j]for w in v])for j in range(k)]}
 return[ZCV(w)for w in v]

def ZCW(v):
 if isinstance(v,list):
  return[ZCW(w)for w in v]
 if not isinstance(v,dict):
  return v
 B=set(v)&ZFG
 if not B:
  return{k:ZCW(w)for k,w in v.items()}
 if len(B)!=1:
  raise ValueError('CODEC_TAG')
 B=B.pop()
 if B=='~b':
  ZAA(set(v)=={'~b','n'}and type(v['n'])is int and(v['n']>=2),'CODEC_BITS')
  D=ZFJ(v['~b'])
  n=v['n']
  ZAA(len(D)==(n+7)//8,'CODEC_BITS')
  C=[bool(D[i>>3]&128>>(i&7))for i in range(n)]
  ZAA(not any((D[i>>3]&128>>(i&7)for i in range(n,len(D)*8))),'CODEC_BITS_PAD')
  return C
 if B=='~c':
  ZAA(set(v)=={'~c','n'}and type(v['n'])is int and(v['n']>=4)and(type(v['~c'])in(int,str,type(None))),'CODEC_CONST')
  return[v['~c']]*v['n']
 if B=='~f':
  ZAA(set(v)=={'~f'},'CODEC_FLOAT')
  F=ZFJ(v['~f'])
  ZAA(len(F)>=16 and len(F)%8==0,'CODEC_FLOAT')
  J=np.frombuffer(F,dtype='>f8')
  C=[]
  for w in J.tolist():
   if w!=w:
    C.append(None)
   else:
    ZAA(math.isfinite(w),'NONFINITE')
    C.append(w)
  ZAA(any((w is not None for w in C)),'CODEC_FLOAT')
  return C
 if B=='~D':
  ZAA(set(v)=={'~D','c'}and isinstance(v['~D'],list)and isinstance(v[Ai],list)and(len(v['~D'])==len(v[Ai]))and v['~D'],'CODEC_DICTS')
  A=[ZCW(c)for c in v[Ai]]
  n=len(A[0])
  ZAA(n>=2 and all((isinstance(c,list)and len(c)==n for c in A)),'CODEC_DICTS')
  return[{k:A[j][i]for j,k in enumerate(v['~D'])}for i in range(n)]
 ZAA(set(v)=={'~T','c'}and type(v['~T'])is int and(v['~T']>=2)and isinstance(v[Ai],list)and(len(v[Ai])==v['~T']),'CODEC_ROWS')
 A=[ZCW(c)for c in v[Ai]]
 n=len(A[0])
 ZAA(n>=2 and all((isinstance(c,list)and len(c)==n for c in A)),'CODEC_ROWS')
 return[[A[j][i]for j in range(v['~T'])]for i in range(n)]

def ZBR(ns,s,t,notice):
 A=ns['np']
 x=ns[_o]([s],[notice])
 x.t=t
 x.cs=A.zeros(1)
 x.bad=A.array([t],dtype=A.int64)
 C=range(max(0,t//16-12)*16,t//16*16+1,16)
 x.prefix=ns[Am]([(A.zeros(1),A.array([i],dtype=A.int64))for i in C],maxlen=13)
 x.rows=ns[Am]([(A.array([A.nan]),A.array([False]))for i in range(min(t//16,13))],maxlen=13)
 x.hour=ns[Am]([(A.full((1,3),A.nan),A.array([False]))for i in range(min(t,4))],maxlen=4)
 return x

def ZFK(ns,x,s,notice):
 i=x.syms.index(s)
 c=x.checkpoint()
 r={'syms':[s],'notice':[notice],'t':c[Ah],'signal':{}}
 for k in('cs','bad','hours','fast','rank','last_flip','last_e3'):
  r[k]=[copy.deepcopy(c[k][i])]
 for k in('prefix','rows','hour'):
  r[k]=[([copy.deepcopy(a[i])],[copy.deepcopy(b[i])])for a,b in c[k]]
 return ns[_o].restore(r)

def _ns():
 return{'np':np,'deque':deque,'CompactRankState':CompactRankState,'NOTICE_SENTINEL':NOTICE_SENTINEL,'merge_bootstrap':merge_bootstrap,'FixedCutObserver':FixedCutObserver}

def ZDM(part,sym):
 return ZFK(_ns(),part,sym,NOTICE_SENTINEL)

def transition(ns,old,p):
 x=old.core
 ZAA(x is not None and x.t>=0 and(x.t%16==0),'RANK_BOUNDARY_REQUIRED')
 c=x.checkpoint()
 H={s:i for i,s in enumerate(x.syms)}
 B=[]
 A=set(p['active'])
 for s in p[_v]:
  if s not in H or s in p['reset']:
   ZAA(s in A,'NEW_MONITOR_UNKNOWN')
   B.append(ZBR(ns,s,x.t,ns['NOTICE_SENTINEL']))
   continue
  i=H[s]
  C=int(x.notice[i])
  ZAA(s not in A or C>x.t,'REACTIVATION_NEEDS_REBUILD')
  E=C if s in A else min(C,x.t)
  r={'syms':[s],'notice':[E],'t':c[Ah],'signal':{}}
  for k in('cs','bad','hours','fast','rank','last_flip','last_e3'):
   r[k]=[copy.deepcopy(c[k][i])]
  for k in('prefix','rows','hour'):
   r[k]=[([copy.deepcopy(a[i])],[copy.deepcopy(b[i])])for a,b in c[k]]
  B.append(ns[_o].restore(r))
 D=ns['merge_bootstrap'](B,p[_v])
 J=ns['FixedCutObserver'](old.epoch,p[_v],D.notice.tolist())
 J.core=D
 return J

ZAN=16

ZBW=24

ZDR=5

ZDG={'signal','fast','syms','notice','t','cs','bad','prefix','rows','hour','hours','rank','last_flip','last_e3'}

ZDH={'signal','rule','identity','generation','sha256','schema','epoch','t'}

ZAH=('m','c','d','o','k','f')

ZAD=('p','r','h')

ZBI={'p':13,'r':13,'h':4}

def pk(i):
 return PREFIX+'pg_'+str(i)

def ZAC():
 return[pk(i)for i in range(ZDR)]

def ZEU(obj):
 return sha(encode(obj).encode())[:ZBW]

def ZCQ(x):
 return isinstance(x,str)and re.fullmatch('[0-9a-f]{%d}'%ZBW,x)is not None

def ZEM(sym):
 return int(sha(sym.encode())[:8],16)%ZAN

def ZEJ(f,j,n_ring,t):
 if f=='p':
  return(0.0,(t//16-(n_ring-1)+j)*16)
 if f=='r':
  return(None,False)
 return([None]*3,False)

def ZBS(u,cur_rows,cap_rows,f,j,n_ring,t):
 B={r[0]:i for i,r in enumerate(cap_rows)}
 a,b=([],[])
 for r in cur_rows:
  i=B.get(r[0])
  if i is not None and cap_rows[i]==r:
   a.append(u['a'][i])
   b.append(u['b'][i])
  else:
   x,y=ZEJ(f,j,n_ring,t)
   a.append(x)
   b.append(y)
 return(a,b)

def ZEK(x,prev_layout=None,blob=None):
 C=encode(x)
 if not C.isascii()or len(C)>RAW:
  raise ValueError('RAW_CAPACITY')
 t=json.loads(C,object_pairs_hook=ZFL,parse_constant=ZEC)
 ZAA(isinstance(t,dict)and set(t)=={'rule','identity','meta','generation','science'},'SPLIT_SHAPE')
 Q=t[_c]
 ZAA(isinstance(Q,dict)and set(Q)=={'sha256','payload'},'SPLIT_SHAPE')
 H=Q['payload']
 ZAA(isinstance(H,dict)and set(H)=={'schema','epoch','roster','notice','core'},'SPLIT_SHAPE')
 A=H['core']
 ZAA(isinstance(A,dict)and set(A)==ZDG,'SPLIT_SHAPE')
 D,J=(A['syms'],t[_d])
 ZAA(isinstance(D,list)and D==sorted(set(D))and(D==H[_v])and(A[_h]==H[_h])and isinstance(J,list)and(len(J)==len(D))and all((isinstance(r,list)and r and(r[0]==s)for r,s in zip(J,D))),'SPLIT_ROSTER')
 n=len(D)
 q=A[Ah]
 for k in('notice','cs','bad','hours','fast','rank','last_flip','last_e3'):
  ZAA(isinstance(A[k],list)and len(A[k])==n,'SPLIT_COLUMN')
 G={'p':A['prefix'],'r':A[_b],'h':A['hour']}
 for f,O in G.items():
  ZAA(isinstance(O,list)and len(O)<=ZBI[f]and all((isinstance(e,list)and len(e)==2 and isinstance(e[0],list)and isinstance(e[1],list)and(len(e[0])==n)and(len(e[1])==n)for e in O)),'SPLIT_RING')
 L=[[]for _ in range(ZAN)]
 for i,s in enumerate(D):
  L[ZEM(s)].append(i)
 blobs,cache,P=({},{},set())
 B={f:[]for f in ZAH}
 for f in ZAD:
  B[f]=[[]for _ in G[f]]
 F=refs({'layout':prev_layout})if prev_layout else set()
 def keep(r,obj):
  if r in blobs:
   ZAA(encode(blobs[r])==encode(obj),'REF_COLLISION')
  blobs[r]=obj
  return r
 def add(value):
  A=ZCV(value)
  return keep(ZEU(A),A)
 def load(r):
  if r not in cache:
   A=blob(r)
   ZAA(ZEU(A)==r,'BLOB_DIGEST')
   cache[r]=(A,ZCW(A))
  return cache[r]
 def pick(col,ix):
  return[col[i]for i in ix]
 for bk,ix in enumerate(L):
  I=pick(J,ix)
  K=add({'meta':I,'notice':pick(A[_h],ix)})
  B[Ad].append(K)
  B[Ai].append(add(pick(A['cs'],ix)))
  B['d'].append(add(pick(A['bad'],ix)))
  B['o'].append(add(pick(A['hours'],ix)))
  B['f'].append(add(pick(A['fast'],ix)))
  B['k'].append(add({'rank':pick(A['rank'],ix),'flip':pick(A[Ar],ix),'e3':pick(A['last_e3'],ix)}))
  for f in ZAD:
   M=len(G[f])
   N=len(prev_layout[f])if prev_layout else 0
   for j,(a,b)in enumerate(G[f]):
    va,vb=(pick(a,ix),pick(b,ix))
    R=ZCV({'a':va,'b':vb,'m':K})
    r=ZEU(R)
    E=None
    if prev_layout and r not in F:
     T=encode([va,vb])
     for d in(1,0):
      k=j+N-M+d
      if not 0<=k<N:
       continue
      U=prev_layout[f][k][bk]
      obj,u=load(U)
      Y,cm=load(u[Ad])
      if encode(list(ZBS(u,I,cm[_d],f,j,M,q)))==T:
       E=keep(U,obj)
       keep(u[Ad],Y)
       if u[Ad]!=K:
        P.add(u[Ad])
       break
    if E is None:
     if r in F:
      obj,u=load(r)
      if u[Ad]!=K:
       P.add(u[Ad])
       keep(u[Ad],load(u[Ad])[0])
     E=keep(r,R)
    B[f][j].append(E)
 B['x']=sorted(P-set(B[Ad]))
 X={'signal':A['signal'],'rule':t['rule'],'identity':t[L15],'generation':t[_a],'sha256':Q[_e],'schema':H[_T],'epoch':H[_J],'t':A[Ah]}
 return(X,B,blobs,C)

def ZDN(head,layout,blob):
 cache={}
 def get(r):
  if r not in cache:
   cache[r]=ZCW(blob(r))
  return cache[r]
 C,units_m=([],[])
 for b in range(ZAN):
  m=get(layout[Ad][b])
  ZAA(isinstance(m,dict)and set(m)=={'meta','notice'}and isinstance(m[_d],list)and isinstance(m[_h],list)and(len(m[_d])==len(m[_h])),'COMPOSE_UNIT')
  B=[]
  for row in m[_d]:
   ZAA(isinstance(row,list)and row and isinstance(row[0],str)and(ZEM(row[0])==b),'COMPOSE_BUCKET')
   B.append(row[0])
  ZAA(B==sorted(B),'COMPOSE_ORDER')
  C.append(B)
  units_m.append(m)
 A=sorted((s for g in C for s in g))
 ZAA(len(A)==len(set(A)),'COMPOSE_DUPLICATE')
 J={s:i for i,s in enumerate(A)}
 n=len(A)
 index=[[J[s]for s in g]for g in C]
 allowed=set(layout[Ad])|set(layout['x'])
 def scatter(parts):
  B=[None]*n
  for b,A in enumerate(parts):
   ZAA(isinstance(A,list)and len(A)==len(index[b]),'COMPOSE_LENGTH')
   for i,v in zip(index[b],A):
    B[i]=v
  return B
 H=scatter([m[_d]for m in units_m])
 D=scatter([m[_h]for m in units_m])
 F=[get(r)for r in layout['k']]
 ZAA(all((isinstance(k,dict)and set(k)=={'rank','flip','e3'}for k in F)),'COMPOSE_UNIT')
 q=head[Ah]
 def ring(f):
  D=[]
  A=len(layout[f])
  for j,E in enumerate(layout[f]):
   F,G=([],[])
   for b,r in enumerate(E):
    u=get(r)
    ZAA(isinstance(u,dict)and set(u)=={'a','b','m'}and(u[Ad]in allowed),'COMPOSE_UNIT')
    B=get(u[Ad])
    ZAA(isinstance(B,dict)and set(B)=={'meta','notice'}and isinstance(B[_d],list)and isinstance(u['a'],list)and isinstance(u['b'],list)and(len(u['a'])==len(u['b'])==len(B[_d])),'COMPOSE_RING')
    a,H=ZBS(u,units_m[b][_d],B[_d],f,j,A,q)
    F.append(a)
    G.append(H)
   D.append([scatter(F),scatter(G)])
  return D
 I={'signal':head['signal'],'fast':scatter([get(r)for r in layout['f']]),'syms':A,'notice':D,'t':head[Ah],'cs':scatter([get(r)for r in layout[Ai]]),'bad':scatter([get(r)for r in layout['d']]),'prefix':ring('p'),'rows':ring('r'),'hour':ring('h'),'hours':scatter([get(r)for r in layout['o']]),'rank':scatter([k['rank']for k in F]),'last_flip':scatter([k['flip']for k in F]),'last_e3':scatter([k['e3']for k in F])}
 return{'rule':head['rule'],'identity':head[L15],'meta':H,'generation':head[_a],'science':{'sha256':head[_e],'payload':{'schema':head[_T],'epoch':head[_J],'roster':list(A),'notice':list(D),'core':I}}}

def refs(m):
 A=set()
 B=m[_Q]
 for f in ZAH:
  A.update(B[f])
 A.update(B.get('x')or[])
 for f in ZAD:
  for C in B[f]:
   A.update(C)
 return A

def pool(s):
 B={}
 for i,k in enumerate(ZAC()):
  A=s.get(k)
  if A is None:
   continue
  ZAA(isinstance(A,dict),'POOL_PAGE')
  for r in A:
   ZAA(ZCQ(r)and r not in B,'POOL_ENTRY')
   B[r]=i
 return B

class ScienceBank:
 def manifest(self,m):
  B={'schema','identity','status','gen','q','parent','raw_len','digest','head','layout'}
  if not isinstance(m,dict)or set(m)!=B or m[_T]!=ZEB or(m[L15]!=self.identity)or(m[K7]not in('PENDING','COMMITTED')):
   raise ValueError('MANIFEST')
  if type(m[_s])!=int or m[_s]<1 or type(m[_z])!=int or(m[_z]<0):
   raise ValueError('GEN_CUT')
  if m[_s]==1 and m[_u]is not None or(m[_s]>1 and(not digest(m[_u]))):
   raise ValueError('PARENT')
  if not digest(m[_B])or type(m[_6])!=int or(not 0<m[_6]<=RAW):
   raise ValueError('BOUNDS')
  h,l=(m['head'],m[_Q])
  if not isinstance(h,dict)or set(h)!=ZDH or h[Ah]!=m[_z]:
   raise ValueError('HEAD')
  if not isinstance(l,dict)or set(l)!=set(ZAH+ZAD)|{'x'}:
   raise ValueError('LAYOUT')
  if not isinstance(l['x'],list)or len(l['x'])>ZAN*ZBI['p']*len(ZAD)or l['x']!=sorted(set(l['x']))or(not all((ZCQ(r)for r in l['x']))):
   raise ValueError('LAYOUT')
  for f in ZAH:
   if not isinstance(l[f],list)or len(l[f])!=ZAN or(not all((ZCQ(r)for r in l[f]))):
    raise ValueError('LAYOUT')
  for f in ZAD:
   if not isinstance(l[f],list)or len(l[f])>ZBI[f]or(not all((isinstance(C,list)and len(C)==ZAN and all((ZCQ(r)for r in C))for C in l[f]))):
    raise ValueError('LAYOUT')
  return m
 def inspect(self,s):
  E={mk(b)for b in 'ab'}|set(ZAC())
  if any((k.startswith(PREFIX)and k not in E for k in s)):
   raise ValueError('FOREIGN_KEY')
  F=pool(s)
  A=[]
  B={}
  C={}
  for b in 'ab':
   if s.get(mk(b))is None:
    B[b]='EMPTY'
    continue
   try:
    m=self.manifest(s.get(mk(b)))
    if m[K7]=='PENDING':
     B[b]='PENDING'
     C[b]=m
     continue
    m,x=self.read(s,b,idx=F)
    A.append((m,b,x))
    B[b]='VALID'
   except(ValueError,TypeError,KeyError,IndexError,OverflowError,AttributeError):
    B[b]='CORRUPT'
  A.sort(key=lambda v:v[0][_s])
  if len(A)==2:
   a,b=(A[0][0],A[1][0])
   if b[_s]!=a[_s]+1 or b[_u]!=a[_B]:
    raise ValueError('CHAIN')
   self.link(A[0][2],A[1][2])
  if not A and any((v!='EMPTY' for v in B.values())):
   if not(B=={'a':'PENDING','b':'EMPTY'}and C['a'][_s]==1):
    raise ValueError('NO_VALID_BANK')
  if len(A)==1 and 'EMPTY' in B.values()and(A[0][0][_s]!=1):
   raise ValueError('MISSING_BANK')
  return(A[-1]if A else None,B,C)
 def read(self,s,b,allow_pending=False,idx=None):
  m=self.manifest(s.get(mk(b)))
  if m[K7]!='COMMITTED' and(not allow_pending):
   raise ValueError('PENDING')
  x=self.compose(s,m['head'],m[_Q],idx)
  A=encode(x)
  if len(A)!=m[_6]or sha(A.encode())!=m[_B]:
   raise ValueError('PAYLOAD_DIGEST')
  if self.validate(x)!=m[_z]or s.get(mk(b))!=m:
   raise ValueError('PAYLOAD')
  return(m,x)
 def compose(self,s,head,layout,idx=None):
  idx=pool(s)if idx is None else idx
  def blob(r):
   ZAA(r in idx,'BLOB_MISSING')
   A=s[pk(idx[r])][r]
   ZAA(ZEU(A)==r,'BLOB_DIGEST')
   return A
  return ZDN(head,layout,blob)
 def collect(self,s,status):
  C=set()
  for D in 'ab':
   if status.get(D)=='VALID':
    C|=refs(s[mk(D)])
  for k in ZAC():
   A=s.get(k)
   if A is None:
    continue
   B={r:v for r,v in A.items()if r in C}
   if B!=A:
    s[k]=B or None
    if s.get(k)!=(B or None):
     raise ValueError('READBACK')
  h,F,_=self.inspect(s)
  if 'CORRUPT' in F.values():
   raise ValueError('POST_COLLECT')
 def commit(self,s,x,reserve=0):
  q=self.validate(x)
  A,I,K=self.inspect(s)
  if 'CORRUPT' in I.values():
   raise ValueError('DEGRADED_READ_ONLY')
  if A and q==A[0][_z]and(x[_a]==A[2][_a]):
   if encode(x)!=encode(A[2]):
    raise ValueError('SAME_CUT_CONFLICT')
   if K:
    raise ValueError('PENDING_OTHER_CUT')
   self.collect(s,I)
   return 'REPLAY'
  if A:
   self.link(A[2],x)
  ae=A[0][_s]+1 if A else 1
  V=A[0][_B]if A else None
  b=('b' if A[1]=='a' else 'a')if A else 'a'
  J=A[0][_Q]if A else None
  pidx=pool(s)
  def prev_blob(r):
   ZAA(r in pidx,'BLOB_MISSING')
   return s[pk(pidx[r])][r]
  W,P,C,D=ZEK(x,J,prev_blob)
  m=dict(schema=ZEB,identity=self.identity,status='COMMITTED',gen=ae,q=q,parent=V,raw_len=len(D),digest=sha(D.encode()),head=W,layout=P)
  self.manifest(m)
  if K:
   raise ValueError('PENDING_CONFLICT')
  M=set()
  for bb in 'ab':
   if I.get(bb)=='VALID':
    M|=refs(s[mk(bb)])
  ah=pool(s)
  B=[dict(s.get(k)or{})for k in ZAC()]
  for r,i in ah.items():
   if r in M:
    continue
   if r in C and encode(B[i][r])==encode(C[r]):
    continue
   del B[i][r]
  S={r for G in B for r in G}
  E=[size(pk(i),G or None)for i,G in enumerate(B)]
  for r in sorted(set(C)-S):
   ab=len(encode(C[r]))+ZBW+3
   for i,G in enumerate(B):
    ac=ab+(1 if G else-2)
    if E[i]+ac<=KEY-8192:
     G[r]=C[r]
     E[i]+=ac
     break
   else:
    raise ValueError('CAPACITY_POOL')
  ZAA(E==[size(pk(i),G or None)for i,G in enumerate(B)],'PAGE_ACCOUNTING')
  R=[(pk(i),B[i]or None)for i in range(ZDR)if s.get(pk(i))!=(B[i]or None)]
  aa=set(C)|(refs(A[0])if A else set())
  N=[]
  for i in range(ZDR):
   X={r:v for r,v in B[i].items()if r in aa}
   if X!=B[i]:
    N.append((pk(i),X or None))
  L=R+[(mk(b),m)]+N
  H=dict(s)
  Q=0
  for k,v in L:
   H[k]=v
   E=[size(k2,v2)for k2,v2 in H.items()]
   Q=max(Q,sum(E)+reserve)
   if max(E)>KEY or sum(E)+reserve>CAP:
    raise ValueError('CAPACITY')
  self.last_commit={'peak':Q,'pool_units':len(M|set(C)),'new_units':len(set(C)-M),'writes':len(L)}
  F=getattr(s,'phase',None)
  if F:
   F('STAGE',q)
  for k,v in R:
   s[k]=v
   if s.get(k)!=v:
    raise ValueError('READBACK')
  if encode(self.compose(s,W,P))!=D:
   raise ValueError('PRECOMMIT')
  if F:
   F('PUBLISH',q)
  s[mk(b)]=m
  T,U=self.read(s,b)
  if T!=m or encode(U)!=D:
   raise ValueError('FINAL')
  if F:
   F('CLEANUP',q)
  for k,v in N:
   s[k]=v
   if s.get(k)!=v:
    raise ValueError('READBACK')
  h,st,_=self.inspect(s)
  if not h or h[0]!=m or 'CORRUPT' in st.values():
   raise ValueError('POST_CLEANUP')
  return 'COMMITTED'
 def __init__(self,scope,epoch):
  ZAA(isinstance(scope,str)and scope and(type(epoch)is int)and(epoch%ZBO==0),'SCOPE_OR_EPOCH')
  self.epoch=epoch
  self.identity=fingerprint([ZBT,'CAS2',scope,epoch])
 def validate(self,state):
  ZAA(isinstance(state,dict)and set(state)=={'rule','identity','meta','generation','science'},'BANK_SCHEMA')
  C=state[_d]
  ZAA(state['rule']==ZBT and state[L15]==self.identity and(state[_a]==fingerprint(C)),'BANK_IDENTITY')
  D=[r[0]for r in C]
  ZAA(D and D==sorted(set(D)),'ROSTER_ORDER')
  I=restore_observer(state[_c],self.epoch,D)
  A=I.core
  ZAA(A is not None and type(A.t)is int and(A.t>=0),'BANK_CUT')
  q,n=(A.t,len(C))
  for K,E,B,G,F in C:
   ZAA(isinstance(E,str)and E and(K==E+'USDT')and(E!='USDC')and(B is None or(type(B)is int and 0<B<=self.epoch+q*SLOT_MS))and(type(G)is int)and(G>=1)and(type(F)is int)and(0<=F<=q),'META_ROW')
  ZAA(all((len(x)==n for x in(A.hours,A.cs,A.bad,A.rank,A.last_flip,A.last_e3))),'COLUMN_SHAPE')
  ZAA(len(A.prefix)==min(q//16+1,13)and len(A.rows)==min(q//16,13)and(len(A.hour)==min(q,4)),'RING_LENGTH')
  ZAA(all((a.shape==(n,)and b.shape==(n,)for a,b in list(A.prefix)+list(A.rows))),'RING_SHAPE')
  ZAA(all((a.shape==(n,3)and b.shape==(n,)for a,b in A.hour)),'HOUR_SHAPE')
  ZAA(np.isfinite(A.cs).all()and(A.bad>=0).all()and(A.bad<=q).all(),'CUMULATIVE')
  return q
 def link(self,a,b):
  q=self.validate(a)
  ZAA(self.validate(b)==q+1,'NONCONTIGUOUS_CUT')
  if a[_a]!=b[_a]:
   ZAA((q+1)%16==0,'GENERATION_BOUNDARY')
   B={r[0]:r for r in a[_d]}
   for A in b[_d]:
    if B.get(A[0])!=A:
     ZAA(A[4]==q+1 and(A[0]not in B or A[3]>B[A[0]][3]),'COLUMN_ORIGIN')
 def wrap(self,meta,observer):
  return dict(rule=ZBT,identity=self.identity,meta=meta,generation=fingerprint(meta),science=save_observer(observer))

ZBT='RANK48-ALT8-DYNAMIC-AUTO105'

EXECUTION_ENABLED=False

EPOCH_APPROVED=True

ANCHOR='a93_binding'

REG='a93_lifecycle'

INTENT='a93_cut_intent'

BOOK='a93_owned_book'

SCIENCE_MAX=774144

ZCH=60000

ZEZ=101*3600000

class ZFH:
 __enter__=__exit__=lambda s,*a:None

ZCX=ZFH()

def ZAA(condition,message):
 if not condition:
  raise ValueError(message)

def fingerprint(value):
 return sha(encode(value).encode())

def ZAR(stamp,now,tag):
 ZAA(type(now)is int and type(stamp)is int and(0<=now-stamp<=ZCH),tag)

def seal_record(bank,key,data):
 return ZBF({'format':ZBT,'namespace':bank.identity,'key':key,'data':data})

def record(store,bank,key):
 ZAA(key in store and store[key]is not None,key+'_MISSING')
 A=ZAT(store[key])
 ZAA(A['format']==ZBT and A['namespace']==bank.identity and(A['key']==key),key+'_IDENTITY')
 return copy.deepcopy(A['data'])

def reserve(store):
 return CAP-SCIENCE_MAX

def put(store,bank,key,data):
 ZAA(key!=BOOK,'OBSERVER_NO_TRADE_BOOK')
 B=seal_record(bank,key,data)
 if store.get(key)==B:return
 A=dict(store);A[key]=B
 D=[size(k,v)for k,v in A.items()]
 ZAA(max(D)<=KEY and sum(D)+reserve(A)<=CAP,'CAPACITY')
 store[key]=B
 ZAA(record(store,bank,key)==data,'READBACK')

def live_gate():
 return{'strategy':ZBT,'execution':EXECUTION_ENABLED,'epoch_approved':EPOCH_APPROVED}

def ZAF(envelope,now):
 ZAR(envelope.get(KF),now,'CATALOG_STALE')
 D=envelope.get(_t)
 ZAA(isinstance(D,list)and envelope.get(M10)is True and(envelope.get(M2)is False)and(not envelope.get(KB))and(envelope.get(M3,False)is False),'CATALOG_INCOMPLETE')
 E=envelope.get(Ao)
 ZAA(type(E)is int and 0<len(D)<=E and(len(D)<E or envelope.get('count_verified')is True)and(type(envelope.get(_F))is int)and(envelope[_F]==len(D)),'CATALOG_COUNT')
 B,H=({},set())
 for C in D:
  ZAA(isinstance(C,dict)and all((isinstance(C.get(k),str)and C[k]for k in('symbol','baseAsset','quoteAsset','contractType','status'))),'CATALOG_ROW')
  F,G=(C[K5],C[_k])
  ZAA(F not in H,'CATALOG_DUPLICATE')
  H.add(F)
  ZAA(C[Ae]=='PERPETUAL' and C[K7]=='TRADING','SERVER_FILTER_MISMATCH')
  if C[_L]!='USDT' or G=='USDC':
   continue
  ZAA(F==G+'USDT' and F!='USDCUSDT','SYMBOL_BASE_CONFLICT')
  A=C.get(_n)
  ZAA(A is None or(type(A)is int and 0<A<=envelope[KF]),'LISTING_TIME')
  B[F]=[G,A]
 ZAA(B,'EMPTY_OBSERVATION_UNIVERSE')
 return B

def ZDO(result,limit,observed_ms,counts,details=None):
 ZAA(isinstance(result,dict)and(not result.get(KB))and(not result.get(M3))and(not result.get(M2))and isinstance(result.get(_t),list),'CATALOG_RESPONSE')
 D=copy.deepcopy(result[_t])
 ZAA(isinstance(counts,dict)and counts.get('filtered_before_limit')is True and(counts.get(M2)is False)and(type(counts.get(_Y))is int)and(counts[_Y]==len(D))and(counts.get(_F)==counts[_Y]),'COUNT_RECEIPT')
 details=details or{}
 ZAA(set(details).issubset({r[K5]for r in D}),'DETAIL_UNKNOWN_SYMBOL')
 for F in D:
  G=F[K5]
  A=details.get(G)
  if A is None:
   continue
  ZAA(A.get(K5)==G and A.get(_k)==F.get(_k),'DETAIL_IDENTITY')
  E=A[_n]
  B=ZDS(E)if isinstance(E,str)else E
  ZAA(F.get(_n,B)==B,'DETAIL_ONBOARD_CONFLICT')
  F['onboardDate']=B
 C=dict(items=D,limit=limit,matched=counts[_F],count_verified=True,complete=True,truncated=False,observed_ms=observed_ms,error='')
 ZAF(C,observed_ms)
 return C

def ZBU(result,received_ms):
 ZAA(isinstance(result,dict)and(not result.get(KB))and(not result.get('failed'))and isinstance(result.get(_t),list)and(type(received_ms)is int),'MARKET_RESPONSE')
 return(result[_t],received_ms)

CHANGES_KEEP=32

CHANGES_BYTES=16384

ZERO_CHAIN='0'*64

ZCI={'at','rows','fingerprint','changes','origin','changes_total','chain','chain_base'}

def chain_step(chain,entry):
 return sha((chain+encode(entry)).encode())

def ZDP(stamp,directory_id,delta):
 A=[stamp,directory_id,delta]
 if len(encode(A))>CHANGES_BYTES//2:
  return(A,[stamp,directory_id,{'n':len(delta),'sha256':fingerprint(delta)}])
 return(A,A)

def registry_check(reg):
 ZAA(isinstance(reg,dict)and set(reg)==ZCI,'REGISTRY_SHAPE')
 ZAA(type(reg[_y])is int and reg[_y]>=len(reg[_3])and digest(reg[Aj])and digest(reg[_I]),'REGISTRY_COUNTERS')
 A=reg[_I]
 for e in reg[_3]:
  ZAA(isinstance(e,list)and len(e)==4 and digest(e[3]),'REGISTRY_ENTRY')
  A=e[3]
 ZAA(A==reg[Aj],'REGISTRY_CHAIN')
 return reg

def catalog_state(store,bank,envelope,now,*,first=False):
 H=ZAF(envelope,now)
 E=envelope[KF]
 if first and REG not in store:
  B={'at':-1,'rows':{},'fingerprint':'','changes':[],'origin':None,'changes_total':0,'chain':ZERO_CHAIN,'chain_base':ZERO_CHAIN}
 else:
  B=registry_check(record(store,bank,REG))
 A=fingerprint(H)
 ZAA(E>=B['at'],'CATALOG_REWIND')
 if E==B['at']:
  ZAA(B['fingerprint']==A,'CATALOG_CLOCK_CONFLICT')
  return B
 D=copy.deepcopy(B[_b])
 for F,O in D.items():
  if F not in H:
   O[3]=False
 for F,(N,J)in H.items():
  L=D.get(F)
  if L is None:
   D[F]=[N,J,1,True]
  elif not L[3]or L[:2]!=[N,J]:
   D[F]=[N,J,L[2]+1,True]
 I,P,K,G=(B[_3],B[_y],B[Aj],B[_I])
 Q=B['origin']or[E,A]
 if B['at']>=0 and B[_b]!=D:
  S=[[F,B[_b].get(F),O]for F,O in sorted(D.items())if B[_b].get(F)!=O]
  T,M=ZDP(E,A,S)
  K=chain_step(K,T)
  P+=1
  C=[e for e in I]+[M+[K]]
  while C and(len(C)>CHANGES_KEEP or len(encode(C))>CHANGES_BYTES):
   G=C.pop(0)[3]
  I=C
 R={'at':E,'rows':D,'fingerprint':A,'changes':I,'origin':Q,'changes_total':P,'chain':K,'chain_base':G}
 registry_check(R)
 put(store,bank,REG,R)
 return R

def target_meta(registry,previous,q):
 D={r[0]:r for r in previous}
 C=[]
 for H,(I,G,E,F)in sorted(registry[_b].items()):
  if F:
   A=[H,I,G,E]
   B=D.get(H)
   C.append(B if B and B[:4]==A else A+[q])
 return C

def current_member(registry,row):
 return registry[_b].get(row[0])==row[1:4]+[True]

def ZAS(store,bank):
 B,C,A=bank.inspect(store)
 ZAA('CORRUPT' not in C.values(),'DAMAGED_SCIENCE')
 return(B,A)

def ZFA(bank,old,cut):
 ZAA(type(cut)is int and(cut-bank.epoch)%SLOT_MS==0,'CUT_GRID')
 q=(cut-bank.epoch)//SLOT_MS
 if old:
  ZAA(q==old[0][_z]+1,'REPLAY_OR_GAP')
 else:
  ZAA(404<=q<=500,'FIXED_BOOTSTRAP_WINDOW')
 return q

def batches(source,members,base_map,start,cut,now,pulse,clock):
 D=list(members)
 F=cut
 for C in range(0,len(D),20):
  B=D[C:C+20]
  E=(now//SLOT_MS*SLOT_MS-start)//SLOT_MS+1
  ZAA(E<=500,'FIXED_WINDOW_UNAVAILABLE')
  G={'symbols':[{'base':base_map[s],'quote':'USDT'}for s in B],'kline':{'enabled':True,'interval':'15m','limit':max(8,E)}}
  J,A=source(B,start,cut,G)
  ZAA(type(A)is int and F<=A<=clock(),'BATCH_RECEIPT_CLOCK')
  H,I=ZBY(J,B,start,cut)
  F=A
  yield(B,H,I,A)
  if(C//20+1)%5==0:
   pulse()

def stage_cut(store,bank,old,registry,q,cut,origin):
 F=old[0][_B]if old else None
 A=record(store,bank,INTENT)if store.get(INTENT)is not None else None
 B=old[2][_d]if old else[]
 if A:
  ZAA(A[_z]==q and A[_u]==F,'UNRESOLVED_CUT')
  return A
 D=target_meta(registry,B,q)if q%16==0 or not old else B
 if not old:
  ZAA(isinstance(origin,dict)and origin.get('epoch_ms')==bank.epoch,'FIXED_ORIGIN_REQUIRED')
  C=origin.get('continuous_from_epoch')
  ZAA(isinstance(C,list)and all((isinstance(v,list)and len(v)==4 for v in C)),'BOOTSTRAP_IDENTITIES')
  E={tuple(v)for v in C}
  ZAA(len(E)==len(C)and E.issubset({tuple(r[:4])for r in D}),'BOOTSTRAP_IDENTITIES')
  D=[r[:4]+[0 if tuple(r[:4])in E and(r[2]is None or r[2]<=bank.epoch)else q]for r in D]
 G=[r[0]for r in B if current_member(registry,r)]if old else[r[0]for r in D if r[4]==0]
 I=dict(q=q,parent=F,cut=cut,meta=D,required=G)
 put(store,bank,INTENT,I)
 return I

def ZBA(store,bank,old):
 if store.get(INTENT)is None:
  return
 A=record(store,bank,INTENT)
 if A is not None and old and(old[0][_z]==A[_z]):
  ZAA(old[0][_u]==A[_u]and old[2][_d]==A[_d]and(old[2][_c][_e]==A.get(_D)),'INTENT_HEAD_MISMATCH')
  put(store,bank,INTENT,None)

def distance(d,side,cl,line,a):
 if side==0 or not all(map(math.isfinite,(cl,line,a))) or a<=0:return None,'unknown'
 if side!=d:return None,'opposite'
 x=d*(cl-line)/a
 return (x,'valid') if x>0 else (x,'nonpositive')

def release(d,side,cl,line,a):
 ds,why=distance(d,side,cl,line,a)
 if why!='valid':return False
 return ds<=3

def eligibility(q,ban,st,active,d,e3,rank):
 if q>=ban:return 'notice'
 if (q-1)//4-1<0 or st==0 or not active:return 'data'
 if st!=d:return 'flip'
 if e3==d:return 'E3'
 if rank!=d:return 'rank'

def origins(x,meta,q):
 ZAA(x.t+1==q,'SIGNAL_CLOCK')
 a=dict(x.signal.get('wait',{}))
 if q%4==1:
  for i in np.flatnonzero(x.last_flip):
   d=int(x.last_flip[i])
   if d==x.rank[i]and q<x.notice[i]:
    f=x.fast[i].s
    ds,why=distance(d,f[_5],f['prev'],f['b'if d==1 else'u'],f['a'])
    a[x.syms[i]]=[q,d,meta[i][1:4],why=='valid'and ds>3,None]
 return a

def signals(x,meta,q,samples,members,until=NOTICE_SENTINEL):
 origins_now=origins(x,meta,q)
 wait={};out=[];cancel={}
 if origins_now:
  index={s:i for i,s in enumerate(x.syms)}
  for s,(anchor,d,ident,far,listing)in origins_now.items():
   i=index.get(s)
   if i is None or ident!=meta[i][1:4]or members.get(s)!=ident+[True]:
    cancel[s]='identity'
    continue
   h=x.hours[i].s
   if far:
    why=eligibility(q,x.notice[i],h[_5],x.hour[-1][1][i],d,x.last_e3[i],x.rank[i])
    if why or q>=until:
     cancel[s]=why or 'end'
     continue
   px=samples.get(s)
   if not px:
    cancel[s]='quote'
    continue
   if far:
    if listing and listing!=px[2]:
     cancel[s]='identity'
     continue
    f=x.fast[i].s
    if not release(d,f[_5],px[1],f['b'if d==1 else'u'],f['a']):
     wait[s]=[anchor,d,ident,True,px[2]]
     continue
   row=ZEL({'s':h,'e3':x.last_e3[i]},d)
   out.append(dict(symbol=s,side=d,anchor=anchor,branch='wait'if far else'direct',identity=ident,
                   listing=px[2],sample=px[:2],k1=row[_K],state=row[_2]))
 out.sort(key=lambda c:(c['branch']=='wait',c[K5],c[K8]))
 return dict(wait=wait,released=out,cancel=cancel)

def sample_price(page,cut,now):
 if page.get(KB)or page.get(_4)!=0 or not page.get('loss_known'):return None
 ticks=[(e[_9],_f(e['k'][Ai]))for e in page[_q]if cut<=e['k'][Ah]<=e[_9]<=now and now-e[_9]<=ZCH and type(e['k'].get('n'))is int and e['k']['n']>0 and type(e['k'].get('T'))is int and e[_9]<=e['k']['T']]
 if ticks:
  t,p=max(ticks)
  if all(a!=t or b==p for a,b in ticks):return [t,p]

def signal_frame(x,epoch):
 sig=x.signal
 q=x.t
 rows={}
 picks=[]
 for c in sig.get('released',[]):
  s=c[K5]
  rows[s]={_K:c[_K],_2:c[_2]}
  picks.append(dict(c,signal_cut_ms=epoch+q*SLOT_MS,reference_close=c['sample'][1]))
 return dict(q=q,cut_ms=epoch+q*SLOT_MS,has_frame=bool(sig),current=sig.get(_E,False),rows=rows,
             candidates=picks,pick=sig.get('pick'),origin_hash=fingerprint(sig))

def make_signal(x,meta,reg,q,packet,bank,store,intent,head,active,bars,now):
 if 'signal'in intent:
  z=intent['signal']
  ZAA(z['catalog']==reg['fingerprint']and z[_u]==head[_B],'INTENT_DRIFT')
  return z
 cut=packet['cut']
 samples={s:p for s,p in packet.get('samples',{}).items()if p and cut<=p[0]<=now and now-p[0]<=ZCH}
 z=signals(x,meta,q,samples,reg[_b])
 n=(q-1)//16*16
 covered=n>=208 and all(n-r[4]>192 or r[2]is not None and r[2]>=bank.epoch+(n-192)*SLOT_MS for r in meta)
 arm=None
 z.update(current=covered,scope=bank.identity,catalog=reg['fingerprint'],parent=head[_B],arm=arm,pick=None)
 for c in z['released']:
  i=x.syms.index(c[K5])
  c[K7]='EXPLORATORY_READ_ONLY'if active[i]else'SCREENED_BUT_LAST_BAR_INACTIVE'
  if active[i]and c[_K]and ZAQ(c[K8],float(bars[i,3]),c[_K]):c[K7]='K1_REFERENCE_CROSSED'
 return z

def science_step(store,bank,packet,registry,source,now,pulse,clock,archive=None):
 D=packet['cut']
 ZAA(type(D)is int and D<=now,'FUTURE_CUT')
 K,S=ZAS(store,bank)
 if K or S:
  ZAA(INTENT in store,'CUT_JOURNAL_LOST')
 if S:
  ak=record(store,bank,INTENT)
  ZAA(ak is not None and digest(ak.get(_D)),'PENDING_WITHOUT_SEALED_INTENT')
 ZBA(store,bank,K)
 q=ZFA(bank,K,D)
 ac=record(store,bank,INTENT)if INTENT in store else None
 if not ac:
  ae=packet['catalog'][KF]
  ZAA(D<=ae<D+SLOT_MS and registry['at']==ae,'CATALOG_CUT_MISMATCH')
 I=stage_cut(store,bank,K,registry,q,D,packet.get('origin'))
 B,C=(I[_d],I['required'])
 T=K[2][_d]if K else B
 aa={r[0]:r for r in T}
 if archive:
  ZAA(set(C)==set(archive['sources'])and all((archive['sources'][U].get(L15)==aa[U][1:4]for U in C)),'ARCHIVE_SOURCE_IDENTITIES')
 else:
  ZAA(all((current_member(registry,aa[U])for U in C)),'RECOVERY_SOURCE_IDENTITY_CHANGED')
 if K is None:
  F=[r[0]for r in B]
  N=FixedCutObserver(bank.epoch,F,[NOTICE_SENTINEL]*len(F))
  O=[]
  for H,v,E,_ in batches(source,C,{r[0]:r[1]for r in B},bank.epoch,D,now,pulse,clock):
   R=CompactRankState(H,[NOTICE_SENTINEL]*len(H))
   for i in range(q):
    R.step(i,v[i],E[i])
   O.append(R)
  af={r[0]for r in B if r[4]==q}
  if af:
   Z={s:R for R in O for s in R.syms}
   O=[ZBR(_ns(),s,q,NOTICE_SENTINEL)if s in af else ZDM(Z[s],s)for s in F]
  N.core=merge_bootstrap(O,F)
  P=None
 else:
  G=K[2][_d]
  F=[r[0]for r in G]
  N=restore_observer(K[2][_c],bank.epoch,F)
  W=np.full((len(F),6),np.nan)
  E=np.zeros(len(F),dtype=bool)
  ab={s:i for i,s in enumerate(F)}
  for H,v,an,_ in batches(source,C,{r[0]:r[1]for r in G},D-SLOT_MS,D,now,pulse,clock):
   ix=[ab[s]for s in H]
   W[ix]=v[0]
   E[ix]=an[0]
  sig=make_signal(N.core,G,registry,q,packet,bank,store,I,K[0],E,W,now)
  _,_,P=N.core.step(q-1,W,E)
  if G!=B:
   H=[r[0]for r in B]
   ai={r[0]:r for r in G}
   aj={r[0]for r in B if r!=ai.get(r[0])}
   N=transition(_ns(),N,{'roster':H,'active':H,'reset':aj})
  N.core.signal=sig
 J=bank.wrap(B,N)
 V=J[_c][_e]
 if 'target_seal' in I:
  ZAA(I[_D]==V,'RECOVERY_TARGET_CHANGED')
 else:
  put(store,bank,INTENT,dict(I,target_seal=V,signal=N.core.signal))
 bank.commit(store,J,reserve=reserve(store))
 Y,_=ZAS(store,bank)
 ZAA(Y and Y[2][_c][_e]==J[_c][_e],'POST_COMMIT')
 ZBA(store,bank,Y)
 am=signal_frame(N.core,bank.epoch)
 return(J,N,am,am[_E])

def ZBV(row,proof,cut,now,e=True):
 p=proof if isinstance(proof,dict)else{}
 d=p.get(_n)
 if not(isinstance(d,str)and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',d)):return False
 o=ZDS(d)
 return p.get(K5)==row[0]and p.get(_k)==row[1]and row[2]in(None,o)and p.get(_L)=='USDT'and p.get(Ae)=='PERPETUAL'and(not e or p.get(K7)=='TRADING'and str(p.get('deliveryDate')).startswith('2100'))and type(p.get(KF))is int and cut<=p[KF]<=now and cut-o>=ZEZ

EP={'ms':None}

NATIVE_SCOPE='auto106.observer.06c03.v1'

BOOT_MIN_Q,BOOT_MAX_Q=(404,499)

NATIVE_MAX_BATCHES=34

JOURNAL='a98_txn'

STATE_KEYS=(ANCHOR,REG,INTENT,BOOK,mk('a'),mk('b'))+tuple(ZAC())+(JOURNAL,)

_plain=ZAJ

ZEE=frozenset(ZAC())

SEGMENTS=('recover','pre','stage','publish','cleanup','post')

SEG_KEYS={'recover':tuple(ZAC()),'pre':(REG,INTENT),'stage':(JOURNAL,)+tuple(ZAC()),'publish':(JOURNAL,mk('a'),mk('b')),'cleanup':(JOURNAL,)+tuple(ZAC()),'post':(INTENT,REG,JOURNAL),'book':(BOOK,)}

class NativeStore(dict):
 def __init__(self,initial=None):
  super().__init__()
  for k in STATE_KEYS:
   v=(initial or{}).get(k)
   if v is not None:
    dict.__setitem__(self,k,_plain(v))
  self.seg='pre'
  self.writes=0
  self.segments={s:{}for s in SEGMENTS+('book',)}
 def __setitem__(self,k,v):
  ZAA(k in STATE_KEYS,'UNDECLARED_STATE_KEY')
  v=_plain(v)
  A=self.seg
  if k==BOOK:
   A='book'
  elif A=='pre' and k in ZEE:
   A='recover'
  elif A in('stage','publish','cleanup')and k not in SEG_KEYS[A]:
   A='post'
  ZAA(k in SEG_KEYS[A],'SEGMENT_KEY:'+A+':'+k)
  dict.__setitem__(self,k,v)
  self.segments[A][k]=v
  self.writes+=1
 def phase(self,name,q):
  self.seg=name.lower()
  A=self.get(JOURNAL)or{}
  self[JOURNAL]={'phase':name,'q':q,'seq':int(A.get('seq',0))+1}
 def plan(self,start):
  B={k:v for k,v in(start or{}).items()if v is not None}
  D={}
  for C in SEGMENTS:
   A=self.segments[C]
   B.update(A)
   E=bool(A)
   if C in('stage','cleanup'):
    E=any((k!=JOURNAL for k in A))
   D[C]={'run':E,'values':{k:B.get(k)for k in SEG_KEYS[C]},'dirty':sorted(A)}
  return D

def journal_recover(store,bank):
 j=store.get(JOURNAL)
 if not j:
  return ''
 try:
  if j.get(L21)in('DONE','CLEANUP'):
   try:
    A=bank.inspect(store)[0]
   except ValueError as exc:
    return 'BLOCKED_PERSISTENCE_LOSS:'+str(exc)
   if A is None or A[0][_z]<int(j.get(_z,-1)):
    return 'BLOCKED_PERSISTENCE_LOSS'
  if j.get(L21)=='DONE':
   return ''
  E,D,C=bank.inspect(store)
  if 'CORRUPT' in D.values()or C:
   return 'BLOCKED_'+str(j.get(L21))
  bank.collect(store,D)
  return 'RECOVERED_'+str(j.get(L21))
 except(ValueError,KeyError,TypeError,IndexError)as exc:
  return 'FAILED_'+str(j.get(L21))+':'+str(exc)

def journal_done(store,bank):
 j=store.get(JOURNAL)
 if not j or j.get(L21)=='DONE':
  return ''
 try:
  A,C,B=bank.inspect(store)
 except ValueError as exc:
  return 'JOURNAL_OPEN:'+str(exc)
 if not(A and(not B)and('CORRUPT' not in C.values())):
  return 'JOURNAL_OPEN:BANK_STATE'
 if A and(not B)and('CORRUPT' not in C.values())and(set(pool(store))<=set().union(*(refs(store[mk(b)])for b in 'ab' if C.get(b)=='VALID'))):
  store[JOURNAL]={'phase':'DONE','q':A[0][_z],'seq':int(j.get('seq',0))+1}
  return ''
 return 'JOURNAL_OPEN:UNREFERENCED_UNITS'

def ZEF(old_rows,current):
 B=copy.deepcopy(old_rows)
 for D,F in B.items():
  if D not in current:
   F[3]=False
 for D,(E,A)in current.items():
  C=B.get(D)
  if C is None:
   B[D]=[E,A,1,True]
  elif not C[3]or C[:2]!=[E,A]:
   B[D]=[E,A,C[2]+1,True]
 return B

def origin_evidence(store,bank,envelope,items_by_sym,cut):
 C=ZAF(envelope,envelope[KF])
 F=record(store,bank,REG)[_b]if REG in store else{}
 I=ZEF(F,C)
 D,H,E=([],[],0)
 for B in sorted(C):
  G=items_by_sym.get(B)
  J,A,K,_=I[B]
  if G is None or(A is not None and A>bank.epoch):
   E+=1
   H.append([B,'NOT_CONTINUOUS'])
   continue
  try:
   v,M=ZBY([G],[B],bank.epoch,cut)
  except ERRS_1 as exc:
   E+=1
   H.append([B,'NOT_CONTINUOUS',str(exc)[:40]])
   continue
  D.append([B,J,A,K])
  H.append([B,'CONTINUOUS',int(v.shape[0]),fingerprint(v[:,0,:].tolist())])
 return{'epoch_ms':bank.epoch,'cut_ms':cut,'continuous_from_epoch':D,'evidence_sha256':fingerprint(H),'continuous':len(D),'not_continuous':E,'epoch_approved':False}

def usable_page(r):
 if not isinstance(r,dict):return False
 for p in (r,r.get('_meta'),r.get('pagination'),r.get('meta')):
  if p is None:continue
  if not isinstance(p,dict) or p.get(KB) or p.get(M10,True)is not True or p.get('partial') or p.get(M2) or p.get(M3) or p.get('hasMore') or p.get('incomplete'):return False
 return True

def utc_now_ms():
 d=datetime.now(timezone.utc)-datetime(1970,1,1,tzinfo=timezone.utc)
 return d.days*ZBO+d.seconds*1000+d.microseconds//1000

def native_gate():
 return dict(live_gate(),execution_enabled=EXECUTION_ENABLED,epoch_approved=EPOCH_APPROVED is True,epoch_candidate_ms=EP[_S],sent=0)

def native_bound(store,bank):
 return store.get(ANCHOR)is not None and record(store,bank,ANCHOR)=={'native':True,'epoch':bank.epoch,'scope':bank.identity}

def catalog_receipt(result):
 A=utc_now_ms()
 C={'ok':False,'reason':'','envelope':None,'observed_ms':A,'returned':0,'matched':None,'members':[],'bases':{},'usdt_members':0}
 if not isinstance(result,dict)or not isinstance(result.get(_t),list):
  C['reason']='CATALOG_RESPONSE'
  return C
 F=result[_t]
 C['returned']=len(F)
 G=result.get('_meta')if isinstance(result.get('_meta'),dict)else{}
 E=G.get('filtered')if isinstance(G.get('filtered'),dict)else None
 D=E.get('matched_count')if E else None
 C['matched']=D
 if E is None or type(D)is not int or D!=len(F)or 'PERPETUAL' not in str(E.get('where',''))or('TRADING' not in str(E.get('where','')))or(G.get(M2)and(G[M2].get('returned_count')!=G[M2].get('original_count')if isinstance(G[M2],dict)else True)):
  C['reason']='CATALOG_COUNT_UNVERIFIED'
  return C
 H={'filtered_before_limit':True,'truncated':False,'returned':len(F),'matched':D}
 try:
  X=[r for r in F if isinstance(r,dict)and r.get(_L)=='USDT'and r.get(K5)!=str(r.get(_k))+'USDT'];F=[r for r in F if r not in X];C['excluded']=len(X)
  I=ZDO({'items':F},ZBK,A,dict(H,returned=len(F),matched=len(F)))
  B=ZAF(I,A)
 except ERRS_2 as exc:
  C['reason']=str(exc)
  return C
 C.update(ok=True,envelope=I,members=sorted(B),bases={s:B[s][0]for s in B},usdt_members=len(B))
 return C

def scan_plan(gate,receipt,state_in):
 E=utc_now_ms()
 F=E//SLOT_MS*SLOT_MS
 q=(F-EP[_S])//SLOT_MS
 C={k:v for k,v in(state_in or{}).items()if v is not None}
 D=mk('a')not in C and mk('b')not in C
 A={'allowed':False,'reason':'','cut_ms':F,'q':q,'epoch_ms':EP[_S],'bound':native_bound(C,ScienceBank(NATIVE_SCOPE,EP[_S])),'bootstrap':D,'requests':[],'limit':8}
 B=receipt.get('members')or[]
 if not gate.get('epoch_approved'):
  A['reason']='EPOCH_NOT_APPROVED'
 elif not receipt.get(_X):
  A['reason']='CATALOG:'+str(receipt.get(L20))
 elif E<F+ZAI*1000:
  A['reason']='CUT_ALIGNMENT_DELAY'
 elif not A['bound']:
  A['reason']='UNBOUND_STORE'
 elif D and(not BOOT_MIN_Q<=q<=BOOT_MAX_Q):
  A['reason']='FIXED_BOOTSTRAP_WINDOW'
 elif len(B)>NATIVE_MAX_BATCHES*20:
  A['reason']='ROSTER_EXCEEDS_BATCH_BUDGET'
 else:
  G=receipt['bases']
  A['requests']=[[{'base':G[s],'quote':'USDT'}for s in B[i:i+20]]for i in range(0,len(B),20)]
  A['limit']=500 if D else 8
  A['allowed']=True
  if not D:
   try:
    bank=ScienceBank(NATIVE_SCOPE,EP[_S])
    head,pending=ZAS(C,bank)
    if head and head[0][_z]==q:
     A['requests']=[]
    elif head and head[0][_z]==q-1 and not pending and not (record(C,bank,INTENT)or{}).get(_D):
     raw=head[2]
     x=restore_observer(raw[_c],bank.epoch,[r[0]for r in raw[_d]]).core
     A['watch']=origins(x,raw[_d],q)
   except ERRS_5 as exc:
    A.update(allowed=False,requests=[],reason='SCAN_HEAD:'+str(exc)[:70])
 return A

def ZCS():
 return{s:{'run':False,'values':{k:None for k in SEG_KEYS[s]},'dirty':[]}for s in SEGMENTS}

def native_science(state_in,receipt,plan,fetched):
 try:
  return ZCT(state_in,receipt,plan,fetched)
 except ERRS_3 as exc:
  return{'ran':True,'changed':False,'writes':0,'recovery':'','origin':None,'entry_halt':'SCIENCE_STAGE_FAILED','errors':[type(exc).__name__+':'+str(exc)[:160]],'risk':[],'science':None,'retry':False,'persist':ZCS()}

def ZCT(state_in,receipt,plan,fetched):
 I={'ran':False,'changed':False,'writes':0,'recovery':'','origin':None,'entry_halt':plan.get(L20,''),'errors':[],'risk':[],'science':None,'retry':False,'persist':ZCS()}
 if not plan.get('allowed'):
  return I
 G=ScienceBank(NATIVE_SCOPE,plan['epoch_ms'])
 F={k:v for k,v in(state_in or{}).items()if k in STATE_KEYS and v is not None}
 A=NativeStore(F)
 if not native_bound(A,G):
  return dict(I,entry_halt='UNBOUND_STORE')
 B=journal_recover(A,G)
 if B.startswith('BLOCKED')or B.startswith('FAILED'):
  return dict(I,ran=True,recovery=B,entry_halt='JOURNAL_'+B,writes=A.writes,changed=A.writes>0,persist=A.plan(F))
 M=utc_now_ms()
 by_sym={}
 ZAA(len(fetched)==len(plan['requests']),'BATCH_COUNT')
 for b,req in zip(fetched,plan['requests']):
  L,P=ZBU(b.get('result'),b.get(L5))
  expected={r['base']+r['quote']for r in req}
  ZAA(len(L)==len(expected)and{o.get(K5)for o in L}==expected,'BATCH_MEMBERS')
  for O in L:
   name=O.get(K5)
   ZAA(name not in by_sym,'BATCH_DUPLICATE')
   by_sym[name]=(O,P)
 def source(names,start_ms,cut,params):
  ZAA(all((n in by_sym for n in names)),'BATCH_NOT_PREFETCHED')
  ZAA(params['kline'][Ao]<=plan[Ao],'BATCH_LIMIT_SHORT')
  return([by_sym[n][0]for n in names],max((by_sym[n][1]for n in names)))
 E=None
 if plan.get('bootstrap'):
  E=origin_evidence(A,G,receipt['envelope'],{s:v[0]for s,v in by_sym.items()},plan[M18])
 J={'now_ms':M,'cut':plan[M18],'catalog':receipt['envelope'],'origin':E,'samples':plan.get('samples',{}),'first':plan.get('first')}
 C={'errors':[],'risk':[],'entry_halt':'NATIVE_PUBLICATION_REQUIRED'}
 try:
  cut=plan[M18]
  ZAA(cut+ZAI*1000<=M<cut+SLOT_MS,'CUT_ALIGNMENT_DELAY_OR_EXPIRED')
  with ZCX:
   first=REG not in A and not any(k.startswith(PREFIX)or k==INTENT for k in A)
   reg=catalog_state(A,G,J['catalog'],M,first=first)
   head,pending=ZAS(A,G)
   if head and not pending and head[0][_z]==plan[_z]:
    ZBA(A,G,head)
    state=head[2]
    obs=restore_observer(state[_c],G.epoch,[r[0]for r in state[_d]])
    emit=signal_frame(obs.core,G.epoch)
    B='RESUME'
   else:
    state,obs,emit,coverage=science_step(A,G,J,reg,source,M,lambda:None,utc_now_ms)
   C['science']={'q':obs.core.t,'generation':state[_a],'seal':state[_c][_e],'coverage':emit[_E]}
   C['frame']=emit
 except ERRS_4 as exc:
  C[_O].append('SCIENCE:'+str(exc))
  C['entry_halt']='SCIENCE_STAGE_FAILED'
 A.seg='post'
 D=journal_done(A,G)
 K=C.get(_O,[])+([D]if D else[])
 if A.segments[L19]:
  K.append('BOOK_WRITE_IN_SCIENCE_ROUND')
 H=None if E is None else{k:E[k]for k in('continuous','not_continuous','evidence_sha256','epoch_approved')}
 return{'ran':True,'changed':A.writes>0,'writes':A.writes,'recovery':B,'origin':H,'entry_halt':C.get(_r,''),'errors':K,'risk':C.get('risk',[]),'science':C.get(_c),'decision_frame':C.get('frame'),'retry':False,'sent':0,'persist':A.plan(F)}

def publication(state,plan,science,verified):
 now=utc_now_ms()
 try:
  ZAA(verified.get(_X)and science.get('ran')and not science.get(_O)and science.get(_r)=='NATIVE_PUBLICATION_REQUIRED','PUBLICATION_NOT_READY')
  G=plan[M18]
  q=plan[_z]
  ZAA(G+ZAI*1000<=now<G+SLOT_MS and G==EP[_S]+q*SLOT_MS,'PUBLICATION_EXPIRED')
  B=ScienceBank(NATIVE_SCOPE,EP[_S])
  ZAA(native_bound(state,B),'PUBLICATION_BINDING')
  J,M=ZAS(state,B)
  ZAA(J and not M and J[0][_z]==q and record(state,B,INTENT)is None,'PUBLICATION_HEAD')
  j=state.get(JOURNAL)or{}
  ZAA(j.get(L21)=='DONE' and j.get(_z)==q,'PUBLICATION_JOURNAL')
  H=J[2]
  D=science[_c]
  ZAA(D[_z]==q and D['seal']==H[_c][_e]and D[_a]==H[_a],'PUBLICATION_SEAL')
  N=record(state,B,REG)
  K=H[_d]
  ZAA(all(current_member(N,r)for r in K),'PUBLICATION_ROSTER')
  ob=restore_observer(H[_c],B.epoch,[r[0]for r in K])
  I=science['decision_frame']
  ZAA(I==signal_frame(ob.core,B.epoch),'PUBLICATION_FRAME')
  if J[0][_s]>1:
   z=ob.core.signal
   ZAA(z[_u]==J[0][_u]and z['catalog']==N['fingerprint']and z['scope']==B.identity,'ORIGIN_DRIFT')
  return{'ok':True,'reason':'','q':q,'seal':D['seal'],'candidates':len(I[_j]),'current':I[_E],'decision':fingerprint(I)}
 except ERRS_3 as exc:
  return{'ok':False,'reason':str(exc)[:120],'candidates':0,'current':False}

def ZAG(segment,run,prior_ok,expected,actual):
 if not run:
  return{'segment':segment,'ok':bool(prior_ok),'checked':0,'mismatch':[]}
 A=sorted((k for k in expected if _plain(actual.get(k))!=expected[k]))
 return{'segment':segment,'ok':bool(prior_ok)and(not A),'checked':len(expected),'mismatch':A}

def verify_seg(segment,run,prior_ok,expected,actual):
 return ZAG(segment,run,prior_ok,expected,dict(zip(SEG_KEYS[segment],actual)))

@node('std:fetch')
async def fetch_catalog(contract_type,limit):
 try:
  return datahub_futures_symbol_list(contract_type=contract_type,limit=limit)
 except Exception as exc:
  ctx.exception(exc,reason='CATALOG_READ_FAILED')
  return{'read_retry':isinstance(exc,(ConnectionError,TimeoutError)),'error':type(exc).__name__+':'+str(exc)[:160]}

@node('std:fetch')
async def fetch_batches(requests,interval,limit):
 B=[]
 for A in requests:
  transient=False
  try:
   C=datahub_futures_market_data(params={'symbols':A,'kline':{'enabled':True,'interval':interval,'limit':limit}})
  except Exception as exc:
   ctx.exception(exc,reason='MARKET_READ_FAILED')
   transient=isinstance(exc,(TimeoutError,ConnectionError))
   C={'error':type(exc).__name__+':'+str(exc)[:160]}
  B.append({'result':C,'received_ms':utc_now_ms(),'read_retry':transient})
 return{'batches':B}

def valid_event(p,s,now):
 if not market_scope(p,s,'1m')or p.get('s')!=s:return False
 k=p.get('k')
 if not market_scope(k,s,'1m') or k.get('s')!=s or k.get('i')!='1m':return False
 e,t,u=p.get('E'),k.get('t'),k.get('T')
 h,l,c=(_f(k.get(n)) for n in ('h','l','c'))
 return (type(e)is int and type(t)is int and t%60000==0 and t<=e<=now and
         (u is None or u==t+59999) and None not in (l,c,h) and 0<l<=c<=h)

@node('std:fetch',step_key=lambda symbol,interval,market_type,seg:f'{symbol}:{seg}')
async def k_stream(symbol,interval,market_type,seg):
 try:
  result=kline_stream(symbol=symbol,interval=interval,market_type=market_type)
  now=utc_now_ms()
  if usable_page(result)and market_scope(result,symbol,interval)and isinstance(result.get('batch'),list)and all(valid_event(e,symbol,now)for e in result['batch']):
   drop=result.get(_4,0)
   if type(drop)is int and drop>=0:return dict(batch=result[_q],dropped=drop,loss_known=_4 in result)
 except Exception as exc:
  ctx.log('WARN','STREAM_READ_FAILED',{'symbol':symbol,'error':str(exc)[:100]})
 return{'batch':[],'error':'STREAM_UNAVAILABLE'}

def detail_page(r,base,t):
 rows=r['symbols']
 ZAA(isinstance(rows,list)and len(rows)<=20,'DETAIL_COUNT')
 target=base+'USDT'
 seen=set()
 stamp=t
 count=scope=False
 for k in (None,'_meta','meta','pagination'):
  p=r if k is None else r.get(k,{})
  for v in (p,p.get('filtered',{})):
   ZAA(usable_page(v)and not v.get('failed')and all(v.get(a,False)is False for a in(M2,M3,'hasMore','partial','incomplete')),'DETAIL_PAGE')
   if _k in v:
    ZAA(v[_k]==base,'DETAIL_SCOPE')
    scope=True
   if 'matched_count'in v:
    n=v['matched_count']
    ZAA(type(n)is int and n==len(rows),'DETAIL_COUNT')
    count=True
   if KF in v:
    ZAR(v[KF],t,'DETAIL_STALE')
    stamp=min(stamp,v[KF])
 ZAA(len(rows)<20 or scope and count,'DETAIL_SATURATED')
 for x in rows:
  s=x[K5]
  ZAA(isinstance(s,str)and s and s not in seen and x[_k]==base and usable_page(x)and not x.get('failed')
      and (s==target or not s.endswith('USDT')) and all(isinstance(x.get(a),str)and x[a]for a in (_L,Ae)),'DETAIL_ROW')
  seen.add(s)
  if s==target:
   ZAR(x.get(KF,t),t,'DETAIL_STALE')
   ZAA(x[_L]=='USDT'and x[Ae]=='PERPETUAL'and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x[_n])and 0<ZDS(x[_n])<=t,'DETAIL_ID')
   row=dict(x,observed_ms=min(stamp,x.get(KF,t)))
 if target not in seen:return dict(rows={},evidence='MISSING')
 return dict(rows={target:row},evidence='SCOPED_COUNT'if count and scope else'ROW_ONLY')

@node('std:fetch')
async def fetch_waiting_proofs(pages,watch,cut):
 samples={}
 for symbol,page in pages.items():
  tick=sample_price(page,cut,utc_now_ms())
  origin=watch[symbol]
  listing=None
  if not (tick and origin[2][1] is None):
   if tick:samples[symbol]=tick+[listing]
   continue
  base=origin[2][0]
  try:
   r=usdm_futures_exchange_info(baseAsset=base,limit=20)
   receipt=detail_page(r,base,utc_now_ms())
  except Exception as exc:
   ctx.exception(exc,reason='PROOF_READ_FAILED')
   receipt=dict(rows={},evidence='UNAVAILABLE')
  proof=receipt['rows'].get(symbol)
  if proof and ZBV([symbol]+origin[2],proof,cut,utc_now_ms()):listing=proof[_n]
  elif origin[3]:tick=None
  if tick:samples[symbol]=tick+[listing]
 return{'samples':samples}

@workflow
async def execute_strategy():
 node_results={}
 nr=node_results
 sg=ctx.state.get
 now=utc_now_ms()
 cut=now//SLOT_MS*SLOT_MS
 if now-cut<ZAI*1000:return observer_status('CUT_ALIGNMENT_DELAY')
 st={k:sg(k)for k in STATE_KEYS if sg(k)is not None}
 if st.get(BOOK)is not None:return observer_status('FOREIGN_TRADE_BOOK')
 try:
  if ANCHOR not in st:
   if st:return observer_status('NO_ANCHOR')
   epoch=(cut-ZEZ)//ZBO*ZBO
   bank=ScienceBank(NATIVE_SCOPE,epoch)
   anchor=seal_record(bank,ANCHOR,{'native':True,'epoch':epoch,'scope':bank.identity})
   node_results['bind_anchor']={'a93_binding':anchor}
   ctx.state['a93_binding']=nr['bind_anchor']['a93_binding']
   ZAA(_plain(sg(ANCHOR))==anchor,'OBSERVER_BIND_READBACK')
  else:
   epoch=ZAT(st[ANCHOR])['data']['epoch']
   ZAA(type(epoch)is int and epoch%ZBO==0 and epoch<=now,'ANCHOR_CLOCK')
   bank=ScienceBank(NATIVE_SCOPE,epoch)
   ZAA(native_bound(st,bank),'OBSERVER_SCOPE')
  EP['ms']=epoch
  q=(cut-epoch)//SLOT_MS
  j=sg(JOURNAL)
  if j is not None:
   ZAA(isinstance(j,dict)and type(j.get('q'))is int and j.get('phase')in('STAGE','PUBLISH','CLEANUP','DONE'),'OBSERVER_JOURNAL')
   if j['q']>q:return observer_status('CLOCK_REWIND')
   if j['q']<q-1:return observer_status('GAP_HISTORY_REQUIRED')
   if j['phase']=='DONE'and j['q']==q:
    # DONE alone is insufficient: verify head and registry before suppressing duplicate.
    head,pending=ZAS(st,bank)
    ZAA(head and not pending and head[0][_z]==q,'OBSERVER_HEAD')
    record(st,bank,REG)
    if record(st,bank,INTENT)is None:return observer_status('ALREADY_COMMITTED')
  elif any(k in st for k in tuple(ZAC())+(mk('a'),mk('b'))):return observer_status('JOURNAL_LOST')
 except ERRS_5 as exc:return observer_status('STATE_REVIEW:'+str(exc)[:80])
 node_results['live_gate']=native_gate()
 node_results['fetch_catalog']=await fetch_catalog(contract_type='PERPETUAL',limit=1000)
 node_results['catalog_receipt']=catalog_receipt(nr['fetch_catalog'])
 node_results['state_in']={k:sg(k)for k in STATE_KEYS}
 node_results['scan_plan']=scan_plan(nr['live_gate'],nr['catalog_receipt'],nr['state_in'])
 sp=nr['scan_plan']
 pages={}
 for symbol in sp.get('watch',[]):
  node_results['entry_sample']=await k_stream(symbol=symbol,interval='1m',market_type='futures',seg=2)
  pages[symbol]=nr['entry_sample']
 node_results['fetch_batches']=await fetch_batches(requests=sp['requests'],interval='15m',limit=sp['limit'])
 for symbol,page in list(pages.items()):
  if utc_now_ms()>=sp[M18]+SLOT_MS:break
  if page.get('dropped')!=0 or page.get('loss_known') is not True or page.get('error'):continue
  node_results['entry_sample_retry']=await k_stream(symbol=symbol,interval='1m',market_type='futures',seg=3)
  late=nr['entry_sample_retry']
  if late.get('dropped')==0 and late.get('loss_known') is True and not late.get('error'):
   pages[symbol]=dict(batch=page['batch']+late['batch'],dropped=0,loss_known=True)
  else:pages[symbol]=late
 node_results['waiting_proof']=await fetch_waiting_proofs(pages=pages,watch=sp.get('watch',{}),cut=sp.get(M18))
 samples=nr['waiting_proof']['samples']
 node_results['sample_plan']=dict(sp,samples=samples,first=None)
 sp=nr['sample_plan']
 node_results['science_round']=native_science(nr['state_in'],nr['catalog_receipt'],sp,nr['fetch_batches']['batches'])
 sr=nr['science_round']
 if not sr['changed']and not sr['science']and (isinstance(nr['fetch_catalog'],dict)and nr['fetch_catalog'].get('read_retry')is True or
     (sr.get('errors')==['ValueError:MARKET_RESPONSE']and any(b.get('read_retry')for b in nr['fetch_batches']['batches'])
      and all(b.get('read_retry')or (isinstance(b['result'],dict)and not b['result'].get(KB)and not b['result'].get('failed')and isinstance(b['result'].get('items'),list))for b in nr['fetch_batches']['batches']))):
  sr['retry']=True
 ps=sr['persist']
 if ps['recover']['run']:
  node_results['persist_recover']=dict(ps['recover']['values'])
  ctx.state['a93_sc_pg_0']=nr['persist_recover']['a93_sc_pg_0']
  ctx.state['a93_sc_pg_1']=nr['persist_recover']['a93_sc_pg_1']
  ctx.state['a93_sc_pg_2']=nr['persist_recover']['a93_sc_pg_2']
  ctx.state['a93_sc_pg_3']=nr['persist_recover']['a93_sc_pg_3']
  ctx.state['a93_sc_pg_4']=nr['persist_recover']['a93_sc_pg_4']
 node_results['verify_recover']=verify_seg('recover',ps['recover']['run'],True,ps['recover']['values'],[sg(k)for k in SEG_KEYS['recover']])
 if ps['pre']['run']and nr['verify_recover']['ok']:
  node_results['persist_pre']=dict(ps['pre']['values'])
  ctx.state['a93_lifecycle']=nr['persist_pre']['a93_lifecycle']
  ctx.state['a93_cut_intent']=nr['persist_pre']['a93_cut_intent']
 node_results['verify_pre']=verify_seg('pre',ps['pre']['run'],nr['verify_recover']['ok'],ps['pre']['values'],[sg(k)for k in SEG_KEYS['pre']])
 if ps['stage']['run']and nr['verify_pre']['ok']:
  node_results['persist_stage']=dict(ps['stage']['values'])
  ctx.state['a98_txn']=nr['persist_stage']['a98_txn']
  ctx.state['a93_sc_pg_0']=nr['persist_stage']['a93_sc_pg_0']
  ctx.state['a93_sc_pg_1']=nr['persist_stage']['a93_sc_pg_1']
  ctx.state['a93_sc_pg_2']=nr['persist_stage']['a93_sc_pg_2']
  ctx.state['a93_sc_pg_3']=nr['persist_stage']['a93_sc_pg_3']
  ctx.state['a93_sc_pg_4']=nr['persist_stage']['a93_sc_pg_4']
 node_results['verify_stage']=verify_seg('stage',ps['stage']['run'],nr['verify_pre']['ok'],ps['stage']['values'],[sg(k)for k in SEG_KEYS['stage']])
 if ps['publish']['run']and nr['verify_stage']['ok']:
  node_results['persist_publish']=dict(ps['publish']['values'])
  ctx.state['a98_txn']=nr['persist_publish']['a98_txn']
  ctx.state['a93_sc_a_manifest']=nr['persist_publish']['a93_sc_a_manifest']
  ctx.state['a93_sc_b_manifest']=nr['persist_publish']['a93_sc_b_manifest']
 node_results['verify_publish']=verify_seg('publish',ps['publish']['run'],nr['verify_stage']['ok'],ps['publish']['values'],[sg(k)for k in SEG_KEYS['publish']])
 if ps['cleanup']['run']and nr['verify_publish']['ok']:
  node_results['persist_cleanup']=dict(ps['cleanup']['values'])
  ctx.state['a98_txn']=nr['persist_cleanup']['a98_txn']
  ctx.state['a93_sc_pg_0']=nr['persist_cleanup']['a93_sc_pg_0']
  ctx.state['a93_sc_pg_1']=nr['persist_cleanup']['a93_sc_pg_1']
  ctx.state['a93_sc_pg_2']=nr['persist_cleanup']['a93_sc_pg_2']
  ctx.state['a93_sc_pg_3']=nr['persist_cleanup']['a93_sc_pg_3']
  ctx.state['a93_sc_pg_4']=nr['persist_cleanup']['a93_sc_pg_4']
 node_results['verify_cleanup']=verify_seg('cleanup',ps['cleanup']['run'],nr['verify_publish']['ok'],ps['cleanup']['values'],[sg(k)for k in SEG_KEYS['cleanup']])
 if ps['post']['run']and nr['verify_cleanup']['ok']:
  node_results['persist_post']=dict(ps['post']['values'])
  ctx.state['a93_cut_intent']=nr['persist_post']['a93_cut_intent']
  ctx.state['a93_lifecycle']=nr['persist_post']['a93_lifecycle']
  ctx.state['a98_txn']=nr['persist_post']['a98_txn']
 node_results['verify_post']=verify_seg('post',ps['post']['run'],nr['verify_cleanup']['ok'],ps['post']['values'],[sg(k)for k in SEG_KEYS['post']])
 ctx.log('INFO' if nr['verify_post']['ok']else 'WARN','persist_readback',{'ok':nr['verify_post']['ok'],'segment':nr['verify_post']['segment'],'mismatch':len(nr['verify_post']['mismatch'])})
 node_results['state_slot']={k:sg(k)for k in STATE_KEYS}
 node_results['publication']=publication(nr['state_slot'],sp,sr,nr['verify_post'])
 frame=sr.get('decision_frame')or{}
 ok=nr['publication']['ok']
 rows=[]
 if ok and frame.get('current'):
  for c in frame.get('candidates',[]):
   rows.append({k:c.get(k)for k in ('symbol','side','branch','sample','k1','status','anchor')})
 result=observer_status('OBSERVED'if ok else nr['publication']['reason'])
 result.update(epoch_ms=epoch,bootstrap=sp['bootstrap'],cut_ms=sp['cut_ms'],q=sp['q'],catalog=nr['catalog_receipt'].get('usdt_members'),scan=sp['reason'],publication=nr['publication'],candidates=rows,errors=sr.get('errors',[]),writes=sr.get('writes',0),retry_same_slot=bool(sr.get('retry')),persist_ok=nr['verify_post']['ok'])
 ctx.log('INFO','OBSERVER_ONLY',result)
 return result

def ZBN():
 B=utc_now_ms()
 A=B//SLOT_MS*SLOT_MS+ZAI*1000
 if A<=B:
  A+=SLOT_MS
 return min(30.0,max(0.001,(A-B)/1000.0))

async def main():
 last=None
 while True:
  await asyncio.sleep(ZBN())
  now=utc_now_ms()
  cut=now//SLOT_MS*SLOT_MS
  if now<cut+ZAI*1000 or last is not None and cut<=last:continue
  last=cut
  for i in range(3):
   try:r=await execute_strategy()
   except asyncio.CancelledError:raise
   except Exception as exc:
    ctx.exception(exc,reason='OBSERVER_LOOP_FAILED');break
   if not r.get('retry_same_slot')or i==2 or utc_now_ms()+20000>=cut+SLOT_MS-180000:break
   await asyncio.sleep(20)
   if utc_now_ms()//SLOT_MS*SLOT_MS!=cut:break

def observer_status(reason):
 return dict(mode='OBSERVATION_ONLY',trade_authorized=False,dispatch_calls=0,reason=reason,candidates=[])

