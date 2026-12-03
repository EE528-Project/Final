# brute force: start sets C in [0,N); each page j in [L+W0, N) answered by largest start <= j-L (best choice for reads);
# alive(j) = runs started in [c(j), j]; extra(j) = j - c(j) + 1 (data pages back to start) ; bound: extra >= L + ceil(L/(m-1))
import itertools, math
N=18
for L in range(1,6):
    for m in range(2,5):
        best=None
        for bits in itertools.product([0,1], repeat=N-1):
            C=[0]+[i+1 for i,b in enumerate(bits) if b]
            ok=True; worst=0
            for j in range(L, N):
                cs=[c for c in C if c<=j-L]
                c=max(cs)
                alive=sum(1 for x in C if c<=x<=j)
                if alive>m: ok=False; break
                worst=max(worst, j-c+1)
            if ok and (best is None or worst<best): best=worst
        pred=L+math.ceil(L/(m-1))
        print(L,m,"min extra data pages",best,"bound",pred, "OK" if best==pred else "MISMATCH")
