"""Matched-case, illustrative process analysis; not a calibrated operations model."""
from pathlib import Path
from dataclasses import dataclass,asdict
import csv,random,statistics
ROOT=Path(__file__).resolve().parent

@dataclass(frozen=True)
class Case:
    order_id: str
    stock_available: bool
    address_error: bool
    pick_minutes: float
    pack_minutes: float
    manual_queue_minutes: float
    backorder_minutes: float

def make_cases(n=1000,seed=24):
    rnd=random.Random(seed)
    return [Case(f'SO{i+1:04}',rnd.random()>.16,rnd.random()<.09,round(rnd.uniform(4,14),2),
                 round(rnd.uniform(3,9),2),round(rnd.uniform(8,65),2),round(rnd.uniform(180,480),2)) for i in range(n)]

def model(c,scenario,automation_effect=.70):
    if not 0<=automation_effect<=1: raise ValueError('Automation effect must be 0–1')
    if scenario not in ('AS_IS','TO_BE'):raise ValueError('Unknown scenario')
    improved=scenario=='TO_BE'
    # Both cases share identical demand and external restock delays.
    # Automation reduces queue delay by an assumed fraction; stock availability is unchanged.
    intake=2 if improved else 8
    validate=2 if improved else 6
    address_rework=(5 if improved else 20) if c.address_error else 0
    queue=c.manual_queue_minutes*(1-automation_effect) if improved else c.manual_queue_minutes
    stock_check=1 if improved else 7
    stock_wait=0 if c.stock_available else c.backorder_minutes
    dispatch=3 if improved else 8
    touch=intake+validate+address_rework+stock_check+c.pick_minutes+c.pack_minutes+dispatch
    return dict(order_id=c.order_id,scenario=scenario,stockout=int(not c.stock_available),address_error=int(c.address_error),
                cycle_minutes=round(touch+queue+stock_wait,2),touch_minutes=round(touch,2),
                rework_minutes=address_rework,stock_wait_minutes=stock_wait)

def percentile(values,p):
    a=sorted(values); pos=(len(a)-1)*p; i=int(pos)
    return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(pos-i)

def summarize(rows):
    a=[r['cycle_minutes'] for r in rows]
    return dict(orders=len(a),mean_cycle_minutes=round(statistics.mean(a),2),median_cycle_minutes=round(statistics.median(a),2),
                p90_cycle_minutes=round(percentile(a,.9),2),mean_touch_minutes=round(statistics.mean(r['touch_minutes'] for r in rows),2),
                sla_120min_pct=round(100*sum(x<=120 for x in a)/len(a),2),stockout_pct=round(100*sum(r['stockout'] for r in rows)/len(a),2))

def csv_write(path,rows):
    rows=list(rows)
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    cases=make_cases()
    csv_write(ROOT/'data/matched_orders.csv',[asdict(c) for c in cases])
    asis=[model(c,'AS_IS') for c in cases];tobe=[model(c,'TO_BE') for c in cases]
    csv_write(ROOT/'outputs/scenario_results.csv',asis+tobe)
    base=summarize(asis);future=summarize(tobe)
    csv_write(ROOT/'outputs/kpis.csv',[dict(scenario='AS_IS',**base),dict(scenario='TO_BE',**future)])
    sensitivity=[]
    for e in (0,.25,.5,.7,.9):
        result=summarize([model(c,'TO_BE',e) for c in cases])
        sensitivity.append(dict(queue_reduction_assumption=e,**result))
    csv_write(ROOT/'outputs/sensitivity.csv',sensitivity)
    reduction=100*(base['mean_cycle_minutes']-future['mean_cycle_minutes'])/base['mean_cycle_minutes']
    report=f"""# Process improvement assessment

Paired simulated orders: {len(cases):,}. All numbers are hypothetical; TO-BE is modeled, not deployed.

| Metric | AS-IS | TO-BE (base assumption) |
|---|---:|---:|
| Mean cycle (min) | {base['mean_cycle_minutes']:.2f} | {future['mean_cycle_minutes']:.2f} |
| Median cycle (min) | {base['median_cycle_minutes']:.2f} | {future['median_cycle_minutes']:.2f} |
| P90 cycle (min) | {base['p90_cycle_minutes']:.2f} | {future['p90_cycle_minutes']:.2f} |
| Mean touch (min) | {base['mean_touch_minutes']:.2f} | {future['mean_touch_minutes']:.2f} |
| Within 120 min (%) | {base['sla_120min_pct']:.2f} | {future['sla_120min_pct']:.2f} |
| Stockout (%) | {base['stockout_pct']:.2f} | {future['stockout_pct']:.2f} |

The modeled mean cycle reduction is **{reduction:.1f}%** under the assumptions. Stockout rate is unchanged by design. External replenishment delays remain in the tail.

## Recommendation
Prioritize validation, stock visibility and automated queue routing; test with a pilot before deploying. Track cycle p50/p90, stockouts, order errors and failed reservation attempts.

## Sensitivity and limitations
Sensitivity.csv varies the assumed queue reduction from 0% to 90%, keeping matched order inputs and other future-process assumptions fixed. No resource contention, inventory competition, real arrival distributions or staffing cost is modeled. The model is a deterministic what-if comparison, not a discrete-event model or causal proof. Real times and rules need confirmation with operational staff.
"""
    (ROOT/'outputs/assessment.md').write_text(report)
    print(report)
if __name__=='__main__':main()
