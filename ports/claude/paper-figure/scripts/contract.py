"""Format-independent assertions on the saved drawing. No input is derived from the generator."""
from collections import Counter, defaultdict
import math


def positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f'Invalid {name}: {value!r}')
    return value


def edge_spec(edge):
    if isinstance(edge, (list, tuple)) and len(edge) == 2:
        edge = dict(zip(('from', 'to'), edge))
    keys = {'from', 'to', 'directed', 'dashed', 'name'}
    if (not isinstance(edge, dict) or set(edge) - keys
            or any(not isinstance(edge.get(k), str) or not edge[k] for k in ('from', 'to'))
            or any(not isinstance(edge.get(k, True), bool) for k in ('directed', 'dashed'))):
        raise ValueError(f'Invalid edge assertion: {edge!r}')
    return {'directed': True, **edge}


def matches(want, actual):
    if actual.get('reverse') or actual['directed'] != want['directed']:
        return False
    pair = (want['from'], want['to'])
    seen = (actual['from'], actual['to'])
    if pair != seen and (want['directed'] or pair != seen[::-1]):
        return False
    return all(k not in want or actual.get(k) == want[k] for k in ('name', 'dashed'))


def edge_errors(expected, actual, exact):
    # Each physical edge satisfies at most one assertion, even for parallel edges.
    # Reassign overlapping constraints so the result is independent of assertion order.
    wanted = [edge_spec(e) for e in expected]
    options = [[j for j, a in enumerate(actual) if matches(w, a)] for w in wanted]
    used = {}

    def assign(i, seen):
        for j in options[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in used or assign(used[j], seen):
                used[j] = i
                return True
        return False

    for i, item in enumerate(wanted):
        if not assign(i, set()):
            kind = 'directed' if item['directed'] else 'undirected'
            yield f'missing {kind} edge: {item}'
    if exact:
        for j, edge in enumerate(actual):
            if j not in used:
                yield f'unexpected edge or direction: {edge["name"]}'
        if len(actual) != len(wanted):
            yield 'edge count or direction mismatch'


def check(c, records, edges, groups, pictures, frames=()):
    """Records are named nodes. groups maps each group to its immediate members."""
    by_name = defaultdict(list)
    for r in records:
        by_name[r['name']].append(r)
    errors = []
    for n, t in c.get('nodes', {}).items():
        if len(by_name[n]) != 1 or by_name[n][0]['text'] != t:
            errors.append(f'content mismatch: {n}: expected {t!r}')
    for n, color in c.get('fills', {}).items():
        if len(by_name[n]) != 1 or (by_name[n][0].get('fill') or '').lower() != color.lower():
            errors.append(f'fill mismatch: {n}: expected {color}')
    errors.extend(edge_errors(c.get('edges', []), edges, c.get('exactEdges', True)))
    for n in c.get('groups', []):
        if len(by_name[n]) != 1 or n not in groups:
            errors.append(f'missing native group: {n}')
    for n, children in c.get('members', {}).items():
        if n not in groups or len(by_name[n]) != 1 or Counter(children) != Counter(groups[n]):
            errors.append(f'group membership mismatch: {n}')
    if c.get('nativeOnly', True) and (pictures or frames):
        errors.append('unexpected image or graphic frame')
    if 'images' in c:
        expected = c['images']
        for n in expected:
            if pictures.count(n) != 1:
                errors.append(f'missing or duplicate picture asset: {n}')
        if c.get('exactImages', False):
            for n in set(pictures) - set(expected):
                errors.append(f'unexpected picture asset: {n}')
            if len(pictures) != len(expected):
                errors.append('picture asset count mismatch')
    return errors
