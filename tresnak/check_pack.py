"""Check one university data pack (iturriak/unis/<code>/pack.json). See iturriak/unis/README.md.

Usage: python3 tresnak/check_pack.py iturriak/unis/upna/pack.json
build_data.py runs the same checks on every pack before building.
"""
import json, re, sys

YEARS = [2022, 2023, 2024, 2025, 2026]
COEFS = {0.1, 0.2}


def check(pack, subject_ids, years=YEARS):
    """Return a list of problems (empty = OK)."""
    err = []
    u = pack.get('uni') or {}
    code = u.get('code', '')
    if not re.fullmatch(r'[a-z][a-z0-9]{1,15}', code) or code in ('ehu', 'x'):
        err.append(f'uni.code not valid: {code!r}')
    for k in ('short', 'name', 'comm', 'src', 'checked'):
        if not u.get(k): err.append(f'uni.{k} missing')
    if isinstance(u.get('short'), dict) and not all(u['short'].get(l) for l in ('eus', 'cas')): err.append('uni.short needs eus and cas')
    for k in ('name', 'comm'):
        if not all((u.get(k) or {}).get(l) for l in ('eus', 'cas')): err.append(f'uni.{k} needs eus and cas')
    for k in ('cuts', 'weights', 'prein'):
        if not str((u.get('src') or {}).get(k, '')).startswith('https://'): err.append(f'uni.src.{k} must be an https URL')
    if not isinstance(u.get('max'), int) or not 1 <= u['max'] <= 30: err.append('uni.max (number of choices in its preinscription) missing')
    # FP priority by family → branch (like the EHU): fpPrio true; fpR = this pack's differences from the EHU cycle table
    if 'fpPrio' in u and not isinstance(u['fpPrio'], bool): err.append('uni.fpPrio must be true/false')
    fpR = u.get('fpR') or {}
    if fpR and u.get('fpPrio') is not True: err.append('uni.fpR needs fpPrio: true')
    for c, r in fpR.items():
        # [] = the cycle has priority for no branch in that pack (e.g. not in its linkage table)
        if not re.fullmatch(r'\d{3}', c) or not isinstance(r, list) or any(x not in (1, 2, 3, 4, 5) for x in r): err.append(f'uni.fpR.{c}: cycle code / branches 1..5')
    # mathOne: when Matemáticas II and Mat. Aplicadas CC. SS. II both weigh 0,2, only the better of the two counts (Andalucía)
    if 'mathOne' in u and not isinstance(u['mathOne'], bool): err.append('uni.mathOne must be true/false')
    W = pack.get('weights') or {}
    for row, w in W.items():
        for s, v in w.items():
            # 'atzerri2~<hizkuntza>': 2. atzerriko hizkuntzaren balioa hizkuntza horretarako (0 barne), 'atzerri2'-ren ordez
            if re.fullmatch(r'atzerri2~(frantsesa|alemana|italiera|portugesa|ingelesa)', s):
                if v not in COEFS | {0}: err.append(f'weights.{row}.{s}: coefficient {v} not 0/0.1/0.2')
                continue
            if s.removesuffix('@adm') not in subject_ids: err.append(f'weights.{row}: unknown subject {s!r}')  # '@adm': only when taken in the admission phase
            if v not in COEFS: err.append(f'weights.{row}.{s}: coefficient {v} not 0.1/0.2')
    keys = set()
    last = str(years[-1])
    for i, d in enumerate(pack.get('degrees') or []):
        k = d.get('key', '')
        where = f'degrees[{i}] {k}'
        if not re.fullmatch(r'[a-z0-9_]+', k): err.append(f'{where}: key not valid')
        if k in keys: err.append(f'{where}: duplicate key (the app id is <code>_<key>, so it must be unique in the pack)')
        keys.add(k)
        if not d.get('eus') or not d.get('cas'): err.append(f'{where}: eus/cas name missing')
        if not all((d.get('campus') or {}).get(l) for l in ('eus', 'cas')): err.append(f'{where}: campus needs eus and cas')
        if not d.get('w') or any(r not in W for r in d['w']): err.append(f'{where}: weight rows missing or unknown')
        if any(r not in (1, 2, 3, 4, 5) for r in d.get('rama', [])): err.append(f'{where}: rama must be 1..5')
        if u.get('fpPrio') is True and not d.get('rama'): err.append(f'{where}: rama needed (uni.fpPrio)')
        # fpAll: a double degree whose cycles need a link to every branch in rama (Andalucía, "sin área")
        if 'fpAll' in d and (d['fpAll'] is not True or len(d.get('rama', [])) < 2 or u.get('fpPrio') is not True): err.append(f'{where}: fpAll = true, needs 2+ ramas and uni.fpPrio')
        if d.get('fpC') and (u.get('fpPrio') is not True or any(not re.fullmatch(r'\d{3}', str(c)) for c in d['fpC'])): err.append(f'{where}: fpC = cycle codes, needs uni.fpPrio')
        h = d.get('h') or {}
        if last not in h: err.append(f'{where}: no cut-off for {last}')
        for y, v in h.items():
            if not y.isdigit() or int(y) not in years: err.append(f'{where}: year {y} outside {years}')
            f, c = v.get('f', ''), v.get('c')
            # '' cut · '*' free places (5) · 'E' filled only in the extraordinary call · 'S' filled only in the second
            # application period · 'P' all priority applicants admitted, c = last FP applicant without priority
            if f not in ('', '*', 'E', 'S', 'P'): err.append(f'{where} {y}: flag must be "", "*", "E", "S" or "P"')
            if f == 'P' and u.get('fpPrio') is not True: err.append(f'{where} {y}: flag "P" needs uni.fpPrio')
            if f != '*' and (not isinstance(c, (int, float)) or not 5 <= c <= 14): err.append(f'{where} {y}: cut-off {c} not in 5..14')
            if v.get('p') is not None and (not isinstance(v['p'], int) or v['p'] < 1): err.append(f'{where} {y}: places not a positive integer')
    if not pack.get('degrees'): err.append('no degrees')
    return err


if __name__ == '__main__':
    import os
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_data.py')).read()
    block = src[src.index('SUBJ = ['):src.index(']', src.index('SUBJ = ['))]
    ids = set(re.findall(r"\('([a-z0-9_]+)', '", block))  # subject ids, without running the build
    bad = 0
    for p in sys.argv[1:]:
        e = check(json.load(open(p)), ids)
        print(p, 'OK' if not e else f'{len(e)} problems')
        for x in e: print('  -', x)
        bad += bool(e)
    sys.exit(1 if bad else 0)
