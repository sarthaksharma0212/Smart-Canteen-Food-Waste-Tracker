import csv
import math
from datetime import date
from pathlib import Path

FILE = Path(__file__).with_name('records.csv')
FIELDS = ['date', 'item', 'unit', 'prepared', 'served']

def validate_record(day, item, unit, prepared, served):
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError('Use YYYY-MM-DD.')
    item, unit = item.strip().title(), unit.strip().lower()
    p, s = float(prepared), float(served)
    if not item or unit not in ('kg', 'portions', 'pieces'):
        raise ValueError('Enter an item and a valid unit.')
    if not all(map(math.isfinite, (p, s))) or not 0 <= s <= p:
        raise ValueError('Require 0 <= served <= prepared.')
    if unit != 'kg' and (not p.is_integer() or not s.is_integer()):
        raise ValueError('Use whole counts for pieces or portions.')
    return dict(zip(FIELDS, [day, item, unit, p, s]))

def load_records():
    if not FILE.exists():
        return []
    with FILE.open(newline='', encoding='utf-8') as f:
        return [validate_record(*(r[k] for k in FIELDS))
                for r in csv.DictReader(f)]

def save_record(r):
    if any((x['date'], x['item'], x['unit']) ==
           (r['date'], r['item'], r['unit']) for x in load_records()):
        raise ValueError('Record already exists for this date/item/unit.')
    new = not FILE.exists() or FILE.stat().st_size == 0
    with FILE.open('a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            writer.writeheader()
        writer.writerow(r)

def calculate_leftover(r):
    return r['prepared'] - r['served']

def waste_percentage(p, s):
    return 100 * (p-s)/p if p else None

def show(rows):
    if not rows:
        print('No matching records.')
    for r in rows:
        pct = waste_percentage(r['prepared'], r['served'])
        label = 'N/A' if pct is None else f'{pct:.1f}%'
        print(f"{r['date']} | {r['item']} | {r['prepared']:g} prepared | "
              f"{r['served']:g} served | {calculate_leftover(r):g} "
              f"{r['unit']} left | {label}")

def summary(rows):
    groups = {}
    for r in rows:
        key = (r['item'], r['unit'])
        groups.setdefault(key, []).append(r)
    results = []
    for key, group in groups.items():
        p = sum(r['prepared'] for r in group)
        s = sum(r['served'] for r in group)
        pct = waste_percentage(p, s)
        high = sum((waste_percentage(r['prepared'], r['served']) or 0)
                   >= 20 for r in group)
        results.append((key, p-s, pct, high))
    for (item, unit), left, pct, high in sorted(
            results, key=lambda x: x[2] if x[2] is not None else -1,
            reverse=True):
        label = 'N/A' if pct is None else f'{pct:.1f}%'
        flag = ' | REVIEW' if high >= 2 else ''
        print(f'{item}: {left:g} {unit} left | {label}{flag}')
    if not results:
        print('No matching records.')

def demand_estimate(rows, item, unit):
    recent = sorted([r for r in rows if r['item'].lower() == item.lower()
                     and r['unit'] == unit], key=lambda r: r['date'])[-3:]
    if not recent:
        return None
    avg = sum(r['served'] for r in recent)/len(recent)
    return math.ceil(avg) if unit != 'kg' else round(avg, 2)

def main():
    while True:
        print('\nSMART CANTEEN | 1 Add | 2 View | 3 Daily summary')
        print('4 Item summary | 5 Waste ranking | 6 Estimate | 0 Exit')
        choice = input('Choice: ').strip()
        try:
            if choice == '0':
                break
            if choice == '1':
                r = validate_record(input('Date: '), input('Item: '),
                    input('Unit (kg/portions/pieces): '),
                    input('Prepared: '), input('Served: '))
                save_record(r)
                show([r])
            elif choice == '2':
                show(load_records())
            elif choice == '3':
                day = input('Date: ')
                summary([r for r in load_records() if r['date'] == day])
            elif choice == '4':
                item = input('Item: ').strip().lower()
                summary([r for r in load_records() if r['item'].lower() == item])
            elif choice == '5':
                summary(load_records())
            elif choice == '6':
                item = input('Item: ').strip()
                unit = input('Unit: ').strip().lower()
                value = demand_estimate(load_records(), item, unit)
                print('No matching records.' if value is None else
                      f'Suggested preparation: {value:g} {unit}')
            else:
                print('Invalid choice.')
        except (ValueError, OSError) as e:
            print('Error:', e)

if __name__ == '__main__':
    main()
