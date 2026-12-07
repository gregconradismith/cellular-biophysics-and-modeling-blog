"""Resolve explicitly shared bibliography citations from the reading catalog.

Curated work IDs, membership, author sorting and edition/chapter grouping stay in
bibliography.json. A work with citation_reading_id gets its displayed citation
from that member reading in resources.json or assigned-talks.json, so the
lecture and author views cannot silently diverge. Other work citations remain independently curated.
"""
from copy import deepcopy
import json
from pathlib import Path


def resolve_bibliography_citations(works, resources):
    """Return resolved copies without changing either source structure."""
    readings = {}
    for resource in resources.values():
        for records in resource.values():
            if not isinstance(records, list):
                continue
            for record in records:
                identifier = record['reading_id']
                if identifier in readings:
                    raise ValueError(f'Duplicate reading ID: {identifier}')
                readings[identifier] = record

    resolved = deepcopy(works)
    for work in resolved:
        reference = work.get('citation_reading_id')
        if reference:
            if 'citation' in work:
                raise ValueError(f'{work["id"]}: keep one citation source, not both text and a reading reference')
            if reference not in work['reading_ids']:
                raise ValueError(f'{work["id"]}: citation reference is not a member reading: {reference}')
            if reference not in readings:
                raise ValueError(f'{work["id"]}: missing citation reading: {reference}')
            work['citation'] = readings[reference]['citation']
        if not isinstance(work.get('citation'), str) or not work['citation'].strip():
            raise ValueError(f'{work["id"]}: missing or empty citation')
    return resolved


def load_bibliography(root):
    """Load current bibliography entries for Python build/check consumers."""
    root = Path(root)
    works = json.loads((root / 'content/bibliography.json').read_text())['works']
    resources = json.loads((root / 'content/resources.json').read_text())
    assigned_path = root / 'content/assigned-talks.json'
    if assigned_path.exists():
        assigned = json.loads(assigned_path.read_text())
        current_readings = {
            row['reading_id']: row
            for resource in resources.values()
            for rows in resource.values() if isinstance(rows, list)
            for row in rows
        }
        extra_readings = []
        for row in assigned.get('recommended_readings', []):
            existing = current_readings.get(row['reading_id'])
            if existing:
                if existing['citation'] != row['citation']:
                    raise ValueError(f'Conflicting assigned-talk citation: {row["reading_id"]}')
            else:
                extra_readings.append(row)
        if extra_readings:
            resource = resources.setdefault(assigned['id'], {})
            resource.setdefault('recommended_readings', []).extend(extra_readings)
    return resolve_bibliography_citations(works, resources)


if __name__ == '__main__':
    # The Node search check can use this same resolver instead of reimplementing
    # citation reference handling in a second language.
    print(json.dumps({'works': load_bibliography(Path(__file__).resolve().parents[1])}, ensure_ascii=False, indent=2))
