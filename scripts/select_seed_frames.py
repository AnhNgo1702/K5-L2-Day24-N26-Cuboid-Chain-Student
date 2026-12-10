"""Coach-approved stratified selection: six frames per sequence, reproducible SHA256 ranking."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-vf', type=Path, required=True)
    parser.add_argument('--seed', default='D20-AI20K')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    local = root / 'local'
    local.mkdir(exist_ok=True)
    selected, mapping = [], []
    for seq in range(1, 6):
        files = sorted((args.data_vf / f'sequence_{seq:02d}' / 'lidar').glob('*.bin'))
        if not 6 <= len(files) <= 100:
            parser.error(f'sequence_{seq:02d}: expected 6..100 BIN files')
        candidates = [(f's{seq:02d}f{i:02d}', path) for i, path in enumerate(files)]
        chosen = sorted(sorted(candidates, key=lambda item:
            hashlib.sha256((args.seed + '|' + item[0]).encode('utf-8')).digest())[:6])
        for frame, path in chosen:
            if path.stat().st_size == 0 or path.stat().st_size % 16:
                parser.error(f'Invalid XYZI BIN: {path}')
            selected.append(frame)
            mapping.append((f'L{seq}', frame, path.name))
        (local / f'frames_L{seq}.txt').write_bytes(('\n'.join(f for f, _ in chosen) + '\n').encode())
    payload = ('\n'.join(selected) + '\n').encode('utf-8')
    (local / 'frames.txt').write_bytes(payload)
    with (local / 'frame_mapping.csv').open('w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(('lat', 'frame', 'lidar_filename'))
        writer.writerows(mapping)
    metadata = dict(seed=args.seed, algorithm='SHA256(UTF8(seed + "|" + frame_id)), ascending digest; pick 6 per sequence; output ascending frame ID',
                    assignment='L1..L5 correspond to sequence_01..sequence_05',
                    approval='User reports coach approved self-selection on 2026-12-10',
                    sha256=hashlib.sha256(payload).hexdigest(), frames=selected)
    (root / 'ket-qua/frame_selection.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
