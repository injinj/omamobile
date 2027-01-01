# SPDX-License-Identifier: MIT
"""autorotate holds the accelerometer only while the screen is on and not locked."""
import os
import sys
import tempfile

import autorotate as a

tmp = tempfile.mkdtemp()
os.environ['XDG_STATE_HOME'] = tmp
dpms = os.path.join(tmp, 'class/drm/card0-DSI-1/dpms')


def screen(state):
    os.makedirs(os.path.dirname(dpms), exist_ok=True)
    with open(dpms, 'w') as f:
        f.write(state + '\n')


assert a.screen_off(tmp) is False, 'no DSI connector: on'
screen('On')
assert a.screen_off(tmp) is False
screen('Off')
assert a.screen_off(tmp) is True

real = a.screen_off
a.screen_off = lambda: real(tmp)
calls = []
r = a.Rotator.__new__(a.Rotator)
r.claimed, r.proxy, r.dark = False, True, True
r._call = lambda m: calls.append(m) or True
r._prop = lambda p: 'normal'
r._rotate = lambda o: calls.append(o)

r._update_claim()
assert calls == [], 'started with the screen off'
screen('On')
assert r._screen_tick() is True and calls == ['ClaimAccelerometer', 'normal'], calls
r._screen_tick()
assert len(calls) == 2, 'nothing new while the screen stays on'
screen('Off')
r._screen_tick()
assert calls[2:] == ['ReleaseAccelerometer'] and not r.claimed, calls
lock = a.lock_path()
os.makedirs(os.path.dirname(lock))
open(lock, 'w').close()
screen('On')
r._screen_tick()
assert len(calls) == 3, 'the rotation lock still holds when the screen comes on'
os.remove(lock)
r._update_claim()
assert calls[3:] == ['ClaimAccelerometer', 'normal'], calls
r.claimed, r.proxy = False, False
screen('Off'); r._screen_tick(); screen('On'); r._screen_tick()
assert len(calls) == 5, 'no call while the proxy is away'
sys.exit(0)
