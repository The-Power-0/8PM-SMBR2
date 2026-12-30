from pathlib import Path
import struct, random
P=Path(__file__).parent
from build import patched_word_image
raw=patched_word_image()
base,end=0x23570cc,0x235715c
def sx(v,n):return v-(1<<n) if v&(1<<(n-1)) else v
def execute(slot,rows,native,active=True,rawvalid=True,eventvalid=True):
    mem=bytearray(0x4000);r=[0]*32
    r[19],r[20],r[29]=0x1000,0x1100,0x800
    def put(a,v,n):mem[a:a+n]=v.to_bytes(n,'little')
    def get(a,n):return int.from_bytes(mem[a:a+n],'little')
    put(0x1010,slot&0xffffffff,4);put(0x1138,int(active),1)
    put(0x1118,0x2000 if rawvalid else 0,8);put(0x1120,0x3000 if eventvalid else 0,8)
    put(0x2018,len(rows),4);put(0x3018,len(native),4)
    for i,(h,t,l) in enumerate(rows):
        for off,bits in [(0x38,h),(0x40,t),(0x48,l)]:put(0x2000+0x50*i+off,bits,8)
    for i,bits in enumerate(native):put(0x3020+0x10*i,bits,8)
    pc=base;c=False
    for _ in range(60):
        if pc==end:return get(r[29]-0x18,8)
        assert base<=pc<end
        w=struct.unpack_from('<I',raw,pc)[0];a=pc;pc+=4
        d,n,m=w&31,(w>>5)&31,(w>>16)&31
        if w&0xfc000000==0x14000000:pc=a+4*sx(w&0x3ffffff,26)
        elif w&0x7e000000==0x34000000:
            if not (r[d] if w>>31 else r[d]&0xffffffff):pc=a+4*sx((w>>5)&0x7ffff,19)
        elif w&0xff000010==0x54000000:
            assert w&15==2
            if c:pc=a+4*sx((w>>5)&0x7ffff,19)
        elif w&0xffc00000 in (0x39400000,0xb9400000,0xf9400000):
            s={0x39400000:1,0xb9400000:4,0xf9400000:8}[w&0xffc00000]
            r[d]=get(r[n]+((w>>10)&0xfff)*s,s)
        elif w==0x6b09003f:c=(r[1]&0xffffffff)>=(r[9]&0xffffffff)
        elif w&0xffe00000==0x52800000:r[d]=(w>>5)&0xffff
        elif w==0x9baa2028:r[8]+=r[1]*r[10]
        elif w&0xff800000==0x53000000:
            lo=(w>>16)&31;hi=(w>>10)&31
            r[d]=(r[n]>>lo)&((1<<(hi-lo+1))-1)
        elif w&0xff800000==0x33000000:
            l=(-((w>>16)&31))&31;width=((w>>10)&31)+1;mask=((1<<width)-1)<<l
            r[d]=(r[d]&~mask)|((r[n]<<l)&mask)
        elif w&0xff000000==0x91000000:r[d]=r[n]+((w>>10)&0xfff)
        elif w==0x8b215108:r[8]+=r[1]<<4
        elif w==0x12196108:r[8]&=0xffffff80
        elif w==0x2a08016b:r[11]=(r[11]|r[8])&0xffffffff
        elif w==0xf81e83ab:put(r[29]-0x18,r[11],8)
        else:raise AssertionError(hex(w))
    raise AssertionError('no exit')
def wanted(h,t,l,n):
    return ((t&1)*0x41)|((h&1)<<1)|((t&8)>>1)|((t&4)<<1)|((t&2)<<3)|((l&2)<<4)|(n&0xffffff80)
rng=random.Random(2027);cases=0
for p in range(8):
    for before in range(16):
        for after in range(16):
            rows=[(rng.randrange(16),rng.randrange(16),rng.randrange(16)) for _ in range(8)]
            rows[p]=(after,after&~before,before&~after)
            native=[rng.getrandbits(32) for _ in range(8)]
            for q in range(8):
                assert execute(q,rows,native)==wanted(*rows[q],native[q]);cases+=1
            # In absence of native events, battle buttons still work.
            assert execute(p,rows,native,eventvalid=False)==wanted(*rows[p],0);cases+=1
            assert execute(p,rows,native,active=False)==0;cases+=1
            assert execute(p,rows,native,rawvalid=False)==0;cases+=1
for n in range(9):
    rows=[(15,15,15)]*n
    for q in range(-1,10):
        assert execute(q,rows,[0]*n)==(127 if 0<=q<n else 0);cases+=1
print('Battle bridge machine-code simulation:',cases,'cases passed')
