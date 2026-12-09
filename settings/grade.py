import csv,sys
N_A={'z_university_graduate_share':14}
def grade(main_credible,k,n):
    if not(0<=k<=n):raise ValueError('invalid k/n')
    if not main_credible or n==0:return 'no grade'
    return 'very robust' if 20*k>=19*n else 'robust' if 4*k>=3*n else 'not robust'
def run(src,out):
    r=[x for x in csv.DictReader(open(src,encoding='utf-8-sig')) if x['group']=='A']
    if len(r)!=9 or len({x['variable'] for x in r})!=9:raise SystemExit('group A does not have 9 variables')
    for x in r:
        if int(x['n_models'])!=N_A.get(x['variable'],17):raise SystemExit('denominator differs from the fixed value: '+x['variable'])
    with open(out,'x',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['variable','k','n','main_credible','grade'])
        for x in r:w.writerow([x['variable'],x['n_credible_same'],x['n_models'],x['main_credible'],grade(int(x['main_credible']),int(x['n_credible_same']),int(x['n_models']))])
def test():
    T=[((1,17,17),'very robust'),((1,16,17),'robust'),((1,13,17),'robust'),((1,12,17),'not robust'),((1,14,14),'very robust'),((1,13,14),'robust'),((1,11,14),'robust'),((1,10,14),'not robust'),((1,19,20),'very robust'),((1,15,20),'robust'),((0,17,17),'no grade'),((1,0,0),'no grade')]
    for a,e in T:assert grade(*a)==e,(a,e)
    try:grade(1,18,17);raise SystemExit('k>n was not rejected')
    except ValueError:pass
    print('%d boundary tests passed'%(len(T)+1))
if __name__=='__main__':
    if sys.argv[1:]==['test']:test()
    else:run(*sys.argv[1:3])
