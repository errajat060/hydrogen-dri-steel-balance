"""Reading page of this model. Run: python reading_page.py"""
from dri_balance import Inputs, calculate
from page import bars, build, line


def study():
    r = calculate(Inputs()); u = list(range(40, 101, 5)); e = list(range(42, 61, 2)); cv = list(range(50, 101, 5))
    run = lambda a, k=50: calculate(Inputs(hydrogen_utilization=a/100, electrolysis_kwh_per_kg_h2=k))
    per = lambda q: q.total_electricity_kwh/q.iron_kg
    lo, hi = run(50), run(90); con = [calculate(Inputs(conversion=c/100)) for c in cv]
    val = [[per(run(a, k)) for k in e] for a in u]
    return dict(repo='hydrogen-dri-steel-balance', thanks='Thank you to the author. I took only the topic from this thesis. The model, the numbers and the text here are my own.',
      refs=[('Cole Hardy Burton', 'Process Characterization of Hydrogen Direct Reduction of Stainless Steel Oxides', 'Master&#39;s thesis, Georgia Institute of Technology, 2025. Advisor: Robert F. Speyer', 'https://hdl.handle.net/1853/80296')],
      title='How much electricity does iron from hydrogen need?',
      lead='Iron ore is iron bound to oxygen. Steelmakers usually remove the oxygen with carbon, which makes CO2. Hydrogen can also do it, and then you get water. I calculate one batch of 1000 kg of ore.',
      guess=('what needs more electricity: making the hydrogen or heating the process?', f'Making the hydrogen. In the default case it takes {r.electrolysis_electricity_kwh:.0f} of {r.total_electricity_kwh:.0f} kWh.'),
      chapters=[dict(h=f'1000 kg of ore give {r.iron_kg:.0f} kg of iron', t=f'The oxygen leaves as {r.water_product_kg:.0f} kg of water. Some ore does not react, and the gangue is rock that was in the ore from the start. Only {r.hydrogen_reacted_kg:.0f} kg of hydrogen react.', x='', y='kg per batch', yr=[0, 700], bar=1, dec=0, traces=[bars('Mass', ['Iron', 'Water', 'Unreacted ore', 'Gangue'], [r.iron_kg, r.water_product_kg, r.unreacted_hematite_kg, r.gangue_kg])]),
                dict(h='Unused hydrogen is expensive', t=f'If only half of the hydrogen reacts, a batch needs {lo.total_electricity_kwh:.0f} kWh. At 90 % it needs {hi.total_electricity_kwh:.0f} kWh. I do not recycle the leftover hydrogen here. A real plant would try to.', x='Share of the hydrogen that reacts, %', y='kWh per batch', xr=[38, 102], yr=[0, 5000], traces=[line('Total', u, [run(a).total_electricity_kwh for a in u]), line('For the hydrogen', u, [run(a).electrolysis_electricity_kwh for a in u]), line('For the heat', u, [run(a).heater_electricity_kwh for a in u], 'dash')]),
                dict(h='Unreacted ore wastes heat', t='You have to heat all the ore, even the part that does not react. So if more of it reacts, each kilogram of iron needs less electricity.', x='Share of the ore that reacts, %', y='kWh per kg of iron', xr=[48, 102], yr=[4, 7], traces=[line('Electricity', cv, [per(q) for q in con])])],
      tool=dict(t='Change how much of the hydrogen reacts and how much electricity the electrolyzer needs. The heat demand stays the same.', x='Share of the hydrogen that reacts, %', y='kWh per kg of iron', yr=[3, 10], xr=[38, 102], s=[dict(name='Hydrogen that reacts', unit='%', v=u, start=6), dict(name='Electrolyzer', unit='kWh/kg H2', v=e, start=4)],
                val=[[round(v, 4) for v in a] for a in val], text=[[f'{v:.2f} kWh of electricity per kg of iron' for v in a] for a in val]),
      inputs=[('Ore', '1000 kg with 95 % hematite', 'own assumption'), ('Ore that reacts', '90 %', 'own assumption'), ('Hydrogen that reacts', '70 %', 'own assumption'), ('Electrolyzer', '50 kWh per kg of hydrogen', 'own assumption'), ('Process heat', '0.6 kWh per kg of ore, heater 90 % efficient', 'own assumption'), ('Atomic weights', 'Fe 55.845, O 15.999, H 1.008', 'rounded standard values')],
      limits='The ore is pure hematite with inert rock. Carbon, alloys, melting, compression, heat recovery and hydrogen recycling are missing. The process heat is one assumed number, not a calculated heat balance.')


if __name__ == '__main__':
    build(study())
