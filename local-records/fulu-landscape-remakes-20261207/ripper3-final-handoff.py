"""Finish the last title on Ripper3 while the Mac drains its current shot."""
import os
import subprocess
import time

from production import COMPUTE, ROOT, TRACKS, folder, read, ripper3, verify_guide, verify_render, write


def main():
    lease = os.environ['COMPUTE_RESERVATION']
    subprocess.run(['node', str(COMPUTE/'compute-control.js'), 'check', lease], check=True)
    track = ROOT/'11'
    assigned = track/'audio-assigned.json'
    held = track/'audio-ripper3-handoff.json'
    state = track/'ripper3-handoff.json'
    if held.exists():
        raise RuntimeError(f'A handoff is already holding {held}')
    assigned.rename(held)
    try:
        time.sleep(3)
        mac = read(ROOT/'assigned-hosts.json')['mac']
        in_flight = mac.get('shot') if mac.get('album') == 11 else None
        pending = [shot for shot in TRACKS[11] if not (folder(shot)/'completed.json').exists()]
        pending.sort(key=lambda shot: shot['index'] == in_flight)
        done = []
        for shot in pending:
            loc = folder(shot)
            if shot['index'] == in_flight:
                while True:
                    mac = read(ROOT/'assigned-hosts.json')['mac']
                    if mac.get('album') != 11 or mac.get('shot') != in_flight:
                        break
                    time.sleep(3)
            if (loc/'completed.json').exists():
                continue
            if not verify_guide(shot['guide']):
                raise RuntimeError(f'Missing verified guide for shot {shot["index"]}')
            if (loc/'render').exists():
                (loc/'render').rename(loc/f'render-before-handoff-{time.time_ns()}')
            write(state, {'state':'rendering', 'host':'ripper3', 'shot':shot['index'],
                          'mac_in_flight':in_flight, 'completed_on_ripper3':done})
            started = time.monotonic()
            ripper3(shot)
            verify_render(shot)
            write(loc/'completed.json', {'host':'ripper3', 'elapsed_seconds':round(time.monotonic()-started, 2)})
            done.append(shot['index'])
            print(f'RENDERED ripper3 11/{shot["index"]:03d}', flush=True)
        write(state, {'state':'rendered', 'host':'ripper3', 'completed_on_ripper3':done})
    except Exception as error:
        write(state, {'state':'returned to Mac', 'reason':str(error)})
        raise
    finally:
        held.rename(assigned)


if __name__ == '__main__':
    main()
