#!/usr/bin/env python3
# 사용: sync.py personal.html memo_plain.html [제외목록.txt]
# youtube-personal의 1~90번 분류를 memo(평문)에 똑같이 맞춘다. 바뀐 내용을 출력. 결과는 memo_plain.html에 덮어씀.
import sys,re
P=open(sys.argv[1],encoding='utf-8').read();mf=sys.argv[2];M=open(mf,encoding='utf-8').read()
EX=set()
if len(sys.argv)>3:
  try: EX={l.strip().split('\t')[-1] for l in open(sys.argv[3],encoding='utf-8') if l.strip()}
  except FileNotFoundError: pass
SH=re.compile(r'  <div class="sh"><h2 id="c(\d+)">([^<]*)</h2>')
def secs(s):
  d={}
  for m in SH.finditer(s):
    a=m.start();rest=s[m.end():]
    nx=[x for x in (rest.find('  <div class="sh">'),rest.find('  <div id="end">')) if x>=0]
    d[int(m.group(1))]=(m.group(2),a,m.end()+min(nx))
  return d
W=lambda x:re.sub(r'\s+','',x)
def strip_ex(block):
  if not EX: return block
  for u in EX:
    block=re.sub(r'    <div class="item">(?:(?!    </div>).)*?'+re.escape(u)+r'.*?\n    </div>\n','',block,flags=re.S)
  n=[0]
  def rn(m): n[0]+=1;return '<p class="t">%d. '%n[0]
  return re.sub(r'<p class="t">\d+\. ',rn,block)
log=[]
ps=secs(P)
for n in sorted(ps):
  if n>90: continue
  name,a,b=ps[n];want=strip_ex(P[a:b]);ms=secs(M)
  if n in ms:
    _,c,d=ms[n]
    if W(M[c:d])!=W(want): M=M[:c]+want+M[d:];log.append('고침 %d %s'%(n,name))
  else:
    later=[k for k in ms if k>n];pos=ms[min(later)][1] if later else M.find('  <div id="end">')
    M=M[:pos]+want+M[pos:];log.append('추가 %d %s'%(n,name))
for n in sorted(secs(M)):
  if n<=90 and n not in ps:
    _,c,d=secs(M)[n];M=M[:c]+M[d:];log.append('삭제 %d'%n)
# 위쪽 단추
BT=re.compile(r'<a href="#c(\d+)">([^<]*)</a>')
pb={int(m.group(1)):m.group(0) for m in BT.finditer(P)}
for n in sorted(pb):
  if n>90: continue
  mb={int(m.group(1)):m.group(0) for m in BT.finditer(M)}
  if n in mb:
    if mb[n]!=pb[n]: M=M.replace(mb[n],pb[n],1);log.append('단추 고침 %d'%n)
  else:
    later=[k for k in mb if k>n]
    if later: M=M.replace(mb[min(later)],pb[n]+mb[min(later)],1);log.append('단추 추가 %d'%n)
mb={int(m.group(1)):m.group(0) for m in BT.finditer(M)}
for n in mb:
  if n<=90 and n not in pb: M=M.replace(mb[n],'',1);log.append('단추 삭제 %d'%n)
open(mf,'w',encoding='utf-8').write(M)
print('\n'.join(log) if log else '차이 없음')
