"""Fundo `serra`: a serra do jogo (mesmos cinco picos da imagem antiga), com volume, ar e floresta.
Cada camada é um mapa de índices (forma), calculado uma vez, e quatro paletas (dia, tarde, noite, manhã).
A luz vem sempre de cima e da direita, como na imagem antiga e como a lua."""
import math,random
from functools import lru_cache
from PIL import Image,ImageDraw

class G:
    """grelha de índices; -1 é transparente; x dá a volta"""
    def __init__(s,w,h,v=-1): s.w,s.h=w,h; s.p=[[v]*w for _ in range(h)]
    def set(s,x,y,v):
        if 0<=y<s.h: s.p[y][x%s.w]=v
    def poli(s,pts,v):
        """polígono de arestas retas, com volta em x"""
        for o in(-s.w,0,s.w):
            q=[(int(round(x+o)),int(round(y))) for x,y in pts]
            if max(x for x,_ in q)<0 or min(x for x,_ in q)>=s.w: continue
            m=Image.new('1',(s.w,s.h));ImageDraw.Draw(m).polygon(q,fill=1);p=m.load()
            for y in range(max(0,min(b for _,b in q)),min(s.h,max(b for _,b in q)+1)):
                for x in range(s.w):
                    if p[x,y]: s.p[y][x]=v
    def img(s,pal):
        im=Image.new('RGBA',(s.w,s.h)); px=im.load(); c=[tuple(int(h[i:i+2],16) for i in(0,2,4))+(255,) for h in pal]
        for y,r in enumerate(s.p):
            for x,v in enumerate(r):
                if v>=0: px[x,y]=c[v]
        return im
def noise(W,cell,seed):
    """ruído de valor, linear por troços (dá quebras angulosas), periódico em x"""
    r=random.Random(seed);n=max(1,round(W/cell));c=W/n;t=[[r.uniform(-1,1) for _ in range(n)] for _ in range(64)]
    def f(x,z):
        u=(x%W)/c;i=int(u);fu=u-i;v=z/cell+20;j=int(v);fv=v-j;a=t[j%64];b=t[(j+1)%64]
        return (a[i%n]*(1-fu)+a[(i+1)%n]*fu)*(1-fv)+(b[i%n]*(1-fu)+b[(i+1)%n]*fu)*fv
    return f

# ---------------------------------------------------------------- montanhas
# Cada monte é desenhado à mão com poucos planos de arestas retas. Tons: 0 dobra funda, 1 sombra, 2 meia-luz, 3 luz.
# E = encosta esquerda, D = encosta direita (do cume ao sopé); as outras são os planos que vão por cima.
MONTES=[
 dict(E=[(192,164),(180,174),(168,187),(144,211),(132,223),(112,241),(88,262)],D=[(204,172),(216,182),(240,200),(252,208),(272,224),(296,244),(318,262)],
  f=[(0,[(191,165),(180,174),(168,187),(144,211),(126,229),(150,221),(164,209),(160,202),(180,188)]),
     (0,[(178,206),(186,222),(174,236),(176,262),(152,262),(158,238)]),
     (2,[(192,164),(204,172),(216,182),(240,200),(252,208),(272,224),(296,244),(318,262),(246,262),(228,247),(234,232),(206,221),(212,206),(190,193),(200,181)]),
     (3,[(192,164),(204,172),(216,182),(240,200),(252,208),(238,209),(228,201),(218,204),(214,190),(203,185)])]),
 dict(E=[(446,146),(432,159),(420,172),(408,184),(394,199),(370,224),(346,246),(330,262)],D=[(456,153),(468,166),(492,191),(504,203),(516,212),(530,226),(548,244),(566,262)],
  f=[(0,[(445,147),(432,159),(408,184),(394,199),(380,213),(410,203),(406,195),(428,181),(424,172)]),
     (0,[(428,198),(440,218),(424,234),(428,262),(396,262),(402,236)]),
     (2,[(446,146),(456,153),(468,166),(492,191),(504,203),(516,212),(530,226),(548,244),(566,262),(510,262),(484,240),(490,224),(458,214),(466,196),(444,181),(454,166)]),
     (3,[(446,146),(456,153),(468,166),(492,191),(504,203),(488,204),(478,193),(470,198),(466,180),(456,176),(458,164)])]),
 dict(E=[(66,179),(60,183),(48,193),(24,211),(0,226),(-22,243),(-46,262)],D=[(72,182),(84,192),(96,201),(108,209),(120,214),(133,224),(152,240),(176,262)],
  f=[(0,[(65,180),(48,193),(24,211),(4,224),(28,220),(22,232),(46,214),(42,207),(58,194)]),
     (2,[(66,179),(72,182),(84,192),(108,209),(120,214),(133,224),(152,240),(176,262),(126,262),(108,248),(112,237),(82,228),(88,214),(66,205),(74,194)]),
     (3,[(66,179),(72,182),(84,192),(96,201),(108,209),(120,214),(108,217),(98,210),(90,213),(86,201),(76,196)])]),
 dict(E=[(276,185),(264,196),(252,207),(236,221),(212,242),(190,262)],D=[(288,193),(300,204),(311,213),(326,227),(346,245),(364,262)],
  f=[(0,[(275,186),(264,196),(252,207),(240,218),(260,212),(252,228),(270,208),(266,201)]),
     (2,[(276,185),(288,193),(300,204),(311,213),(326,227),(346,245),(364,262),(308,262),(310,246),(284,236),(292,221),(274,211),(283,199)]),
     (3,[(276,185),(288,193),(300,204),(311,213),(300,214),(293,206),(286,208),(285,196)])]),
 dict(E=[(372,187),(360,198),(348,209),(330,225),(310,243),(290,262)],D=[(384,197),(394,206),(412,222),(434,241),(456,262)],
  f=[(0,[(371,188),(360,198),(348,209),(332,223),(352,216),(348,208),(364,199)]),
     (0,[(362,212),(368,226),(354,240),(356,262),(334,262),(342,240)]),
     (2,[(372,187),(384,197),(394,206),(412,222),(434,241),(456,262),(398,262),(384,246),(390,232),(370,222),(378,209),(366,202)]),
     (3,[(372,187),(384,197),(394,206),(403,214),(391,212),(384,205),(378,207),(376,197)])])]
@lru_cache(None)
def f_serra():
    W,H,Y=529,150,142;g=G(W,H);m=lambda p:[(x,y-Y) for x,y in p]
    for M in MONTES:
        g.poli(m(M['E'][::-1]+M['D'])+[(M['D'][-1][0],H),(M['E'][-1][0],H)],1)
        for t,p in M['f']: g.poli(m(p),t)
    for x in range(W):
        for y in range(262-Y,H): g.set(x,y,1)
    return g,Y
def serrania(W,H,Y,pts,cumes,tons):
    """serra ao longe: o recorte e, em cada cume, um plano de luz com a orla em ziguezague"""
    g=G(W,H);fim=pts+[(pts[0][0]+W,pts[0][1])];g.poli([(x,y-Y) for x,y in fim]+[(W,H),(0,H)],tons[0])
    volta=[(x+o,y) for o in(0,W) for x,y in pts]
    for c,(cx,k) in enumerate(cumes):
        i=[x for x,_ in volta].index(cx);R=[volta[i]]
        while volta[i+1][1]>volta[i][1]: i+=1;R.append(volta[i])
        (px,py),(vx,vy)=R[0],R[-1];w=vx-px;d=vy-py
        q=lambda a,b:(px+a*w,py+b*d-Y)
        r=[(x,y-Y) for x,y in R]
        g.poli(r+[q(.9,2.4),q(.6,2.3),q(.72,1.6),q(.28,1.35+k),q(.42,.9),q(-.02,.7-k),q(.12,.35)],tons[1])
        if len(tons)>2: g.poli(r[:-1]+[q(.72,1.05),q(.5,.75+k),q(.36,.85),q(.26,.4)],tons[2])
    return g,Y
@lru_cache(None)
def f_meia():
    pts=[(0,214),(26,200),(44,190),(60,199),(88,207),(112,196),(136,181),(150,190),(176,202),(206,208),(232,194),(250,187),(270,198),(304,206),(330,192),(352,178),(368,188),(388,195),(420,206),(446,197),(464,188),(486,199),(520,205),(546,196),(562,204)]
    return serrania(580,100,168,pts,((44,.1),(136,-.05),(250,.15),(352,0),(464,.12),(546,.05)),(0,1,2))
@lru_cache(None)
def f_longe():
    pts=[(0,208),(30,198),(58,186),(74,194),(100,203),(126,196),(148,190),(176,202),(208,196),(236,182),(252,190),(280,200),(310,194),(330,188),(352,198),(384,204),(408,192),(424,196),(444,205)]
    return serrania(460,80,164,pts,((58,0),(148,.12),(236,.05),(330,-.05),(408,.1)),(0,1))

# ---------------------------------------------------------------- nuvens
def nuvem(g,puffs,base,tons=(0,1,2,3),enc=(0,.17,.36,.58),saia=True):
    """as nuvens do jogo são arcos dentro de arcos. Mantém-se isso, com os arcos de dentro descidos para a
    esquerda: a orla de luz fica larga em cima e à direita, e estreita do lado da sombra"""
    n=len(tons)
    for i in range(n):
        tom=tons[n-1-i];e=enc[i]
        for px,py,r in puffs:
            R=r*(1-e);cx=px-r*e*.6;cy=py+r*e*.85
            for y in range(int(cy-R)-1,base):
                if not saia and y+.5>=cy+R: break
                w=R if saia and y+.5>cy else math.sqrt(max(0,R*R-(y+.5-cy)**2))
                for x in range(int(cx-w+.5),int(cx+w+.5)): g.set(x,y,tom)
@lru_cache(None)
def f_nuvens():
    W,H,Y=600,110,146;g=G(W,H);b=H
    # (x,y,r) em coordenadas do ecrã; de trás para a frente
    N=[[(64,176,21),(90,184,16),(44,190,13)],[(22,206,13),(40,200,16),(110,199,16),(130,208,13),(76,204,22)],
       [(226,196,17),(246,203,13)],[(204,210,13),(264,214,11),(234,212,18)],
       [(342,170,22),(367,181,18),(320,188,15)],[(300,205,14),(394,200,15),(413,211,12),(324,204,16),(354,200,24)],
       [(500,190,18),(525,192,15)],[(480,209,14),(537,208,14),(508,208,18),(554,220,9)]]
    for x in range(W):                      # banco baixo e corrido que junta tudo
        h=228+3*math.sin(x*2*math.pi/W*5)
        for y in range(int(h),256): g.set(x,y-Y,0)
    for i,n in enumerate(N): nuvem(g,[(x,y-Y,r) for x,y,r in n],b,(0,0,1,2) if i%2 else (0,1,2,3),saia=i%2)
    return g,Y

# ---------------------------------------------------------------- pinheiros
def pinheiro(h,larg,n,seed,topo=.03,inclina=0,tronco=.09,curva=.9,luz=3):
    """devolve {(x,y):tom} com o pé em (0,0). Tons: 0 sombra, 1 corpo, 2 luz.
    Silhueta cheia como a dos pinheiros do jogo: andares curtos e caídos, com cada lado ao seu ritmo.
    Por dentro só três ou quatro toques de luz à direita."""
    r=random.Random(seed);P={}
    lean=lambda y:int(round(inclina*(-y/h)**2))
    P[(lean(-h),-h-1)]=1
    for y in range(-int(h*.5),1):
        w=1 if h>36 else 0
        for x in range(-w,w+1): P[(x+lean(y),y)]=1
    fim=-int(h*tronco);H=h+fim
    for s in(-1,1):
        ys=[0]
        while ys[-1]<H: ys.append(ys[-1]+max(3,H/n*(.62+.7*ys[-1]/H)*r.uniform(.8,1.25)))
        ys[-1]=H
        if ys[-1]-ys[-2]<3: ys.pop(-2)
        k=len(ys)-1;acesos=set(range(2,k)) if luz>=k else set(r.sample(range(1,k),min(luz,k-1)))
        for i in range(k):
            y0,y1=ys[i],ys[i+1];alt=y1-y0;L=larg/2
            fora=max(1,L*(topo+(1-topo)*(y1/H)**curva)*r.uniform(.86,1.08))
            dentro=fora*r.uniform(.5,.64) if i else 0
            for y in range(int(y0),int(y1)):
                t=(y-y0+1)/alt;w=int(round(dentro+(fora-dentro)*t**.9))
                Y=y-h
                for d in range(w+1):
                    v=1
                    if s>0 and i in acesos and t<.95 and w-max(2,w*.42)<=d<w-0 and y>=y0+1 and (y-y0)<max(2,h/22)+(d-w*.5)*.3: v=2
                    P[(s*d+lean(Y),Y)]=v
            # ponta do ramo: descai um ou dois pixels abaixo do andar
            p=max(1,int(fora*(.3 if i<k-1 else .6))) if h>30 else 1
            for d in range(p if i else 0):
                P[(s*(int(round(fora))-d)+lean(y1-h),int(y1)-h)]=1
    return P
def por(g,P,x,y,mapa):
    for (a,b),t in P.items(): g.set(x+a,y+b,mapa[t])
def colina(W,pts):
    """linha de cume suave por pontos, periódica (interpolação cosseno)"""
    p=pts+[(pts[0][0]+W,pts[0][1])];o=[0]*W
    for (a,ya),(b,yb) in zip(p,p[1:]):
        for x in range(a,b):
            t=(1-math.cos(math.pi*(x-a)/(b-a)))/2;o[x%W]=ya+(yb-ya)*t
    return o
@lru_cache(None)
def f_mata():
    """encosta de copas em três filas, da mais clara (longe) para a mais escura: só recorte, sem miolo"""
    W,H,Y=500,84,228;g=G(W,H);r=random.Random(5)
    c=colina(W,[(0,256),(60,262),(118,268),(170,258),(236,260),(300,266),(372,254),(440,250)])
    for fila,(p,sep,dy) in enumerate(((9,(5,6,8,10),1),(12,(8,10,13,16),12),(16,(12,15,19,24),27))):
        d2=noise(W,42,fila+50);alt=noise(W,30,fila+80);t=2-fila;pe=[c[x]+dy+4*d2(x,0) for x in range(W)]
        for x in range(W):
            for y in range(int(pe[x]),Y+H): g.set(x,y-Y,t)
        x=r.randrange(6);fim=x+W-6
        while x<fim:
            v=alt(x,0)                          # troços altos, troços baixos e falhas
            if v<-.45: x+=r.randint(7,13);continue
            h=max(5,int(p*(1+.45*v)*r.choice((.6,.8,.95,1.1,1.35))))
            por(g,copa(h,h*r.uniform(.72,.95),r.randrange(9)),x,int(pe[x%W])+2-Y,(t,))
            x+=r.choice(sep)
    return g,Y
def copa(h,l,seed):
    """pinheirinho de recorte: bico fino e dois ou três andares, cada um a abrir mais do que o anterior"""
    r=random.Random(seed);P={};n=2 if h<11 else 3 if h<16 else 4
    for j in range(h+4):
        k=min(j,h-1)*n/h;i=int(k);v=k-i
        w=l/2*(i*.72+v*1.05+.12)/(n*.72+.3)
        e=int(w+r.uniform(.2,.7));d=int(w+r.uniform(.2,.7))
        for x in range(-e,d+1): P[(x,j-h)]=0
    return P
def chao_moita(g,Y,c,seed,v,topo=None,amp=3):
    """orla de moitas: arcos de tamanhos diferentes encostados uns aos outros"""
    r=random.Random(seed);W=g.w;x=0;b=[0]*W
    while x<W:
        w=r.choice((5,7,8,10,12,14));w=min(w,W-x) if W-x<w+5 else w;h=r.uniform(.4,1)*min(amp,w*.4)
        for i in range(w): b[(x+i)%W]=h*math.sqrt(max(0,1-((i+.5-w/2)/(w/2))**2))
        x+=w
    for x in range(W):
        t=int(round(c[x]-b[x]))
        for y in range(t,Y+g.h): g.set(x,y-Y,v)
        if topo is not None:
            g.set(x,t-Y,topo)
            if b[x]>1.6: g.set(x,t+1-Y,topo)
@lru_cache(None)
def f_meio():
    W,H,Y=620,120,226;g=G(W,H)
    c=colina(W,[(0,274),(50,282),(96,290),(150,280),(205,276),(262,288),(330,292),(392,280),(450,272),(520,276),(580,286)])
    A=[(38,26,7,1,{}),(31,19,6,2,{}),(46,28,8,3,{}),(24,19,5,4,{}),(42,23,8,5,dict(inclina=3)),(34,26,6,6,dict(curva=.75)),(18,14,4,7,{})]
    T=[pinheiro(h,l,n,s,**k) for h,l,n,s,k in A]
    for x,i in((22,0),(47,6),(78,1),(118,2),(140,3),(196,4),(214,1),(268,6),(292,5),(338,0),(352,6),(410,2),(436,1),(470,3),(505,4),(560,5),(578,3)):
        por(g,T[i],x,int(c[x])+2+round(A[i][0]*.09)-Y,(0,1,2))
    chao_moita(g,Y,c,8,1)
    r=random.Random(9)
    for x in range(6,W,23):
        if r.random()<.7: moita(g,Y,x+r.randint(-7,7),int(c[x])+4,r.choice((5,6,8)),x,(1,1,1))
    chao_moita(g,Y,[v+4 for v in c],8,1)
    return g,Y
@lru_cache(None)
def f_perto():
    W,H,Y=560,140,232;g=G(W,H)
    c=colina(W,[(0,316),(48,306),(92,304),(140,314),(200,318),(250,312),(300,322),(350,312),(400,304),(450,312),(510,320)])
    A=[(66,44,9,11,{}),(58,32,9,12,{}),(68,38,10,13,dict(curva=1.1)),(40,31,6,14,{}),(60,38,8,15,dict(inclina=4)),(26,21,5,16,{}),(50,40,7,17,dict(curva=.75))]
    T=[pinheiro(h,l,n,s,**k) for h,l,n,s,k in A]
    for x,i in((62,0),(118,5),(155,1),(208,4),(262,3),(312,2),(352,5),(395,6),(446,0),(500,1),(540,3)):
        por(g,T[i],x,int(c[x])+2+round(A[i][0]*.09)-Y,(0,1,2))
    chao_moita(g,Y,c,18,1,None,3)
    r=random.Random(19)
    for x in (18,92,136,182,236,286,330,378,424,476,522): moita(g,Y,x,int(c[x])+7,r.choice((7,9,11)),x,(0,1,2 if x%3==0 else 1))
    chao_moita(g,Y,[v+6 for v in c],18,1,None,3)
    return g,Y
def moita(g,Y,x,y,r,seed,t):
    """arbusto redondo de várias bolas numa só massa"""
    q=random.Random(seed);n=q.choice((2,3,3,4));C=set()
    B=[(x+(i-(n-1)/2)*r*.8+q.uniform(-2,2),y-r*q.uniform(.1,.35)-(r*.4 if 0<i<n-1 else 0),r*q.uniform(.5,.8)) for i in range(n)]
    for a,b,R in B:
        for yy in range(int(b-R)-1,int(y)+4):
            for xx in range(int(a-R)-1,int(a+R)+2):
                dx=xx+.5-a;dy=yy+.5-b
                if dx*dx+dy*dy<=R*R or (dy>0 and abs(dx)<R*.9): C.add((xx,yy))
    for a,b in C: g.set(a,b-Y,t[1])
def feto(g,Y,x,y,h,seed,t):
    """feto: frondes em arco, cheias, a afinar para a ponta e dentadas dos dois lados"""
    q=random.Random(seed)
    A=[-1.15,1.1,-.62,.6,-.2,.25];A.pop(q.randrange(6));vento=q.uniform(-.3,.3)
    for a in A:
        a+=vento+q.uniform(-.12,.12);n=int(h*q.uniform(.85,1.1)*(1 if abs(a)<.9 else .85));px,py=x,y;s=1 if a>0 else -1;V=[]
        for i in range(n):
            u=i/n;b=a+s*1.05*u*u;px+=math.sin(b);py-=math.cos(b)
            l=(1-u)**.8*h*.15*min(1,u*3.5+.1)
            if i%3==2: l*=.45
            nx,ny=math.cos(b),math.sin(b)
            for k in range(-int(l*2+1),int(l*2+2)):
                d=k/2
                if abs(d)<=l: V.append((int(round(px+nx*d-math.sin(b)*abs(d)*.5)),int(round(py+ny*d+math.cos(b)*abs(d)*.5)),t[0] if d*s>.6 else t[1]))
            V.append((int(round(px)),int(round(py)),t[2] if s>0 else t[1]))
        for X,yy,c in V: g.set(X,yy-Y,c)
PEDRAS=[  # contorno, sombra, topo (o pé fica em y=0): seixos deitados, sombra só em baixo e à esquerda
 ([(-15,1),(-15,-4),(-12,-9),(-6,-12),(2,-13),(9,-10),(14,-5),(15,1)],[(-15,1),(-15,-4),(-12,-9),(-10,-4),(-3,-1),(6,1)],[(-9,-10),(-6,-12),(2,-13),(9,-10),(5,-8),(-3,-8)]),
 ([(-16,1),(-15,-4),(-9,-8),(0,-9),(9,-7),(15,-3),(16,1)],[(-16,1),(-15,-4),(-11,-7),(-9,-3),(-1,-1),(7,1)],[(-8,-8),(0,-9),(9,-7),(4,-5),(-4,-6)]),
 ([(-7,1),(-7,-3),(-4,-6),(1,-7),(5,-5),(7,1)],[(-7,1),(-7,-3),(-5,-5),(-4,-2),(1,1)],[(-3,-6),(1,-7),(5,-5),(1,-4)]),
 ([(-11,1),(-11,-6),(-7,-11),(-1,-13),(5,-10),(10,-4),(11,1)],[(-11,1),(-11,-6),(-8,-10),(-7,-4),(-1,-1),(4,1)],[(-5,-12),(-1,-13),(5,-10),(1,-8),(-4,-9)])]
def pedra(g,Y,x,y,i,t):
    """pedra de faces; o pé desaparece em erva, para não acabar numa linha a direito"""
    for p,v in zip(PEDRAS[i],(t[1],t[0],t[2])): g.poli([(x+a,y+b-Y) for a,b in p],v)
    q=random.Random(i);e=[a for a,_ in PEDRAS[i][0]];xx=min(e)
    while xx<=max(e):
        w=q.randint(2,4);h=q.randint(0,2)
        for k in range(w):
            for j in range(h+1): g.set(x+xx+k,y+1-j-Y,2)
        xx+=w
def cepo(g,Y,x,y,w,h,t):
    """tronco cortado, com os anéis do jogo, em tons de chão"""
    for yy in range(h+1):
        m=w/2+max(0,yy-h+4)*.9
        for xx in range(-int(m),int(m)+1): g.set(x+xx,y-h+yy-Y,t[0] if xx<w*.12 or (xx*3+yy//4)%7==0 else t[1])
    e=w*.2
    for yy in range(-int(e)-1,int(e)+2):
        for xx in range(-w//2,w//2+1):
            d=(xx/(w/2+.4))**2+(yy/(e+.4))**2
            if d<=1: g.set(x+xx,y-h+yy-Y,t[1] if d>.78 or .16<d<.38 else t[2])
NINHO=(".........eee.........",".......eeeeee........","......eeeeeeef.......","......eeeeeeff.......","......eeeeeeff.......",".h.n..eeeeefff..n..h.","..nhnnnnfffnnnnhnnn..","N.nnhhnnnnnhhnnnhnn.N",".Nnnnnhhnnnnnnhhnnn..","...NnhnnnhhnnnnnNN...","....NNnnnnnhhnNN.....","......NNNNNNNN.......")
CORVO=("....kkk..........","...kkkkk.........","..bkokkkg........","bbbkkkkkg........","....kkkkkg.......","....kkkkkkgg.....","....kkgkkkkkgg...","....kkkggkkkkkg..",".....kkkkggkkkkk.","......kkkkkk.kkkk",".......k.k.....kk","......bb.bb......")
def desenho(g,Y,x,y,linhas,m):
    for j,l in enumerate(linhas):
        for i,ch in enumerate(l):
            if ch!='.': g.set(x+i-len(l)//2,y-len(linhas)+1+j-Y,m[ch])
@lru_cache(None)
def f_chao():
    W,H,Y=640,162,318;g=G(W,H);r=random.Random(77)
    c1=colina(W,[(0,338),(80,332),(150,341),(230,345),(310,336),(390,331),(470,340),(560,345)])
    c2=colina(W,[(0,378),(70,384),(140,376),(220,370),(300,379),(380,385),(460,375),(550,369)])
    c3=colina(W,[(0,418),(110,410),(220,420),(330,411),(450,421),(550,412)])
    for x in (8,30,78,118,140,196,226,284,312,334,388,430,452,506,548,570,612): moita(g,Y,x,int(c1[x])+4,r.choice((9,12,15)),x,(1,2,3 if x in(30,118,226,312,388,548,612) else 2))
    chao_moita(g,Y,[v+3 for v in c1],31,2,None,3)
    pedra(g,Y,166,362,0,(1,3,4));pedra(g,Y,188,364,2,(1,3,4));pedra(g,Y,398,357,1,(1,3,4));pedra(g,Y,590,358,3,(1,3,4))
    cepo(g,Y,88,363,17,13,(1,3,4))
    cepo(g,Y,300,367,15,12,(1,3,3));desenho(g,Y,300,357,NINHO,dict(e=5,f=6,n=4,h=6,N=1))
    cepo(g,Y,480,358,17,13,(1,3,4));desenho(g,Y,481,346,CORVO,dict(k=0,g=3,b=6,o=5))
    for i,(x,h) in enumerate(((20,20),(126,16),(262,19),(424,17),(526,18))): feto(g,Y,x,int(c1[x])+20+i%3*2,h,i,(3,3,4))
    # primeiro plano
    for x in range(0,W,40): moita(g,Y,x+r.randint(-6,6),int(c2[x])+5,r.choice((9,11,14)),x+900,(1,1,1))
    chao_moita(g,Y,[v+4 for v in c2],32,1,None,4)
    for i,x in enumerate((44,188,364,498,566)): feto(g,Y,x,int(c2[x])+16,r.choice((22,26,30)),40+i,(2,2,3))
    for x in range(0,W,40): moita(g,Y,x+r.randint(-6,6),int(c3[x])+6,r.choice((10,13,17)),x+1900,(0,0,0))
    chao_moita(g,Y,[v+5 for v in c3],33,0,None,4)
    for i,x in enumerate((96,232,300,430,604)): feto(g,Y,x,int(c3[x])+18,r.choice((24,28,32)),70+i,(1,1,2))
    return g,Y

# ---------------------------------------------------------------- cor
PAL=dict(
 ceu=[["0067a6","006fb0","007abb","0f88c6","2f9dd2"],["4a306e","784868","a65f62","cf785b","eba063"],
      ["080e26","0f1c3a","162d51","1d3c63","2b4f78"],["5c74b2","8888b2","b09fb2","d2b3b3","ecccba"]],
 nuvens=[["2a93cb","49a8d7","6dbde2","95d3ec"],["e08c62","f0a56c","fbbd80","ffd79e"],["2a4775","36568a","46699d","5f83b3"],["e2b6b2","efcac0","f9dcd0","fff0e2"]],
 longe=[["2580b0","3a96c0"],["a5606a","be756e"],["1c3f68","275077"],["a392ac","b8a5b3"]],
 meia=[["1a6a86","237d92","318c99"],["6f4b64","82596a","95696d"],["12375c","194768","225571"],["6d7c98","8090a2","929fac"]],
 serra=[["155049","195e4f","1e6f50","277b52"],["2c3649","34424f","445254","596257"],["0a2c49","0c3750","104559","195664"],["28505b","2e5b61","376b67","467a6e"]],
 mata=[["13454b","174f51","1b5a57"],["2c2e49","32354d","3b3f51"],["09294a","0b3050","0f3b56"],["284659","2d5160","345f67"]],
 meio=[["0f3745","113f49","184749"],["252744","2b2d4b","3b3754"],["07203f","09274a","11325a"],["213852","263f5a","314a66"]],
 perto=[["0a2838","0c2e44","113f49","184749"],["1f1c38","262348","2b2d4b","3b3754"],["061739","071f48","09274a","11325a"],["1d2946","213357","263f5a","314a66"]],
 chao=[["08202c","0a2838","0e3646","1d5050","2f6a64","8fae9e","6f9488"],["19172f","1f1c38","2a264b","3f3b58","5c506c","ae9095","8f7688"],["040f2e","061739","0a234e","143a62","235278","7088ad","54709a"],["18233e","1d2946","293a5a","3a5470","527080","adb8b8","8698a4"]])
def _estrelas():
    r=random.Random(23);o=[]
    while len(o)<118:
        x=r.randrange(640);y=int(-64+262*r.random()**1.15)
        if (x-120)**2+(y-22)**2>20**2 and all((x-a)**2+(y-b)**2>81 for a,b in o): o.append((x,y))
    return o
ESTRELAS=_estrelas()
def degraus(p,n):
    c=[[int(h[i:i+2],16) for i in(0,2,4)] for h in p];o=[]
    for k in range(n):
        u=k*(len(c)-1)/(n-1);i=min(int(u),len(c)-2);o.append('%02x%02x%02x'%tuple(round(a+(b-a)*(u-i)) for a,b in zip(c[i],c[i+1])))
    return o
def ceu(sky):
    W,Y,H=640,-66,292;g=G(W,H)
    for y in range(H):                            # faixas de 12 pixels, como as da tarde antiga
        i=max(0,min(16,(y+Y)//12))
        for x in range(W): g.set(x,y,i)
    im=g.img(degraus(PAL['ceu'][sky],17))
    if sky==2:
        p=im.load()
        for k,(x,y) in enumerate(ESTRELAS): p[x,y-Y]=((220,230,245,255),(122,146,184,255),(74,98,142,255))[k%3]
        cx,cy=120,22
        for y in range(-13,14):
            for x in range(-13,14):
                if x*x+y*y<=12.6**2:
                    p[cx+x,cy+y-Y]=(240,234,214,255) if (x+4)**2+(y+3)**2<=13.4**2 else (196,208,224,255)
        for a,b,r in((-4,-3,3.4),(4,-6,1.6),(5,4,2.6),(-3,6,1.6)):
            for y in range(-4,5):
                for x in range(-4,5):
                    if x*x+y*y<=r*r: p[cx+a+x,cy+b+y-Y]=(196,208,224,255)
    return im
def layers(sky):
    o=[dict(name='ceu',im=ceu(sky),y=-66,speed=0)]
    for n,f,s,d in(('nuvens',f_nuvens,.06,.03),('longe',f_longe,.14,0),('meia',f_meia,.26,0),('serra',f_serra,.45,0),('mata',f_mata,.65,0),('meio',f_meio,.85,0),('perto',f_perto,1.1,0),('chao',f_chao,1.4,0)):
        g,y=f();l=dict(name=n,im=g.img(PAL[n][sky]),y=y,speed=s)
        if d: l['drift']=d
        o.append(l)
    return o
