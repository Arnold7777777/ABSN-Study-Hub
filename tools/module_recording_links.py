"""Place topic-recording shortcuts next to the matching exam chapters."""
import json
from pathlib import Path


def osmosis_shortcut(course, module, anchor):
    registry = Path(__file__).with_name('module-videos.json')
    group_id = f'osmosis-cardiac-nur{course}-m{module}'
    clips = next((g['clips'] for g in json.loads(registry.read_bytes()) if g['group'] == group_id), [])
    if not clips:
        return ''
    return (f'<p><a class="button" href="{anchor}">'
            f'Osmosis videos and transcripts · {len(clips)} recordings</a></p>')
