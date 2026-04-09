from interception import ffi, lib
from interception.utils import raise_process_priority
import vgamepad as vg
import time
import threading
import os
import psutil

from config import *
from scancodes import *
from utils import *
from macros import Macros
from security import run_security_checks

run_security_checks()

paused = [True]  # Usamos una lista para poder pasar la referencia
gamepad = vg.VX360Gamepad()
p_key_pressed = False
last_mouse_move_time = time.time()
sensitivity = 1.05  # sensitivity tests

class SCANCODE:
    RSHIFT = 0x36
    ESC = 0x01
    CTRL = 0x1D
    ALT = 0x38
    DEL = 0x53
    P = 0x19

def set_high_priority():
    p = psutil.Process(os.getpid())
    try:
        p.nice(psutil.HIGH_PRIORITY_CLASS)  # En Windows
    except AttributeError:
        p.nice(19)  # En sistemas Unix (Linux, macOS)

def toggle_pause(context):
    global paused
    paused[0] = not paused[0]  # Usamos la referencia a la lista
    
    # Resetear todos los inputs del gamepad al pausar
    gamepad.left_joystick_float(x_value_float=0.0, y_value_float=0.0)
    gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
    gamepad.left_trigger(value=0)
    gamepad.right_trigger(value=0)
    
    # Soltar todos los botones
    for button in vg.XUSB_BUTTON:
        gamepad.release_button(button)
    
    gamepad.update()

    if paused[0]:
        lib.interception_set_filter(context, lib.interception_is_keyboard, lib.INTERCEPTION_FILTER_KEY_ALL)
        lib.interception_set_filter(context, lib.interception_is_mouse, lib.INTERCEPTION_FILTER_MOUSE_NONE)
    else:
        lib.interception_set_filter(context, lib.interception_is_mouse, lib.INTERCEPTION_FILTER_MOUSE_ALL)
        lib.interception_set_filter(context, lib.interception_is_keyboard, lib.INTERCEPTION_FILTER_KEY_ALL)

    print("Paused" if paused[0] else "Unpaused")

def monitor_mouse_inactivity():
    global last_mouse_move_time
    while True:
        current_time = time.time()
        if current_time - last_mouse_move_time > 0.002:  # 2ms timeout for no mouse movement
            gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
            gamepad.update()
        time.sleep(0.002)

def main():
    global paused, p_key_pressed, last_mouse_move_time
    raise_process_priority()
    
    # ================= LOAD CONFIG ================= #
    configObj = Config()                        
    configObj.load()                            
    config = configObj.get()                    
    joycfg = config['JOYSTICK']

    scaling_factor_x = float(joycfg.get('scaling_factor_x', 17))
    scaling_factor_y = float(joycfg.get('scaling_factor_y', 14))
    smoothing_enabled = int(joycfg.get('smoothing_enabled', '1'))
    smoothing_factor = int(joycfg.get('smoothing_factor', '5'))
    if smoothing_factor < 1:
        smoothing_factor = 1

    # Añadir el nuevo límite del stick derecho
    stick_max_limit = float(joycfg.get('stick_max_limit', 1.0))  # Valor por defecto 1.0

    sensitivity_toggle_key = 0x3B  # Código de escaneo directo para F1
    double_y_key = KEY_NAME_TO_SCANCODE[joycfg['double_y_key']]

    # Load the excluded (allowed) keys
    excluded_scancodes = configObj.get_excluded_scancodes(KEY_NAME_TO_SCANCODE)

    KEY_TO_BUTTON = {}
    for button_name, key_names in config['KEY_MAPPINGS'].items():
        key_list = key_names.split(", ")
        for key_name in key_list:
            if key_name in KEY_NAME_TO_SCANCODE:
                scancode = KEY_NAME_TO_SCANCODE[key_name]
                button = getattr(vg.XUSB_BUTTON, f"XUSB_GAMEPAD_{button_name.upper()}")
                KEY_TO_BUTTON[scancode] = button

    MOVEMENT_KEYS = {
        0x11: (0, 1.0),  # W
        0x1F: (0, -1.0),  # S
        0x20: (1, 1.0),  # D
        0x1E: (1, -1.0)  # A
    }
    # ================= END LOAD CONFIG ================= #

    # ================= INICIALIZAR MACROS ================= #
    macros = Macros(gamepad, config, KEY_NAME_TO_SCANCODE, paused)
    macros.start_macros()

    context = lib.interception_create_context()

    lib.interception_set_filter(context, lib.interception_is_keyboard, lib.INTERCEPTION_FILTER_KEY_ALL)
    lib.interception_set_filter(context, lib.interception_is_mouse, lib.INTERCEPTION_FILTER_MOUSE_NONE)

    stroke = ffi.new('InterceptionKeyStroke *')
    mouse_state = ffi.new('InterceptionMouseStroke *')

    active_keys = set()
    last_movements_x = []
    last_movements_y = []

    threading.Thread(target=monitor_mouse_inactivity, daemon=True).start()

    def update_joystick():
        x = sum(MOVEMENT_KEYS[key][1] for key in active_keys if MOVEMENT_KEYS[key][0] == 1)
        y = sum(MOVEMENT_KEYS[key][1] for key in active_keys if MOVEMENT_KEYS[key][0] == 0)
        
        # El stick izquierdo NO tiene límite
        gamepad.left_joystick_float(x_value_float=x, y_value_float=y)
        gamepad.update()

    print(f"""
    [ remapper ]

        - Right Shift: Unpause/pause
        - P: Panic Quit
        - {joycfg['sensitivity_toggle_key']}: Toggle sensitivity (Current: {'HIGH' if macros.current_sensitivity == macros.sensitivity_high else 'NORMAL'})
        - {joycfg['double_y_key']}: Toggle double press Y (YY) macro
          """)
    
    while True:
        device = lib.interception_wait(context)

        if lib.interception_is_keyboard(device):
            lib.interception_receive(context, device, stroke, 1)
            
            if stroke.code == SCANCODE.RSHIFT and stroke.state == lib.INTERCEPTION_KEY_DOWN:
                if not p_key_pressed:
                    toggle_pause(context)
                    p_key_pressed = True
            elif stroke.code == SCANCODE.RSHIFT and stroke.state == lib.INTERCEPTION_KEY_UP:
                p_key_pressed = False
            
            if paused[0]:
                lib.interception_send(context, device, stroke, 1)
                continue
            
            if stroke.code == SCANCODE.P and stroke.state == lib.INTERCEPTION_KEY_DOWN:
                break
            
            # Skip blocking for excluded (allowed) keys
            if stroke.code in excluded_scancodes:
                print(f"Allowed key: {stroke.code}")
                lib.interception_send(context, device, stroke, 1)
                continue
            
            if stroke.code in KEY_TO_BUTTON:
                button = KEY_TO_BUTTON[stroke.code]
                if stroke.state == lib.INTERCEPTION_KEY_DOWN:
                    gamepad.press_button(button)
                elif stroke.state == lib.INTERCEPTION_KEY_UP:
                    gamepad.release_button(button)
                gamepad.update()

            if stroke.code in MOVEMENT_KEYS:
                if stroke.state == lib.INTERCEPTION_KEY_DOWN:
                    active_keys.add(stroke.code)
                elif stroke.state == lib.INTERCEPTION_KEY_UP:
                    active_keys.discard(stroke.code)
                update_joystick()

            if stroke.code == sensitivity_toggle_key and stroke.state == lib.INTERCEPTION_KEY_DOWN:
                macros.toggle_sensitivity()
                print(f"Sensitivity {'HIGH' if macros.current_sensitivity == macros.sensitivity_high else 'NORMAL'}")

            if stroke.code == double_y_key:
                if stroke.state == lib.INTERCEPTION_KEY_DOWN:
                    macros.toggle_double_y(True)
                elif stroke.state == lib.INTERCEPTION_KEY_UP:
                    macros.toggle_double_y(False)

        current_time = time.time()
        if current_time - last_mouse_move_time > 0.01:  # 10ms timeout for no mouse movement
            gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
            gamepad.update()

        if lib.interception_is_mouse(device):
            lib.interception_receive(context, device, mouse_state, 1)
            if not paused[0]:
                rjoystick_x = (mouse_state.x / scaling_factor_x) * float(joycfg['sensitivity_x'])
                rjoystick_y = (mouse_state.y / scaling_factor_y) * float(joycfg['sensitivity_y'])

                # Limitar solo el stick derecho
                rjoystick_x = max(min(rjoystick_x, stick_max_limit), -stick_max_limit)
                rjoystick_y = max(min(rjoystick_y, stick_max_limit), -stick_max_limit)

                if smoothing_enabled:
                    last_movements_x.append(rjoystick_x)
                    last_movements_y.append(rjoystick_y)

                    if len(last_movements_x) > smoothing_factor:
                        last_movements_x.pop(0)
                    if len(last_movements_y) > smoothing_factor:
                        last_movements_y.pop(0)

                    smoothed_rjoystick_x = sum(last_movements_x) / len(last_movements_x)
                    smoothed_rjoystick_y = sum(last_movements_y) / len(last_movements_y)
                else:
                    smoothed_rjoystick_x = rjoystick_x
                    smoothed_rjoystick_y = rjoystick_y

                gamepad.right_joystick_float(x_value_float=smoothed_rjoystick_x, y_value_float=-smoothed_rjoystick_y)
                last_mouse_move_time = time.time()

                if mouse_state.state & 0x01:  # Left button down
                    macros.update_button_states(left_trigger=macros.left_trigger_pressed, right_trigger=True)
                elif mouse_state.state & 0x02:  # Left button up
                    macros.update_button_states(left_trigger=macros.left_trigger_pressed, right_trigger=False)
                if mouse_state.state & 0x04:  # Right button down
                    macros.update_button_states(left_trigger=True, right_trigger=macros.right_trigger_pressed)
                elif mouse_state.state & 0x08:  # Right button up
                    macros.update_button_states(left_trigger=False, right_trigger=macros.right_trigger_pressed)

                gamepad.left_trigger(value=255 if macros.left_trigger_pressed else 0)
                gamepad.right_trigger(value=255 if macros.right_trigger_pressed else 0)
                
                gamepad.update()

    lib.interception_destroy_context(context)

if __name__ == '__main__':
    os.system('cls')
    os.system(f'title {random_title()}')

    set_high_priority()  # <--- Aumentar la prioridad del proceso

    main()
