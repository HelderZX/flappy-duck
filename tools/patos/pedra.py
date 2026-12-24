"""Pedra: estátua de jardim. Pato talhado em facetas largas sobre um pedestal, com uma lasca na nuca, a asa
esculpida em sulcos e folhas de hera soltas pela pedra."""
from patos.base import INK,h
COR={'k':INK,'0':'#3f404a','1':'#5a5c64','2':'#737679','3':'#8b8e8d','4':'#adb0ab','5':'#d5d6cf',
     'V':'#134c4c','D':'#1e6f50','G':'#33984b','L':'#5ac54f'}
ESTATUA=[ # em (8,13)
'...............kkkk..........',
'.............kk5555kk........',
'............k55555543k.......',
'...........k5555554433k......',
'............k015500433k......',
'...........k4444400433kkkkkk.',
'...........k444445543315555k.',
'...........k3444444433144443k',
'.kk.........k33333333112222k.',
'k55k.........kk33311kkkkkkk..',
'k554k.........k00000k........',
'k5544kk......k54331k.........',
'k55443k......k54331k.........',
'.k55433k....k5544331kk.......',
'.k554433kkkk5555443333kk.....',
'.k5443333444444443322222k....',
'..k443333333333333322222k....',
'..k333333333333333322222k....',
'..k333333333333333322221k....',
'...k33333333333333222211k....',
'....k222222222222222221k.....',
'.....k1111111111111111k......',
'......kk000000000000kkk......',
'.....k55555555555554433k.....',
'.....k33333333333333221k.....',
'......k444444444444332k......',
'.....k22222222222222111k.....',
'.....kkkkkkkkkkkkkkkkkkk.....']
FOLHA=['.kkkk.','kLLLGk','kLLGGk','.kLGk.','..kk..']
REBENTO=['...kkk.','..kLLGk','.kLLGGk','.kLGGk.','..kDk..']   # nasce de uma fenda no alto da cabeça
PRESAS=[(26,29),(26,36),(8,26)]   # peito, pedestal e cauda
SOLTA=(6,30)                      # pende da folha da cauda
BALANCO=[0,0,1,1,1,0,0,-1,-1,0]
ASA={ # a asa roda no ombro; cada pose traz a posição do eixo
-2:((12,4),[
'............kk...',
'.........kkk55k..',
'......kkk555544k.',
'...kkk5555444444k',
'.kk5555441114444k',
'k555111114444444k',
'.kk331111144433k.',
'...kkkk3333333k..',
'.......kkkkkkk...']),
-1:((12,4),[
'............kk...',
'......kkkkkk55k..',
'.kkkkk555555554k.',
'k555555544444444k',
'.k44111111144444k',
'..kk344444444444k',
'....kk311111433k.',
'......kkkk3333k..',
'..........kkkk...']),
1:((11,5),[
'.kkkkk..........',
'k55555kkkkkk....',
'.k4455555555kk..',
'..k34111445555k.',
'...k34441114444k',
'....k3144444444k',
'.....k311144444k',
'......kk333344k.',
'........kk333k..',
'..........kkk...']),
2:((10,8),[
'.kk............',
'k55kk..........',
'.k555kk........',
'.k34155kk......',
'..k341555kk....',
'...k3414555kk..',
'...k344144555k.',
'....k314144455k',
'.....k31444444k',
'......k3144444k',
'.......k33444k.',
'........k333k..',
'.........kkk...']),
3:((7,10),[
'.kk.........',
'k55k........',
'k355k.......',
'.k415k......',
'.k4155k.....',
'.k34155k....',
'.k344155k...',
'..k141455k..',
'..k3144155k.',
'..k33144455k',
'...k3444445k',
'...k3344444k',
'....k33444k.',
'.....k334k..',
'......kkk...']),
4:((5,11),[
'.k........',
'k5k.......',
'k55k......',
'k45k......',
'k415k.....',
'k4155k....',
'k34155k...',
'k34145k...',
'k314155k..',
'k3141455k.',
'.k314445k.',
'.k3444445k',
'.k3344445k',
'..k33444k.',
'...k344k..',
'....kkk...'])}
POSE=[-2,-1,1,2,3,4,3,2,1,-1]
DESCE=[0,0,1,1,2,2,2,1,1,0]   # a pedra não dobra: a estátua desce inteira
OMBRO=[22,22,22,22,21,20,21,22,22,22]   # ao subir, a asa recua para deixar céu até à cabeça
def peca(d,grelha,x,y,dentro=INK):
    """Carimba uma peça; o contorno que cai sobre outra cor passa ao tom `dentro`."""
    for j,l in enumerate(grelha):
        for i,c in enumerate(l):
            X,Y=x+i,y+j
            if c=='.' or not(0<=X<42 and 0<=Y<44):continue
            sobre=c=='k' and d.px[X,Y][3] and d.px[X,Y][:3]!=h(INK)
            d.put(X,Y,dentro if sobre else COR[c])
def vestir(d):
    d.im.paste((0,0,0,0),(0,0,42,44))
    y=DESCE[d.n]
    peca(d,ESTATUA,8,13+y)
    (ax,ay),asa=ASA[POSE[d.n]]
    peca(d,asa,OMBRO[d.n]-ax,31+y-ay,COR['0'])
    peca(d,FOLHA,SOLTA[0]+BALANCO[d.n],SOLTA[1]+DESCE[d.n-1],COR['V'])
    for p,q in PRESAS:peca(d,FOLHA,p,q+y,COR['V'])
    peca(d,REBENTO,22,9+y,COR['V'])
