"""Author the shared Study Hub audio tracks for the NUR 198 + NUR 258 final."""

import argparse
from base64 import b64encode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from lxml import html

ROOT = Path(__file__).resolve().parents[1]
RECAPS = ROOT / 'assets' / 'combined-final-recaps'
MANIFEST = ROOT / 'tools' / 'combined-final-recaps.json'
SITE = 'https://arnold7777777.github.io/ABSN-Study-Hub/'

ABBREVIATIONS = {
    'ABCs': 'airway, breathing, and circulation', 'ABG': 'arterial blood gas',
    'ABGs': 'arterial blood gases', 'AKI': 'acute kidney injury',
    'ARDS': 'acute respiratory distress syndrome', 'BP': 'blood pressure',
    'BPPV': 'benign positional vertigo', 'CBC': 'complete blood count',
    'CKD': 'chronic kidney disease', 'COPD': 'C O P D',
    'CRRT': 'continuous renal replacement therapy', 'CSF': 'cerebrospinal fluid',
    'CT': 'C T', 'DKA': 'diabetic ketoacidosis', 'ECG': 'E C G', 'ECGs': 'E C Gs',
    'EEG': 'E E G', 'GCS': 'Glasgow Coma Scale', 'GI': 'G I', 'HHS': 'hyperosmolar hyperglycemic state',
    'HIV': 'H I V', 'ICP': 'intracranial pressure', 'IV': 'I V', 'MAP': 'mean arterial pressure',
    'MODS': 'multiple organ dysfunction syndrome', 'MRI': 'M R I', 'NG': 'nasogastric',
    'O2': 'oxygen', 'PEEP': 'positive end expiratory pressure', 'PPE': 'personal protective equipment',
    'PRN': 'as needed', 'ROM': 'range of motion', 'TB': 'tuberculosis',
    'TBSA': 'total body surface area', 'TURP': 'transurethral resection of the prostate',
    'mEq/L': 'milliequivalents per liter', 'mg/dL': 'milligrams per deciliter',
    'mmHg': 'millimeters of mercury', 'mcg': 'micrograms',
}
ACRONYM = re.compile(r'\b(?:' + '|'.join(map(re.escape, ABBREVIATIONS)) + r')\b')


def spoken(text):
    for source, replacement in (
        ('PaCO₂', 'arterial carbon dioxide'), ('PaO₂', 'arterial oxygen'),
        ('SpO₂', 'oxygen saturation'), ('HCO₃⁻', 'bicarbonate'),
        ('CO₂', 'carbon dioxide'), ('O₂', 'oxygen'), ('C. difficile', 'C diff'),
        ('→', ', then '), ('≥', 'at least '), ('≤', 'at most '),
        ('/', ' or '), ('&', 'and'), ('%', ' percent'),
    ):
        if source == '/':
            text = ACRONYM.sub(lambda m: ABBREVIATIONS[m[0]], text)
        text = text.replace(source, replacement)
    text = re.sub(r'(?<=\d)[–−-](?=\d)', ' to ', text)
    return text.replace('—', '. ').replace('·', '. ')


def scripts():
    core = json.loads((ROOT / 'tools/prior-course-topics.json').read_bytes())['198']
    extras = json.loads((ROOT / 'tools/combined-final-nur198-extra.json').read_bytes())
    exam258 = json.loads((ROOT / 'tools/concise-topics-258.json').read_bytes())
    expected = Counter((item['module'], item['label']) for item in exam258['checklist'])
    covered = {(card['module'], label) for card in exam258['topics'] for label in card['covers']}
    if set(expected) != covered:
        raise ValueError('NUR 258 narrated cards must map to the full final checklist.')
    guide198 = html.parse(str(ROOT / 'study-reviews/nur198-final-simple.html'))
    for course, source in ((198, core), (258, exam258['modules'])):
        by_module = {item['module']: item for item in source}
        if set(by_module) != set(range(1, 14)) or len(source) != 13:
            raise ValueError(f'Unexpected modules for NUR {course}')
        for module in (13, *range(1, 13)):
            item = by_module[module]
            if course == 198:
                title = item['topic']
                section, = guide198.xpath('//*[@id=$id]', id=f'topic-{module}')
                paragraphs = [n.text_content() for n in section.xpath('./ul/li')]
                paragraphs.extend(item[field] for field in ('action', 'outcome'))
                paragraphs.extend(extras.get(str(module), []))
            else:
                title = item['title']
                paragraphs = []
                for card in exam258['topics']:
                    if card['module'] != module:
                        continue
                    paragraphs.append(' '.join([f"{card['title']}.", *(card[field] for field in (
                        'recognize', 'act', 'remember'
                    ))]))
            slug = f'nur{course}-m{module:02}'
            lead = f'Study Hub audio recap. Nursing {course}. Module {module}. {title}.'
            yield {
                'id': slug, 'course': course, 'module': module,
                'title': f'Study Hub audio recap · NUR {course} Module {module} · {title}',
                'guide': f'study-reviews/nur{course}-final-simple.html#topic-{module}',
            }, '\n\n'.join(map(spoken, [lead, *paragraphs]))


def recap_tracks():
    tracks = json.loads(MANIFEST.read_bytes())
    expected = {(course, module) for course in (198, 258) for module in range(1, 14)}
    if len(tracks) != len(expected) or {(t['course'], t['module']) for t in tracks} != expected:
        raise ValueError('Expected a Study Hub audio track for each course module.')
    for track in tracks:
        path = RECAPS / f"{track['id']}.mp3"
        if not path.is_file() or track['seconds'] <= 0:
            raise ValueError(f'Missing or untimed audio: {path}')
        yield {**track, 'rate': 1.0, 'url': SITE + path.relative_to(ROOT).as_posix()}


def recap_list(tracks):
    items = []
    for track in tracks:
        seconds = round(track['seconds'])
        audio = track['url'].removeprefix(SITE)
        title = track['title'].removeprefix('Study Hub audio recap · ')
        items.append(f'<li><a href="{escape(audio)}">{escape(title)}</a> · {seconds // 60}:{seconds % 60:02d} '
                     f'· <a href="{escape(track["guide"])}">Study guide</a></li>')
    return '<details><summary>Study Hub audio recaps</summary><ol>' + ''.join(items) + '</ol></details>'


def encode(ffmpeg, directory, track):
    name = track['id']
    audio = RECAPS / f'{name}.mp3'
    trim = 'silenceremove=start_periods=1:start_duration=0.04:start_threshold=-50dB'
    filters = f'{trim},areverse,{trim},areverse,apad=pad_dur=0.3,loudnorm=I=-18:TP=-2:LRA=7'
    subprocess.run([
        ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(directory / f'{name}.wav'),
        '-af', filters, '-ac', '1', '-ar', '44100', '-b:a', '48k', '-metadata',
        f"title={track['title']}", str(audio),
    ], check=True)
    info = subprocess.run([ffmpeg, '-hide_banner', '-i', str(audio)], capture_output=True, text=True,
                          errors='replace').stderr
    hours, minutes, seconds = re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)', info).groups()
    return {**track, 'seconds': round(3600 * int(hours) + 60 * int(minutes) + float(seconds), 2)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg', required=True)
    parser.add_argument('--voice', default='Microsoft Zira Desktop')
    parser.add_argument('--voice-rate', type=int, default=0)
    args = parser.parse_args()
    source = list(scripts())
    RECAPS.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='study-hub-audio-') as temporary:
        path = Path(temporary)
        for track, narration in source:
            (path / f"{track['id']}.txt").write_text(narration, encoding='utf-8-sig')
        runner = '''$Folder = $env:STUDY_HUB_RECAP_FOLDER
$Voice = $env:STUDY_HUB_RECAP_VOICE
$Rate = [int]$env:STUDY_HUB_RECAP_RATE
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $synth.SelectVoice($Voice)
    $synth.Rate = $Rate
    foreach ($transcript in Get-ChildItem -LiteralPath $Folder -Filter '*.txt') {
        $text = [System.IO.File]::ReadAllText($transcript.FullName)
        $synth.SetOutputToWaveFile([System.IO.Path]::ChangeExtension($transcript.FullName, '.wav'))
        $synth.Speak($text)
        $synth.SetOutputToNull()
    }
} finally {
    $synth.Dispose()
}
'''
        subprocess.run(['powershell.exe', '-NoProfile', '-EncodedCommand',
                        b64encode(runner.encode('utf-16-le')).decode('ascii')], check=True,
                       env={**os.environ, 'STUDY_HUB_RECAP_FOLDER': str(path),
                            'STUDY_HUB_RECAP_VOICE': args.voice, 'STUDY_HUB_RECAP_RATE': str(args.voice_rate)})
        with ThreadPoolExecutor(max_workers=4) as pool:
            manifest = list(pool.map(lambda track: encode(args.ffmpeg, path, track),
                                     (track for track, _ in source)))
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{len(manifest)} recaps; {sum(track["seconds"] for track in manifest) / 60:.1f} minutes at 1×.')


if __name__ == '__main__':
    main()
