# joins Arabic letters and flips order, for programs that draw text left to right without shaping (Blender)
F={'ا':(0xFE8D,2),'أ':(0xFE83,2),'إ':(0xFE87,2),'آ':(0xFE81,2),'ب':(0xFE8F,4),'ة':(0xFE93,2),'ت':(0xFE95,4),'ث':(0xFE99,4),'ج':(0xFE9D,4),'ح':(0xFEA1,4),'خ':(0xFEA5,4),'د':(0xFEA9,2),'ذ':(0xFEAB,2),'ر':(0xFEAD,2),'ز':(0xFEAF,2),'س':(0xFEB1,4),'ش':(0xFEB5,4),'ص':(0xFEB9,4),'ض':(0xFEBD,4),'ط':(0xFEC1,4),'ظ':(0xFEC5,4),'ع':(0xFEC9,4),'غ':(0xFECD,4),'ف':(0xFED1,4),'ق':(0xFED5,4),'ك':(0xFED9,4),'ل':(0xFEDD,4),'م':(0xFEE1,4),'ن':(0xFEE5,4),'ه':(0xFEE9,4),'و':(0xFEED,2),'ى':(0xFEEF,2),'ي':(0xFEF1,4),'ؤ':(0xFE85,2),'ئ':(0xFE89,4),'ء':(0xFE80,1)}
LA={'ا':0xFEFB,'أ':0xFEF7,'إ':0xFEF9,'آ':0xFEF5}
def shape(s):
    out=[];i=0
    while i<len(s):
        c=s[i]; pj=i>0 and s[i-1] in F and F[s[i-1]][1]==4
        if c=='ل' and i+1<len(s) and s[i+1] in LA: out.append(chr(LA[s[i+1]]+(1 if pj else 0))); i+=2; continue
        if c in F:
            b,n=F[c]; nj=n==4 and i+1<len(s) and s[i+1] in F and F[s[i+1]][1]>=2
            if n==1: k=0
            elif n==2: k=1 if pj else 0
            else: k=3 if pj and nj else 2 if nj else 1 if pj else 0
            out.append(chr(b+k))
        else: out.append(c)
        i+=1
    r=''.join(reversed(out)); import re
    return re.sub(r'[0-9:.,]+',lambda m:m.group()[::-1],r)
