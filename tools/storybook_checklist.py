"""Render storybook checklists using the MCR or a course study outline."""
from html import escape


def mcr_checklist(course, number, topics, current, targets, prefix=''):
    guide = prefix + f'study-reviews/nur{course}-final-simple.html'
    if number == 14:
        return checklist('Cumulative review checklist',
                         [('Review all modules in the MCR', guide + '#quick-guide')],
                         guide + '#filled-mcr')
    rows = []
    for topic in topics:
        if topic["module"] != number:
            continue
        key = topic["id"]
        page = targets[key]
        href = ('' if page == current else prefix + page) + '#story-' + key
        items = topic.get('covers') or [topic["title"]]
        rows.extend((item, href) for item in items)
    return checklist('Module Content Review checklist', rows, guide + '#filled-mcr')


def study_checklist(course, scenes, final=False):
    guide = f'../study-reviews/nur{course}-final-simple.html'
    if final:
        return checklist('Cumulative study checklist', [('Review the course outline and exam topics', guide)],
                         guide + '#filled-mcr', basis='Based on the Study Hub course outline and module notes.')
    rows = [(title, f'#scene-{n}') for n, (title, _) in enumerate(scenes, 1)]
    return checklist('Module study checklist', rows, guide + '#filled-mcr',
                     basis='Based on the Study Hub course outline and module notes.')


def checklist(label, rows, guide, *, basis=''):
    if not rows:
        return ''
    items = ''.join(f'<li><a href="{escape(href, quote=True)}">{escape(title)}</a></li>' for title, href in rows)
    note = f'<p>{escape(basis)}</p>' if basis else ''
    return (f'<details class="ms-toc ms-deliverables"><summary>{escape(label)}</summary>{note}'
            f'<ul>{items}</ul><a class="ms-action" href="{escape(guide, quote=True)}">Open the filled review</a></details>')
