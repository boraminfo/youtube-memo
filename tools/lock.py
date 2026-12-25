#!/usr/bin/env python3
# 사용: lock.py 원본.html 비밀번호 출력.html  (GHEDIT 부분은 빼고 잠근다)
import sys,os,re,base64,json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
src,pw,out=sys.argv[1:4]
html=open(src,encoding='utf-8').read()
plain=re.sub(r'<!-- GHEDIT:START -->.*?<!-- GHEDIT:END -->','',html,flags=re.S)
head=html[:html.find('</head>')]
keep=[l for l in head.split('\n') if re.match(r'\s*<(meta|title|link rel="(apple-touch-icon|icon|manifest)")',l) and 'claude:search' not in l]
IT=200000
salt=os.urandom(16);iv=os.urandom(12)
key=PBKDF2HMAC(hashes.SHA256(),32,salt,IT).derive(pw.encode())
ct=AESGCM(key).encrypt(iv,plain.encode('utf-8'),None)
b=lambda x:base64.b64encode(x).decode()
data=json.dumps({"s":b(salt),"i":b(iv),"n":IT,"c":b(ct)})
page='''<!DOCTYPE html>
<html lang="ko">
<head>
%s
<meta name="robots" content="noindex,nofollow">
<style>
:root{color-scheme:light dark}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;background:light-dark(#f3f8fc,#14202a);color:light-dark(#1d2b36,#e6eef4)}
.box{width:min(88vw,340px);padding:28px 24px;border-radius:18px;background:light-dark(#fff,#1e2d39);box-shadow:0 6px 24px rgba(0,0,0,.12);text-align:center}
h1{font-size:21px;margin:0 0 6px}
p{margin:0 0 18px;font-size:14px;opacity:.75}
input[type=password]{width:100%%;box-sizing:border-box;font-size:18px;padding:12px;border-radius:10px;border:1px solid light-dark(#bcd3e4,#3d5466);background:light-dark(#fff,#13202a);color:inherit;text-align:center}
button{margin-top:12px;width:100%%;font-size:17px;font-weight:700;padding:12px;border:0;border-radius:10px;background:light-dark(#bfe6ff,#2b5f80);color:inherit}
label{display:block;margin-top:12px;font-size:14px;opacity:.85}
.err{color:#d33;font-size:14px;min-height:20px;margin-top:10px}
</style>
</head>
<body>
<form class="box" id="f">
<h1>세계로클럽-공부방</h1>
<p>비밀번호를 넣어 주세요.</p>
<input type="password" id="pw" autocomplete="current-password" inputmode="text" autofocus>
<label><input type="checkbox" id="rm" checked> 오늘 밤 12시까지 기억하기</label>
<button type="submit">열기</button>
<div class="err" id="er"></div>
</form>
<script id="enc" type="application/json">%s</script>
<script>
(function(){
var D=JSON.parse(document.getElementById('enc').textContent),K='memo_pw';
function today(){return new Date(Date.now()+9*3600e3).toISOString().slice(0,10)}
function u(s){var b=atob(s),a=new Uint8Array(b.length);for(var i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a}
async function open_(pw,save){
 var km=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
 var k=await crypto.subtle.deriveKey({name:'PBKDF2',salt:u(D.s),iterations:D.n,hash:'SHA-256'},km,{name:'AES-GCM',length:256},false,['decrypt']);
 var pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:u(D.i)},k,u(D.c));
 try{if(save)localStorage.setItem(K,JSON.stringify({p:pw,d:today()}));else localStorage.removeItem(K)}catch(e){}
 var h=new TextDecoder().decode(pt);document.open();document.write(h);document.close();
}
var saved=null;try{var o=JSON.parse(localStorage.getItem(K)||'null');if(o&&o.d===today())saved=o.p;else localStorage.removeItem(K)}catch(e){try{localStorage.removeItem(K)}catch(_){}}
if(saved)open_(saved,true).catch(function(){try{localStorage.removeItem(K)}catch(e){}});
document.getElementById('f').addEventListener('submit',function(e){e.preventDefault();
 var er=document.getElementById('er');er.textContent='여는 중…';
 open_(document.getElementById('pw').value,document.getElementById('rm').checked).catch(function(){er.textContent='비밀번호가 맞지 않아요.'});
});
})();
</script>
</body>
</html>
'''%('\n'.join(keep),data)
open(out,'w',encoding='utf-8').write(page)
print('ok',len(page))
