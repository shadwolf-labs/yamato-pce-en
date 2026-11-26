import sys
def show(d,o,n=200):
    b=d[o:o+n]; out='';i=0
    while i<len(b):
        c=b[i]
        if (0x81<=c<=0x9f or 0xe0<=c<=0xea) and i+1<len(b):
            try: out+=b[i:i+2].decode('cp932'); i+=2; continue
            except: pass
        out+='[%02X]'%c; i+=1
    return out
