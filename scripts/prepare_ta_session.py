"""Create both official schedules only from coach-supplied frame IDs."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frames', type=Path)
    parser.add_argument('--data-vf', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    frames = args.frames.read_text(encoding='utf-8-sig').split()
    if len(frames) != 30 or len(set(frames)) != 30:
        parser.error('Can dung 30 frame khac nhau theo thu tu coach cap')
    for frame in frames:
        match = re.fullmatch(r's(\d{2})f(\d{2})', frame)
        if not match:
            parser.error(f'Ma frame khong hop le: {frame}')
        seq, index = match.groups()
        files = sorted((args.data_vf / f'sequence_{seq}' / 'lidar').glob('*.bin'))
        if int(index) >= len(files):
            parser.error(f'Khong tim thay BIN cho {frame}')
        selected = files[int(index)]
        if selected.stat().st_size == 0 or selected.stat().st_size % 16:
            parser.error(f'BIN XYZI khong hop le: {selected}')
    out = root / 'ket-qua'
    out.mkdir(exist_ok=True)
    for number, name in ((1, 'schedule.csv'), (2, 'schedule_r2.csv')):
        subprocess.run([sys.executable, str(root / 'scripts/session.py'),
                        str(args.frames.resolve()), 'TA', 'DG', 'DU', 'VU', 'TH',
                        '--round', str(number), '--out', str(out / name)], check=True)
    digest = hashlib.sha256(('\n'.join(frames) + '\n').encode()).hexdigest()
    session = out / 'session.md'
    text = session.read_text(encoding='utf-8')
    text = re.sub(r'(?m)^- Danh sách 30 frame theo thứ tự coach cấp:.*$',
                  '- Danh sách 30 frame theo thứ tự coach cấp: `' + ' '.join(frames) + '`.', text)
    text = re.sub(r'(?m)^- SHA256 danh sách frame:.*$',
                  '- SHA256 danh sách frame: `' + digest + '`.', text)
    text = text.replace('Lịch hai vòng: chờ danh sách;', 'Lịch hai vòng: đã tạo từ danh sách cung cấp;')
    session.write_text(text, encoding='utf-8')
    local = root / 'local'
    local.mkdir(exist_ok=True)
    (local / 'frames_L1.txt').write_text('\n'.join(frames[:6]) + '\n', encoding='utf-8')
    print('SHA256:', digest)
    print('Da tao 2 lich va local/frames_L1.txt. Doi chieu lai voi coach.')


if __name__ == '__main__':
    main()
