from motor import *
def validar(m,puntos):
 a=m.A;aire=np.array([k in ('air','grass','poppy','dandelion','cornflower','azure_bluet','pink_tulip','fern','oxeye_daisy','allium','orange_tulip') for k in m.P])[a]
 pie=np.array([not any(s in k for s in ['leaves','fence','lantern','water','chain','wheat','trapdoor','glass','wall','lily_pad']) for k in m.P])[a]&~aire
 ok=aire&np.roll(aire,-1,0)&np.roll(pie,1,0)
 inicio=puntos['Puerta oeste'];q=deque([inicio]);dist={inicio:0}
 while q:
    x,y,z=q.popleft()
    for i,j in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
        if 0<=i<a.shape[2] and 0<=j<a.shape[1]:
            for k in [y,y+1,y-1]:
                if (i,k,j) not in dist and ok[k,j,i] and (k<=y or aire[y+2,z,x]) and (k>=y or aire[y+1,j,i]):
                    q.append((i,k,j));dist[i,k,j]=1+dist[x,y,z]
 return dist
