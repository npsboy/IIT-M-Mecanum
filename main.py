import network
import socket
import time
import random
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
motor_c_bwd = Pin(17, Pin.OUT)

# Motor D - Back Left
en_d = PWM(Pin(11))
motor_d_fwd = Pin(9, Pin.OUT)
motor_d_bwd = Pin(10, Pin.OUT)

for pwm in (en_a, en_b, en_c, en_d):
    pwm.freq(1000)

# Wi-Fi credentials
ssid = 'Nokia Maggi'
password = '8296255533'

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

def move_forward():
    print("Moving forward")
    motor_a(forward=True)
    motor_b(forward=True)
    motor_c(forward=True)
    motor_d(forward=True)

def move_backward():
    print("Moving backward")
    motor_a(forward=False)
    motor_b(forward=False)
    motor_c(forward=False)
    motor_d(forward=False)

def move_stop():
    print("Stopping")
    stop_all()

def move_right():
    print("Turning right")
    motor_a(forward=True)
    motor_b(forward=False)
    motor_c(forward=True)
    motor_d(forward=False)

def move_left():
    print("Turning left")
    motor_a(forward=False)
    motor_b(forward=True)
    motor_c(forward=False)
    motor_d(forward=True)

def strafe_left():
    motor_a(forward=True)
    motor_b(forward=False)
    motor_c(forward=False)
    motor_d(forward=True)

def strafe_right():
    motor_a(forward=False)
    motor_b(forward=True)
    motor_c(forward=True)
    motor_d(forward=False)

def forward_left_diagonal():
    motor_a(forward=True)
    en_b.duty_u16(0)
    en_c.duty_u16(0)
    motor_d(forward=True)

def forward_right_diagonal():
    en_a.duty_u16(0)
    motor_b(forward=True)
    motor_c(forward=True)
    en_d.duty_u16(0)

def backward_left_diagonal():
    en_a.duty_u16(0)
    motor_b(forward=False)
    motor_c(forward=False)
    en_d.duty_u16(0)

def backward_right_diagonal():
    motor_a(forward=False)
    en_b.duty_u16(0)
    en_c.duty_u16(0)
    motor_d(forward=False)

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
              touch-action: manipulation;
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
            <button class="button blue rotate-text" ontouchstart="sendCommand('left')" ontouchend="sendCommand('stop')">LEFT</button>
            <div></div>

            <button class="button red rotate-text" ontouchstart="sendCommand('backward')" ontouchend="sendCommand('stop')">BACKWARD</button>
            <div></div>
            <button class="button red rotate-text" ontouchstart="sendCommand('forward')" ontouchend="sendCommand('stop')">FORWARD</button>

            <div></div>
            <button class="button blue rotate-text" ontouchstart="sendCommand('right')" ontouchend="sendCommand('stop')">RIGHT</button>
            <div></div>
          </div>

          <div class="diagonal-grid">
            <button class="button green rotate-text" ontouchstart="sendCommand('back_left')" ontouchend="sendCommand('stop')">BACK LEFT<br>DIAGONAL</button>
            <button class="button orange rotate-text" ontouchstart="sendCommand('strafe_left')" ontouchend="sendCommand('stop')">STRAFE LEFT</button>
            <button class="button green rotate-text" ontouchstart="sendCommand('front_left')" ontouchend="sendCommand('stop')">FRONT LEFT<br>DIAGONAL</button>

            <button class="button green rotate-text" ontouchstart="sendCommand('back_right')" ontouchend="sendCommand('stop')">BACK RIGHT<br>DIAGONAL</button>
            <button class="button orange rotate-text" ontouchstart="sendCommand('strafe_right')" ontouchend="sendCommand('stop')">STRAFE RIGHT</button>
            <button class="button green rotate-text" ontouchstart="sendCommand('front_right')" ontouchend="sendCommand('stop')">FRONT RIGHT<br>DIAGONAL</button>
          </div>

          <script>
            function sendCommand(cmd) {
              fetch("/" + cmd)
                .catch(error => console.error("Failed to send command:", error));
            }
          </script>

        </body>
        </html>
    """
    return html


wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(ssid, password)

timeout = 10
while timeout > 0:
    if wlan.status() >= 3:
        break
    timeout -= 1
    print('Waiting for RoboSoccer Wi-Fi connection...')
    time.sleep(1)

if wlan.status() != 3:
    raise RuntimeError('Failed to connect to RoboSoccer WiFi')
else:
    print('Connected to WiFi')
    print('IP:', wlan.ifconfig()[0])

addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(addr)
s.listen(1)
print('Listening on', addr)

state = "OFF"
random_value = 0

while True:
    try:
        conn, addr = s.accept()
        print('Got a connection from', addr)

        request = conn.recv(1024)
        request = str(request)
        print("Request:", request)

        try:
            path = request.split(' ')[1]
        except IndexError:
            path = '/'

        if path == '/lighton':
            led.value(1)
            state = 'LED ON'
        elif path == '/lightoff':
            led.value(0)
            state = 'LED OFF'
        elif path == '/forward':
            move_forward()
            state = 'Moving Forward'
        elif path == '/backward':
            move_backward()
            state = 'Moving Backward'
        elif path == '/left':
            move_left()
            state = 'Turning Left'
        elif path == '/right':
            move_right()
            state = 'Turning Right'
        elif path == '/strafe_left':
            strafe_left()
            state = 'Strafing Left'
        elif path == '/strafe_right':
            strafe_right()
            state = 'Strafing Right'
        elif path == '/front_left':
            forward_left_diagonal()
            state = 'FWD Left Diagonal'
        elif path == '/front_right':
            forward_right_diagonal()
            state = 'FWD Right Diagonal'
        elif path == '/back_left':
            backward_left_diagonal()
            state = 'BKWD Left Diagonal'
        elif path == '/back_right':
            backward_right_diagonal()
            state = 'BKWD Right Diagonal'
        elif path == '/stop':
            move_stop()
            state = 'Stopped'
        elif path == '/value':
            random_value = random.randint(10, 20)

        response = webpage(random_value, state)

        conn.send('HTTP/1.0 200 OK\r\nContent-type: text/html\r\n\r\n')
        conn.send(response.encode())
        conn.close()

    except OSError as e:
        print("Error:", e)
        conn.close()
