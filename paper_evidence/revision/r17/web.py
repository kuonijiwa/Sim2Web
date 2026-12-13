from bench import *
def trial(k,mode,i):
    dest=OUT/"web"/f"{k}_{mode}_{i}"
    run(dest,["node",OUT/"network.mjs",TEMP,k,mode,str(i),dest])
if __name__=="__main__":
    if sys.argv[1]=="before":
        trial("A","before",1)
    else:
        for engine in ("Chrome","Edge","Firefox"):
            trial("A",engine,1)
        for i in range(1,4):
            for mode in ["r16LAN","LAN","r164G","baseline","jitter","interrupt"]:
                for k in "AC":
                    trial(k,mode,i)
