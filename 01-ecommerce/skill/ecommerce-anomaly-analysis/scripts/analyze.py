import csv,json,sys,subprocess,hashlib
from pathlib import Path
from datetime import datetime
from collections import defaultdict,Counter

def day(s):
    try:return datetime.strptime(s.replace('/','-'),'%Y-%m-%d').date().isoformat()
    except ValueError:raise ValueError('日期应为 YYYY-MM-DD')
def analyze(file,a,b):
    a,b=day(a),day(b)
    if a>=b:raise ValueError('基期须早于当期')
    seen=set()
    counts=Counter()
    users=defaultdict(set)
    cats=set()
    with open(file,encoding='utf-8-sig',newline='') as f:
        rows=csv.DictReader(f)
        if not rows.fieldnames:raise ValueError('空文件')
        fields=['date','user_id','category_id','behavior_type']
        missing=set(fields)-set(rows.fieldnames)
        if missing:raise ValueError('缺字段 '+','.join(sorted(missing)))
        for n,r in enumerate(rows,2):
            d,u,c,t=[(r[k] or '').strip() for k in fields]
            if not u or not c.isdigit() or t not in ('pv','cart','fav','buy'):raise ValueError('检查用户、数字品类或行为，第%d行'%n)
            d=day(d);seen.add(d)
            if d not in (a,b):continue
            cats.add(c)
            for k in (c,'全站'):
                counts[d,k]+=int(t=='buy')
                users[d,k,t].add(u)
    if not seen:raise ValueError('空数据')
    if not {a,b}<=seen:raise ValueError('缺少所选日期，可用 '+', '.join(sorted(seen)))
    net=counts[b,'全站']-counts[a,'全站']
    def stats(k):
        x,y=counts[a,k],counts[b,k]
        p,h,q=[[len(users[d,k,t]) for d in (a,b)] for t in ('pv','cart','buy')]
        return dict(category=k,base=x,current=y,delta=y-x,share=(y-x)/net if net else None,pv=p,cart=h,buyers=q,ratio=[v/w if w else None for v,w in zip(q,p)])
    total=stats('全站')
    detail=sorted(map(stats,sorted(cats)),key=lambda r:r['share'] if net else abs(r['delta']),reverse=True)
    assert sum(r['delta'] for r in detail)==net
    top=[r for r in detail if (r['share'] or 0)>0][:3]
    return dict(dates=[a,b],total=total,rate=net/total['base'] if total['base'] else None,top=[r['category'] for r in top],combined=sum(r['share'] for r in top) if net else None,detail=detail,sha256=hashlib.sha256(Path(file).read_bytes()).hexdigest())
def pct(x):return '不适用' if x is None else format(x,'.2%')
def pair(v):return ' → '.join(map(str,v))
def report(z):
    t=z['total']
    lines=['# 购买行为复盘 · '+' 至 '.join(z['dates']),"购买行为 {base} → {current} 次（{delta:+d}），变化率 ".format(**t)+pct(z['rate'])+'。浏览人数 '+pair(t['pv'])+'，购买人数 '+pair(t['buyers'])+'。',('同向重点品类 '+ '、'.join(z['top'])+' 合计贡献 '+pct(z['combined'])+'。') if z['top'] else '总量持平，按变化绝对值排序，不计算净贡献。']
    table=['|品类|购买次数|净变化|净贡献|浏览人数|加购人数|购买人数|购览比|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in z['detail']:
        table.append('|{}|{} → {}|{:+d}|{}|{}|{}|{}|{}|'.format(r['category'],r['base'],r['current'],r['delta'],pct(r['share']),pair(r['pv']),pair(r['cart']),pair(r['buyers']),pair(map(pct,r['ratio']))))
    lines+=['\n'.join(table),'负贡献表示抵消。先核对重点品类曝光及可售记录。购览比为独立去重人数之比，不能推断同一批用户转化。日志无法确认缺货或价格原因。']
    return '\n\n'.join(lines)
def excel(src):
    root=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    subprocess.run([str(root/'bin/node.exe'),'--input-type=module','-',str(src.resolve())],input=Path(__file__).with_name('excel.mjs').read_bytes(),cwd=str(root),check=True)
if __name__=='__main__':
    try:
        args=sys.argv[1:]
        skip_excel=args[-1:]==['--no-excel']
        if skip_excel:
            args=args[:-1]
        if len(args)!=4:
            raise ValueError('用法: analyze.py CSV 基期 当期 新输出目录 [--no-excel]')
        file,a,b,out=args
        z=analyze(file,a,b)
        dest=Path(out);dest.mkdir(parents=True,exist_ok=False)
        src=dest/'result.json'
        src.write_text(json.dumps(z,ensure_ascii=False,indent=2),encoding='utf8')
        (dest/'report.md').write_text(report(z),encoding='utf8')
        if not skip_excel:
            excel(src)
        print(dest.resolve())
    except (ValueError,OSError,subprocess.CalledProcessError) as e:sys.exit('未完成，请检查输入、输出目录或 Node 运行环境：'+str(e))
