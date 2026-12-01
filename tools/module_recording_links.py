"""Place topic-recording shortcuts next to the matching exam chapters."""
import json
from functools import lru_cache
from pathlib import Path


@lru_cache
def recording_groups():
    registry = Path(__file__).with_name('module-videos.json')
    return {group['group']: group for group in json.loads(registry.read_bytes())}


def osmosis_shortcut(course, module, anchor):
    group_id = f'osmosis-cardiac-nur{course}-m{module}'
    clips = recording_groups().get(group_id, {}).get('clips', [])
    if not clips:
        return ''
    return (f'<p><a class="button" href="{anchor}">'
            f'Osmosis videos and transcripts · {len(clips)} recordings</a></p>')
