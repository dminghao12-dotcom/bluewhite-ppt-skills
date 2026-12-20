"""园区光伏与储能调度教学模拟。运行 python3 -B model.py 可在本目录复算 CSV。

逐时电负荷、光伏和电价沿用 research-ppt-skill/assets/images/make_demo_figs.py
的输入公式。三种工况、储能参数、调度与核账均在本脚本给出，不使用其储能示意图。
单时段为 1 小时。功率单位 MW，电量单位 MWh，电价单位元/kWh。
以园区交流母线作为计量边界，假设无售电，未利用的光伏限发，不计需量和投资费用。
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAPACITY = 4.0
POWER = 1.20
MIN_SOC = 0.10
MAX_SOC = 0.90
ETA_C = ETA_D = 0.95
E0 = CAPACITY * MIN_SOC
E_MAX = CAPACITY * MAX_SOC
LIMIT = 3.65
CASES = ('仅光伏','定额充电','限额充电')


def inputs(h):
    load = 3.2 + 1.6 * math.exp(-((h-10)/3.2)**2) + 1.3 * math.exp(-((h-19)/2.4)**2)
    solar = 4.2 * math.sin((h-6)*math.pi/12) if 6<h<18 else 0.0
    tariff = 1.12 if 8<=h<11 or 18<=h<22 else 0.32 if h<7 or h==23 else 0.68
    return load, solar, tariff


def simulate(case):
    """按日内已知输入演示一次循环，不声称全局最优。"""
    assert case in CASES
    rows, e = [], E0
    for h in range(24):
        load, solar, price = inputs(h)
        direct = min(solar,load)
        net = load-direct
        grid_charge = pv_charge = discharge = 0.
        if case != '仅光伏':
            room = min((E_MAX-e)/ETA_C,POWER)
            if h<6:
                grid_charge = min(room,0.50)
                if case=='限额充电':
                    grid_charge = min(grid_charge,max(0,LIMIT-net))
            else:
                pv_charge = min(room,solar-direct)
            if h==18:
                # 以剩余电量均衡四个晚高价小时的购电功率。只对本例的可行输入适用。
                remaining = (e-E0)*ETA_D
                target = (sum(inputs(i)[0] for i in range(18,22))-remaining)/4
            if 18<=h<22:
                discharge = net-target
        charge = grid_charge+pv_charge
        bought = net+grid_charge-discharge
        unused = solar-direct-pv_charge
        e += charge*ETA_C-discharge/ETA_D
        cost = bought*1000*price
        err = bought+solar-unused+discharge-load-charge
        assert abs(err)<1e-9 and bought>=0 and unused>=-1e-9
        assert -1e-9<=charge<=POWER and -1e-9<=discharge<=POWER and not (charge and discharge)
        assert E0-1e-9<=e<=E_MAX+1e-9
        rows.append(dict(时段=h,负荷=load,光伏=solar,单价=price,光伏直供=direct,电网充电=grid_charge,
                         余电充电=pv_charge,放电=discharge,购电=bought,弃光=unused,期末电量=e if case!='仅光伏' else '',
                         期末荷电率=100*e/CAPACITY if case!='仅光伏' else '',电费=cost,平衡误差=err))
    assert abs(e-E0)<1e-9
    return rows


def summary(case,rows):
    def total(k): return sum(row[k] for row in rows)
    charge = total('电网充电')+total('余电充电')
    loss = charge-total('放电')
    assert abs(total('购电')+total('光伏')-total('弃光')-total('负荷')-loss)<1e-9
    peak = max(rows,key=lambda x:x['购电'])
    return dict(方案=case,负荷电量=total('负荷'),光伏可发=total('光伏'),弃光=total('弃光'),
                电网充电=total('电网充电'),余电充电=total('余电充电'),放电=total('放电'),损耗=loss,
                购电量=total('购电'),最大购电=peak['购电'],峰值时段='|'.join(str(x['时段']) for x in rows if abs(x['购电']-peak['购电'])<1e-9),电费=total('电费'),
                最大荷电率=max(x['期末荷电率'] for x in rows) if case!='仅光伏' else '',最大放电=max(x['放电'] for x in rows))


def save(name,rows):
    folder = ROOT/'data'
    folder.mkdir(exist_ok=True)
    with (folder/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w = csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader()
        for row in rows:
            w.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in row.items()})


def main():
    results = {case:simulate(case) for case in CASES}
    for case,rows in results.items():
        save(case, rows)
    metrics = [summary(case,rows) for case,rows in results.items()]
    for m in metrics:
        m['日节费'] = metrics[0]['电费'] - m['电费']
        m['日节费率'] = m['日节费']/metrics[0]['电费']*100
        m['削峰率'] = (1-m['最大购电']/metrics[0]['最大购电'])*100
        print({k:round(v,6) if isinstance(v,float) else v for k,v in m.items()})
    save('方案汇总',metrics)
    save('逐时购电',[dict(时段=h,**{k:rows[h]['购电'] for k,rows in results.items()}) for h in range(24)])
    save('储能状态',[dict(时刻=h,**{k:rows[h-1]['期末荷电率'] if h else MIN_SOC*100 for k,rows in results.items() if k!='仅光伏'}) for h in range(25)])


if __name__=='__main__':
    main()
