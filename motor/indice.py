from motor import *
import hashlib
root=Path(__file__).resolve().parents[1]
datos=root/'datos'
archivo=root/'mapas/Valdeluz45.schem'
lotes=json.loads((datos/'parcelas.json').read_text(encoding='utf8'))
out=datos/'indice.json'
prev=json.loads(out.read_text(encoding='utf8')) if out.exists() else {}
clave=hashlib.sha256(archivo.read_bytes()+(datos/'parcelas.json').read_bytes()+Path(__file__).read_bytes()).hexdigest()
if prev.get('firma')==clave and (datos/'alturas.csv').exists():
 print('Índice vigente')
else:
 a,p=leer(archivo)
 assert a.shape==(60,241,261) and p[0]=='air'
 nombres=[k.split('[')[0] for k in p]
 alturas=np.where(a!=0,np.arange(len(a))[:,None,None],-1).max(axis=0)
 np.savetxt(datos/'alturas.csv',alturas,fmt='%i',delimiter=',')
 fichas={}
 for n,(x,X,z,Z) in lotes.items():
  m=a[19 if n=='Molino' else 11:,z:Z+1,x:X+1]
  firma=hashlib.sha256(m.tobytes()+json.dumps([x,X,z,Z,p]).encode()).hexdigest()
  anterior=prev.get('parcelas',{}).get(n,{})
  if anterior.get('firma')==firma:
   fichas[n]=anterior
   continue
  cnt=Counter()
  for i,v in enumerate(np.bincount(m.ravel())):
   if i and v:cnt[nombres[i]]+=int(v)
  fichas[n]=dict(firma=firma,limites=[x,X,z,Z],ocupados=sum(cnt.values()),altura_maxima_y=int(alturas[z:Z+1,x:X+1].max()),vidrios=sum(v for k,v in cnt.items() if 'glass' in k),materiales=dict(cnt.most_common()))
 out.write_text(json.dumps(dict(firma=clave,parcelas=fichas),indent=2,ensure_ascii=False),encoding='utf8')
 print(len(fichas),'parcelas')
if len(sys.argv)>1:print(json.dumps(json.loads(out.read_text(encoding='utf8'))['parcelas'][sys.argv[1]],ensure_ascii=False,indent=2))
