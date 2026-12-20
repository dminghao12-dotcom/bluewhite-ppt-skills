"""城市热浪下的住宅降温。仅用于方法演示的单节点显热模型，所有输入均为假设。
从命令行运行会在脚本同级的“data”目录重建 CSV，不修改 PPTX。
"""
from pathlib import Path
import csv
from math import cos, sin, pi, exp
from statistics import mean

DATA = Path(__file__).resolve().parent / 'data'
DT = 0.25                      # h
C = 4_800_000.                 # J/K，等效热容
H = 60.                        # W/K，围护结构与基础换气
HV = 90.                       # W/K，开窗新增换热
INTERNAL = 60.                 # W，恒定室内显热
SOLAR = 550.                   # W，无遮阳时西窗得热峰值
SHADE = 0.25                   # 遮阳后西窗剩余得热比例
T0 = 30.                       # ℃，第 1 日 06:00
N = round(72/DT)
SCENES = ('基准','仅遮阳','仅通风','组合')
def outside(hour):
    return 32.5 + 5.5*cos(2*pi*(hour-15)/24)
def solar(hour):
    return SOLAR*sin(pi*(hour-12)/7) if 12 <= hour < 19 else 0.0
def advance(temp, weather, gain, window, step=DT):
    # 每个时间步内假定输入恒定，使用一阶常微分方程的解析解。
    k = H + (HV if window else 0.)
    target = weather + (gain + INTERNAL)/k
    return target + (temp-target)*exp(-k*step*3600/C)
def simulate():
    inside = {name:T0 for name in SCENES}
    records = []
    for i in range(N+1):
        t = i*DT
        h = (6+t)%24
        out = outside(h)
        sun = solar(h)
        opened = {name: name in ['仅通风','组合'] and (h>=22 or h<6) and out<inside[name] for name in SCENES}
        records.append(dict(经过时间=t,日序=1+int((6+t)//24),时刻=f'{int(h):02d}:{int(h%1*60):02d}',室外=out,
                    西窗得热_W=sun,遮阳后得热_W=sun*SHADE,**inside,仅通风开窗=int(opened['仅通风']),组合开窗=int(opened['组合'])))
        if i==N: break
        inside={name:advance(inside[name],out,sun*(SHADE if name in ('仅遮阳','组合') else 1),opened[name]) for name in SCENES}
    return records

def assess(rows):
    at = lambda t: rows[round(t/DT)]
    # 第3个完整的06:00到次日06:00。第三夜平均采用22:00到05:45共32个步首值。
    out=[]
    for key in SCENES:
        peak=max(rows[round(48/DT):],key=lambda r:r[key])
        night=mean(r[key] for r in rows if 64<=r['经过时间']<72)
        out.append(dict(方案=key,最高温=peak[key],峰值时刻=peak['时刻'],晚十点=at(64)[key],夜均温=night,晨六点=at(72)[key]))
    for row in out:
        for k in ('最高温','晚十点','夜均温','晨六点'):
            row[k+'降幅']=out[0][k]-row[k]
    return out

def probe():
    # 独立一小时对照。临时关闭温差判断，考察强制开窗本身，初始室温34℃，无太阳得热。
    result=[]
    for out in (26,30,34,38):
        closed=advance(34.,out,0.,False,1.)
        opened=advance(34.,out,0.,True,1.)
        result.append(dict(室外气温=out,关窗=closed,开窗=opened,开窗减关窗=opened-closed))
    return result

def to_csv(file,rows):
    DATA.mkdir(exist_ok=True,parents=True)
    with (DATA/file).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()})
if __name__=='__main__':
    rows=simulate()
    to_csv('三天逐刻温度.csv',rows)
    to_csv('第三天方案比较.csv',assess(rows))
    to_csv('独立开窗试算.csv',probe())
    to_csv('三方案降幅.csv',[
        {'方案':r['方案'], **{k: round(r[k],2) for k in ('最高温降幅','夜均温降幅','晨六点降幅')}}
        for r in assess(rows)[1:]])
    print('已生成用于教学演示的四份数据文件，单位为 ℃。',DATA)
