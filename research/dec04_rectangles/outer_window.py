def correlations(T):
    weights=[i*(T+1-i)*((T+1)**2+i*(T+1-i)) for i in range(1,T+1)]
    values=[sum(a*b for a,b in zip(weights,weights[d:])) for d in range(10)]
    diffs=[]
    while values:
        diffs.append(values[0])
        values=[b-a for a,b in zip(values,values[1:])]
    result=[]
    for _ in range(T):
        result.append(diffs[0])
        for j in range(9):diffs[j]+=diffs[j+1]
    assert all(a>b>0 for a,b in zip(result,result[1:]))
    return result
