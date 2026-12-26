# -*- coding: utf-8 -*-
"""서버 /tmp/smv2 에 패치 v2 패키지·검증 스크립트 업로드 → 실행 → 산출물 내려받기 (라이브 무변경)."""
import os, pathlib, sys
import paramiko

W = pathlib.Path('/workspace/work/paljagyeol/status-map-v2-2026-12-26')
HOST = '49.247.211.241'; USER = 'root'; KEY = os.path.expanduser('~/.ssh/paljagyeol_iwinv')
R = '/tmp/smv2'


def main():
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, username=USER, pkey=paramiko.Ed25519Key.from_private_key_file(KEY), timeout=30, allow_agent=False, look_for_keys=False)
    sftp = c.open_sftp()

    def mk(path):
        try:
            sftp.mkdir(path)
        except IOError:
            pass
    for d in (R, R + '/pkg', R + '/pkg/checkout_v2', R + '/out', R + '/out/pdf'):
        mk(d)
    files = {
        R + '/pkg/checkout_v2/__init__.py': W / 'tests/pkg_v2/checkout/__init__.py',
        R + '/pkg/checkout_v2/latpeed.py': W / 'patched/latpeed.py',
        R + '/pkg/checkout_v2/config.py': W / 'inputs/live_config.py',
        R + '/pkg/checkout_v2/db.py': W / 'inputs/live_db.py',
        R + '/pkg/checkout_v2/alerts.py': W / 'inputs/live_alerts.py',
        R + '/srv_status_map_v2.py': W / 'scripts/srv_status_map_v2.py',
    }
    for remote, local in files.items():
        sftp.put(str(local), remote)
    sftp.close()

    si, so, se = c.exec_command(f'cd {R} && /opt/paljagyeol/venv/bin/python -u {R}/srv_status_map_v2.py; echo "[exit $?]"', timeout=900)
    out = so.read().decode('utf-8', 'replace')
    err = se.read().decode('utf-8', 'replace')
    (W / 'logs/server_v2_run.log').write_text(out + ('\n[stderr]\n' + err if err else ''), encoding='utf-8')
    print(out[-6000:])
    if err.strip():
        print('[stderr]', err[:2000])

    # download outputs
    sftp = c.open_sftp()
    qa = W / 'qa'
    qa.mkdir(exist_ok=True)
    for name in sftp.listdir(R + '/out'):
        remote = R + '/out/' + name
        if name == 'pdf':
            (qa / 'srv').mkdir(exist_ok=True)
            for pn in sftp.listdir(remote):
                sftp.get(remote + '/' + pn, str(qa / 'srv' / pn))
                print('downloaded', pn)
        else:
            sftp.get(remote, str(qa / name))
            print('downloaded', name)
    sftp.close(); c.close()


if __name__ == '__main__':
    main()
