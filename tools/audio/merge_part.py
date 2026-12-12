"""Merge a sound helper's delivery into the game's audio manifest and credits.

    python3 -I tools/audio/merge_part.py <manifest_part.json> <credits_part.md>

Every id in the part replaces (or adds) that id in public/audio/manifest.json;
the credits section is appended to AUDIO_CREDITS.md unless its first heading
is already there. Each listed file must exist under public/audio/."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MAN = os.path.join(ROOT, 'public', 'audio', 'manifest.json')
CRED = os.path.join(ROOT, 'AUDIO_CREDITS.md')


def main(part_path, credits_path):
    part = json.load(open(part_path))
    man = json.load(open(MAN))
    missing = []
    for sid, entries in part.items():
        for e in entries:
            f = os.path.join(ROOT, 'public', 'audio', e['file'] + '.mp3')
            if not os.path.exists(f):
                missing.append(e['file'])
            if not e.get('license') or not e.get('source_url'):
                raise SystemExit(f'{sid}: entry without license/source: {e}')
    if missing:
        raise SystemExit('missing files: ' + ', '.join(missing))
    replaced = [s for s in part if s in man]
    man.update(part)
    with open(MAN, 'w') as fh:
        fh.write(json.dumps(man, indent=2) + '\n')
    cred = open(credits_path, encoding='utf-8').read().strip()
    head = cred.splitlines()[0].strip()
    have = open(CRED, encoding='utf-8').read()
    i = have.find('\n' + head + '\n')
    if i >= 0:
        # a newer delivery of the same batch: replace its section
        j = have.find('\n## ', i + len(head) + 2)
        have = have[:i] + '\n' + cred + '\n' + (have[j:] if j >= 0 else '')
        print('credits section replaced:', head)
    else:
        have = have.rstrip('\n') + '\n\n' + cred + '\n'
        print('credits appended:', head)
    with open(CRED, 'w', encoding='utf-8') as fh:
        fh.write(have)
    print(f'manifest: {len(part)} ids merged ({len(replaced)} replaced), {len(man)} ids total')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
