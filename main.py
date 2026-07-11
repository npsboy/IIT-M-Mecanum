"""
Firmware that runs ON the Pico WH itself (flash via Thonny/rshell as main.py).
Not executed on this PC -- kept here so the robot's control logic is
version-controlled alongside human_tracker.py, which talks to it over HTTP.
"""

import network
import socket
import select
import time
import random
import machine
from machine import Pin, PWM

led = Pin('LED', Pin.OUT)
led.on()

# Motor A - Front Right
en_a = PWM(Pin(21))
motor_a_fwd = Pin(20, Pin.OUT)
motor_a_bwd = Pin(19, Pin.OUT)

# Motor B - Back Right
en_b = PWM(Pin(6))
motor_b_fwd = Pin(7, Pin.OUT)
motor_b_bwd = Pin(8, Pin.OUT)

# Motor C - Front Left
en_c = PWM(Pin(16))
motor_c_fwd = Pin(18, Pin.OUT)
motor_c_bwd = Pin(22, Pin.OUT)

# Motor D - Back Left
en_d = PWM(Pin(11))
motor_d_fwd = Pin(9, Pin.OUT)
motor_d_bwd = Pin(10, Pin.OUT)

for pwm in (en_a, en_b, en_c, en_d):
    pwm.freq(1000)

# Wi-Fi credentials
ssid = 'AndroidAP_1714'
password = '56004000'

def motor_a(speed=65535, forward=True):
    en_a.duty_u16(speed)
    motor_a_fwd.value(1 if forward else 0)
    motor_a_bwd.value(0 if forward else 1)

def motor_b(speed=65535, forward=True):
    en_b.duty_u16(speed)
    motor_b_fwd.value(1 if forward else 0)
    motor_b_bwd.value(0 if forward else 1)

def motor_c(speed=65535, forward=True):
    en_c.duty_u16(speed)
    motor_c_fwd.value(1 if forward else 0)
    motor_c_bwd.value(0 if forward else 1)

def motor_d(speed=65535, forward=True):
    en_d.duty_u16(speed)
    motor_d_fwd.value(1 if forward else 0)
    motor_d_bwd.value(0 if forward else 1)

def stop_all():
    en_a.duty_u16(0)
    en_b.duty_u16(0)
    en_c.duty_u16(0)
    en_d.duty_u16(0)

def move_forward(speed=65535):
    motor_a(speed=speed, forward=True)
    motor_b(speed=speed, forward=True)
    motor_c(speed=speed, forward=True)
    motor_d(speed=speed, forward=True)

def move_backward(speed=65535):
    motor_a(speed=speed, forward=False)
    motor_b(speed=speed, forward=False)
    motor_c(speed=speed, forward=False)
    motor_d(speed=speed, forward=False)

def move_stop(speed=65535):
    stop_all()

def move_right(speed=65535):
    motor_a(speed=speed, forward=True)
    motor_b(speed=speed, forward=False)
    motor_c(speed=speed, forward=True)
    motor_d(speed=speed, forward=False)

def move_left(speed=65535):
    motor_a(speed=speed, forward=False)
    motor_b(speed=speed, forward=True)
    motor_c(speed=speed, forward=False)
    motor_d(speed=speed, forward=True)

def strafe_left(speed=65535):
    motor_a(speed=speed, forward=True)
    motor_b(speed=speed, forward=False)
    motor_c(speed=speed, forward=False)
    motor_d(speed=speed, forward=True)

def strafe_right(speed=65535):
    motor_a(speed=speed, forward=False)
    motor_b(speed=speed, forward=True)
    motor_c(speed=speed, forward=True)
    motor_d(speed=speed, forward=False)

def forward_left_diagonal(speed=65535):
    motor_a(speed=speed, forward=True)
    en_b.duty_u16(0)
    en_c.duty_u16(0)
    motor_d(speed=speed, forward=True)

def forward_right_diagonal(speed=65535):
    en_a.duty_u16(0)
    motor_b(speed=speed, forward=True)
    motor_c(speed=speed, forward=True)
    en_d.duty_u16(0)

def backward_left_diagonal(speed=65535):
    en_a.duty_u16(0)
    motor_b(speed=speed, forward=False)
    motor_c(speed=speed, forward=False)
    en_d.duty_u16(0)

def backward_right_diagonal(speed=65535):
    motor_a(speed=speed, forward=False)
    en_b.duty_u16(0)
    en_c.duty_u16(0)
    motor_d(speed=speed, forward=False)

move_stop()

def webpage(random_value, state):
    html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
          <meta charset="UTF-8">
          <title>ROBOSOCCER 3.0 - PICO WH Mecanum Robot Control</title>
          <style>
            * {
              user-select: none;
              -webkit-user-select: none;
              -moz-user-select: none;
              -ms-user-select: none;
            }

            body {
              display: flex;
              flex-direction: column;
              align-items: center;
              justify-content: center;
              height: 80vh;
              margin: 0;
              background-color: white;
              font-family: sans-serif;
            }

            .main-grid {
              display: grid;
              grid-template-columns: 100px 100px 100px;
              grid-template-rows: 100px 100px 100px;
              gap: 20px;
              margin-bottom: 50px;
            }

            .button {
              width: 100px;
              height: 100px;
              border: none;
              border-radius: 20px;
              font-size: 14px;
              font-weight: bold;
              color: black;
              display: flex;
              align-items: center;
              justify-content: center;
              text-align: center;
              cursor: pointer;
              touch-action: none;
              -webkit-tap-highlight-color: transparent;
              outline: none;
            }

            .button:focus {
              outline: none;
            }

            .rotate-text {
              transform: rotate(90deg);
            }

            .red { background-color: #ff3b30; }
            .blue { background-color: #00cfff; }
            .green { background-color: #73e04d; }
            .orange { background-color: #fbbd3c; }

            .diagonal-grid {
              display: grid;
              grid-template-columns: repeat(3, 100px);
              grid-template-rows: repeat(2, 100px);
              gap: 20px;
            }
          </style>
        </head>
        <body>
        <h2 style="margin-top: 5px;">ROBOSOCCER 3.0</h2>
        <h4 style="color: #404040;">PICO WH Mecanum Robot - Aditya Rao</h4>

          <div class="main-grid">
            <div></div>
            <button class="button blue rotate-text" data-cmd="left">LEFT</button>
            <div></div>

            <button class="button red rotate-text" data-cmd="backward">BACKWARD</button>
            <div></div>
            <button class="button red rotate-text" data-cmd="forward">FORWARD</button>

            <div></div>
            <button class="button blue rotate-text" data-cmd="right">RIGHT</button>
            <div></div>
          </div>

          <div class="diagonal-grid">
            <button class="button green rotate-text" data-cmd="back_left">BACK LEFT<br>DIAGONAL</button>
            <button class="button orange rotate-text" data-cmd="strafe_left">STRAFE LEFT</button>
            <button class="button green rotate-text" data-cmd="front_left">FRONT LEFT<br>DIAGONAL</button>

            <button class="button green rotate-text" data-cmd="back_right">BACK RIGHT<br>DIAGONAL</button>
            <button class="button orange rotate-text" data-cmd="strafe_right">STRAFE RIGHT</button>
            <button class="button green rotate-text" data-cmd="front_right">FRONT RIGHT<br>DIAGONAL</button>
          </div>

          <script>
            // The robot cuts its motors if it hears nothing for DEADMAN_MS, so a
            // held button must keep re-announcing itself.
            const HEARTBEAT_MS = 100;

            let heartbeat = null;
            let activeCmd = null;

            // A stalled motor can sag the shared power rail enough to glitch the
            // Wi-Fi link, so requests occasionally arrive out of order. Tagging
            // each one with an increasing seq lets the robot drop a straggler
            // that shows up after a newer command (e.g. a stale /forward that
            // lands after /stop) instead of acting on it.
            let seq = 0;

            function send(cmd) {
              seq += 1;
              fetch("/" + cmd + "?seq=" + seq).catch(() => {});
            }

            function startHold(event) {
              const cmd = event.currentTarget.dataset.cmd;
              if (!cmd) return;
              event.preventDefault();

              // Capture guarantees we get the pointerup even if the finger
              // slides off the button before lifting.
              try {
                event.currentTarget.setPointerCapture(event.pointerId);
              } catch (err) {}

              endHold();
              activeCmd = cmd;
              send(cmd);
              heartbeat = setInterval(() => send(cmd), HEARTBEAT_MS);
            }

            function endHold() {
              if (heartbeat !== null) {
                clearInterval(heartbeat);
                heartbeat = null;
              }
              if (activeCmd !== null) {
                activeCmd = null;
                send("stop");
              }
            }

            for (const btn of document.querySelectorAll(".button[data-cmd]")) {
              btn.addEventListener("pointerdown", startHold);
            }

            // pointercancel fires when the browser or OS steals the gesture;
            // blur and visibilitychange cover the phone-call / home-button case.
            window.addEventListener("pointerup", endHold);
            window.addEventListener("pointercancel", endHold);
            window.addEventListener("blur", endHold);
            document.addEventListener("visibilitychange", () => {
              if (document.hidden) endHold();
            });
            window.addEventListener("contextmenu", e => e.preventDefault());
          </script>

        </body>
        </html>
    """
    return html


wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.config(pm=0xa11140)  # disable Wi-Fi power-saving; default sleep drops the link after idle

# Resets the board if it ever stalls (e.g. wedged in a reconnect retry or a
# socket call that doesn't return) instead of leaving the robot silently dead
# until someone power-cycles it. Created before the first connect attempt so
# wifi_connect's retry loop can feed it too.
wdt = machine.WDT(timeout=8000)


def wifi_connect(retries=10):
    # Reused for both the initial connect and any later reconnect after a drop.
    wlan.connect(ssid, password)
    timeout = retries
    while timeout > 0:
        wdt.feed()
        if wlan.status() >= 3:
            return True
        timeout -= 1
        print('Waiting for RoboSoccer Wi-Fi connection...')
        time.sleep(1)
    return wlan.status() == 3


if not wifi_connect():
    raise RuntimeError('Failed to connect to RoboSoccer WiFi')
print('Connected to WiFi')
print('IP:', wlan.ifconfig()[0])

s = None
poller = select.poll()


def start_server():
    # Rebuilds the listening socket; called at boot and again after every
    # reconnect since a dropped link can leave the old socket unusable.
    global s
    if s is not None:
        try:
            poller.unregister(s)
        except (ValueError, OSError):
            pass
        try:
            s.close()
        except OSError:
            pass
    addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(5)
    s.setblocking(False)
    poller.register(s, select.POLLIN)
    print('Listening on', addr)


start_server()

# Motors latch until told otherwise, so a lost /stop would run the car away.
# Instead they expire: the browser re-sends the held command every 100ms and
# anything older than DEADMAN_MS cuts power. Keep this well above the
# heartbeat interval or normal Wi-Fi jitter will make the car stutter.
DEADMAN_MS = 250

MOTIONS = {
    '/forward': (move_forward, 'Moving Forward'),
    '/backward': (move_backward, 'Moving Backward'),
    '/left': (move_left, 'Turning Left'),
    '/right': (move_right, 'Turning Right'),
    '/strafe_left': (strafe_left, 'Strafing Left'),
    '/strafe_right': (strafe_right, 'Strafing Right'),
    '/front_left': (forward_left_diagonal, 'FWD Left Diagonal'),
    '/front_right': (forward_right_diagonal, 'FWD Right Diagonal'),
    '/back_left': (backward_left_diagonal, 'BKWD Left Diagonal'),
    '/back_right': (backward_right_diagonal, 'BKWD Right Diagonal'),
}

NO_CONTENT = 'HTTP/1.0 204 No Content\r\n\r\n'

state = "OFF"
reported_state = None
random_value = 0
last_cmd_ms = time.ticks_ms()
motors_active = False
last_seq = -1
last_wifi_check_ms = time.ticks_ms()
WIFI_CHECK_MS = 2000  # how often to poll link health between reconnect attempts

try:
    while True:
        wdt.feed()

        if motors_active and time.ticks_diff(time.ticks_ms(), last_cmd_ms) > DEADMAN_MS:
            stop_all()
            motors_active = False
            state = 'Deadman stop'

        if time.ticks_diff(time.ticks_ms(), last_wifi_check_ms) > WIFI_CHECK_MS:
            last_wifi_check_ms = time.ticks_ms()
            if not wlan.isconnected():
                # Dropped link: motors must not keep running unsupervised while
                # we're blind to incoming /stop commands.
                stop_all()
                motors_active = False
                state = 'WiFi lost - reconnecting'
                print(state)
                if wifi_connect():
                    print('Reconnected. IP:', wlan.ifconfig()[0])
                    start_server()
                    state = 'WiFi reconnected'
                else:
                    print('Reconnect attempt failed, will retry')
                wdt.feed()

        if state != reported_state:
            print(state)
            reported_state = state

        if not poller.poll(50):
            continue

        conn = None
        try:
            conn, client = s.accept()
            conn.settimeout(1.0)
            request = str(conn.recv(1024))

            try:
                path = request.split(' ')[1]
            except IndexError:
                path = '/'

            path, _, query = path.partition('?')
            seq = None
            speed = 65535
            for kv in query.split('&'):
                if kv.startswith('seq='):
                    try:
                        seq = int(kv[4:])
                    except ValueError:
                        seq = None
                elif kv.startswith('speed='):
                    try:
                        # Clamp to duty_u16's valid range -- a bad/missing value
                        # must not crash the request handler mid-motion.
                        speed = max(0, min(65535, int(kv[6:])))
                    except ValueError:
                        speed = 65535

            # A request that arrives with a seq at or below one we've already
            # acted on is a straggler that got delayed behind a newer command
            # (see the JS comment above) - ignore the action, just ack it.
            stale = seq is not None and seq <= last_seq
            if seq is not None and not stale:
                last_seq = seq

            if stale:
                conn.send(NO_CONTENT)
            elif path in MOTIONS:
                motion, state = MOTIONS[path]
                motion(speed)
                last_cmd_ms = time.ticks_ms()
                motors_active = True
                conn.send(NO_CONTENT)
            elif path == '/stop':
                move_stop()
                motors_active = False
                state = 'Stopped'
                conn.send(NO_CONTENT)
            elif path == '/lighton':
                led.value(1)
                state = 'LED ON'
                conn.send(NO_CONTENT)
            elif path == '/lightoff':
                led.value(0)
                state = 'LED OFF'
                conn.send(NO_CONTENT)
            elif path == '/value':
                random_value = random.randint(10, 20)
                conn.send(NO_CONTENT)
            else:
                conn.send('HTTP/1.0 200 OK\r\nContent-type: text/html\r\n\r\n')
                conn.send(webpage(random_value, state).encode())

        except Exception as e:
            # Unknown state is unsafe state.
            print("Error:", e)
            stop_all()
            motors_active = False
        finally:
            if conn:
                conn.close()

finally:
    stop_all()
    print("Motors off")
