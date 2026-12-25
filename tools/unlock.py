#!/usr/bin/env python3
# 사용: unlock.py 잠긴index.html 비밀번호 출력.html
import sys,re,json,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
f,pw,out=sys.argv[1:4]
s=open(f,encoding='utf-8').read()
D=json.loads(re.search(r'<script id="enc" type="application/json">(.*?)</script>',s,re.S).group(1))
u=base64.b64decode
key=PBKDF2HMAC(hashes.SHA256(),32,u(D['s']),D['n']).derive(pw.encode())
open(out,'w',encoding='utf-8').write(AESGCM(key).decrypt(u(D['i']),u(D['c']),None).decode('utf-8'))
print('ok')
