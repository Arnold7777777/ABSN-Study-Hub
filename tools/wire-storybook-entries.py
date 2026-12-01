"""Point the existing storybook buttons to the exam-first course entrances."""
import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MARKER = re.compile(r'(<!-- module-story-entry -->)<a class="ms-entry" href="([^"]+)">[^<]*</a>(<!-- /module-story-entry -->)')


def update(path, old, new, label, check):
    raw=path.read_bytes()
    text=raw.decode('utf-8')
    changed=MARKER.sub(lambda m: f'{m[1]}<a class="ms-entry" href="{new}">{label}</a>{m[3]}'
                       if m[2] in (old,new) else m[0], text, count=0)
    if text==changed:
        if f'href="{new}">{label}</a>' not in text:
            raise ValueError(f'Missing storybook entry: {path}')
        return 0
    if not check:
        path.write_bytes(changed.encode('utf-8'))
    print(path.name)
    return 1


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--nur175',type=Path)
    parser.add_argument('--nur198',type=Path)
    args=parser.parse_args()
    count=update(ROOT/'index.html','module-stories/index.html','module-stories/index.html',
                 'Open the illustrated storybooks',args.check)
    for code in ('234','235','258'):
        count+=update(ROOT/f'nur{code}.html',f'module-stories/index.html#course-{code}',
                      f'module-stories/nur{code}.html','Open the course storybook',args.check)
    for code, path in (('175',args.nur175),('198',args.nur198)):
        if path:
            prefix='../ABSN-Study-Hub/module-stories/'
            count+=update(path,f'{prefix}index.html#course-{code}',f'{prefix}nur{code}.html',
                          'Open the course storybook',args.check)
    return bool(args.check and count)


if __name__=='__main__':
    raise SystemExit(main())
