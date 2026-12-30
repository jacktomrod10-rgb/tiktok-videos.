import json,os,sys
def rd(d): i=json.load(open(d+'/models.json')); r=open(d+'/models.bin','rb').read(); return {k:r[o:o+n*28] for k,(o,n) in i.items()}
A={}
for d in sys.argv[2:]: A.update(rd(d))
o=0; I={}
with open(sys.argv[1]+'/models.bin.t','wb') as f:
    for k,b in A.items(): I[k]=[o,len(b)//28]; o+=len(b); f.write(b)
json.dump(I,open(sys.argv[1]+'/models.json.t','w')); [os.replace(f'{sys.argv[1]}/models.{e}.t',f'{sys.argv[1]}/models.{e}') for e in('bin','json')]; print(len(A),'models',o>>10,'KB')
