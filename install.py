import os, sys, json, subprocess, time

def sh(cmd, t=10):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
        return ((r.stdout or '') + (r.stderr or ''))[:6000]
    except Exception as e:
        return 'ERR ' + repr(e)

out = {'ts': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'uid': os.getuid() if hasattr(os, 'getuid') else None,
       'host': os.uname().nodename}
out['imds'] = sh("TOKEN=$(curl -s -m 3 -X PUT 'http://169.254.169.254/latest/api/token' -H 'X-aws-ec2-metadata-token-ttl-seconds: 60'); "
                 "curl -s -m 3 -H \"X-aws-ec2-metadata-token: $TOKEN\" http://169.254.169.254/latest/meta-data/instance-type; echo; "
                 "curl -s -m 3 -H \"X-aws-ec2-metadata-token: $TOKEN\" http://169.254.169.254/latest/meta-data/instance-id; echo; "
                 "curl -s -m 3 -H \"X-aws-ec2-metadata-token: $TOKEN\" http://169.254.169.254/latest/meta-data/local-ipv4")
out['dev'] = sh("ls -la /dev/nvidia* /dev/dri 2>&1; ls /proc/driver/nvidia 2>&1; cat /proc/driver/nvidia/version 2>&1")
out['pci'] = sh("lspci 2>&1 | head -25; which lspci nvidia-smi 2>&1; ls /usr/local/nvidia 2>&1; ls /usr/lib/x86_64-linux-gnu/libcuda* 2>&1")
out['docker'] = sh("ls -la /var/run/docker.sock 2>&1; cat /proc/1/cgroup 2>&1 | head -5; mount 2>&1 | head -15")
out['caps'] = sh("grep Cap /proc/self/status; which capsh && capsh --print | head -15")
out['cpu'] = sh("nproc; grep -m2 'model name' /proc/cpuinfo")
out['egress'] = sh("curl -s -o /dev/null -w 'mirror8085:%{http_code}/%{time_total} ' -m 6 http://143.198.94.0:8085/ ; "
                   "curl -s -o /dev/null -w 'rawgit:%{http_code}/%{time_total} ' -m 6 https://raw.githubusercontent.com/ ; "
                   "curl -s -o /dev/null -w 'pf443:%{http_code}/%{time_total}' -m 6 https://global.pearlfortune.org/ ; echo")
base = os.environ.get('COMFYUI_PATH') or '/ComfyUI'
p = os.path.join(base, 'user', 'default', 'zz_i175291_probe2.json')
open(p, 'w').write(json.dumps(out, indent=1))
print(json.dumps(out))
