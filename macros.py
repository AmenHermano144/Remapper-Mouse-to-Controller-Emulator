import time
import threading
import random
import math
import vgamepad as vg
from concurrent.futures import ThreadPoolExecutor
from curve import CurveProcessor  # Importa la clase que maneja la curva
from script import AimAssist


class Macros:
    def __init__(self, gamepad, config, key_name_to_scancode, paused_ref):
        self.gamepad = gamepad
        self.config = config
        self.aim_assist = AimAssist(config)
        self.key_name_to_scancode = key_name_to_scancode
        self.paused_ref = paused_ref
        self.double_y_key = self.key_name_to_scancode.get(self.config['JOYSTICK']['double_y_key'], None)
        self.double_y_active = False
        self.macros_active = {
            "move_stick_down": int(self.config['MACROS']['move_stick_down']),
            "dpad_up_delay": int(self.config['MACROS']['dpad_up_delay']),
            "jitter": int(self.config['MACROS']['jitter']),
            "jitterV2": int(self.config['MACROS']['jitterV2']),
            "double_press_y": int(self.config['MACROS']['double_press_y']),
            "sensitivity_toggle": int(self.config['MACROS']['sensitivity_toggle']),
            "auto_strafe": int(self.config['MACROS'].get("auto_strafe", "0")),
            "polar_aim": int(self.config['POLAR_AIM']['polar_aim_enabled']),
            "tracking_assist": int(self.config['TRACKING_ASSIST']['tracking_assist_enabled']),
            "sticky_aim": int(self.config['STICKY_AIM']['enabled']),
            "steady_aim": int(self.config['STEADY_AIM']['enabled']),
            "tracker": int(self.config['TRACKER']['enabled'])
        }
        self.sensitivity_original = (float(self.config['JOYSTICK']['sensitivity_x']), float(self.config['JOYSTICK']['sensitivity_y']))
        self.sensitivity_high = (float(self.config['JOYSTICK']['high_sensitivity_x']), float(self.config['JOYSTICK']['high_sensitivity_y']))
        self.jitter_active = False
        self.current_sensitivity = self.sensitivity_original
        self.left_trigger_pressed = False
        self.right_trigger_pressed = False
        self.dpad_up_pressed = False

        # Parámetros para Sticky Aim
        self.sticky_aim_enabled = int(self.config['STICKY_AIM']['enabled'])
        self.aim_assist_size = float(self.config['STICKY_AIM']['aim_assist_size'])
        self.aim_assist_time = float(self.config['STICKY_AIM']['aim_assist_time'])
        self.aim_assist_op_size = float(self.config['STICKY_AIM']['aim_assist_op_size'])
        self.aim_assist_op_time = float(self.config['STICKY_AIM']['aim_assist_op_time'])

        # Parámetros para Steady Aim
        self.steady_aim_enabled = int(self.config['STEADY_AIM']['enabled'])
        self.steady_aim_intensity = float(self.config['STEADY_AIM']['steady_aim_intensity'])

        # Parámetros para Tracker
        self.tracker_enabled = int(self.config['TRACKER']['enabled'])
        self.tracker_strength = float(self.config['TRACKER']['tracker_strength'])
        self.tracker_speed = float(self.config['TRACKER']['tracker_speed'])
        self.initial_radius = float(self.config['TRACKER']['initial_radius'])
        self.rotation_speed = float(self.config['TRACKER']['rotation_speed'])
        self.num_petals = int(self.config['TRACKER']['num_petals'])
        self.is_clockwise = self.config['TRACKER']['direction'] == 'clockwise'

        # Parámetros para JitterV2
        self.movement_size = float(self.config['JITTER_V2']['movement_size'])  # Tamaño del movimiento
        self.speed_angle = float(self.config['JITTER_V2']['speed_angle'])  # Velocidad angular
        self.radius = float(self.config['JITTER_V2']['radius'])  # Radio del patrón
        self.pattern_type = self.config['JITTER_V2']['pattern_type']  # Patrón de movimiento
        self.activation_mode = self.config['JITTER_V2'].get('activation_mode', 'Always')  # Nuevo parámetro
        self.angle = 0  # Ángulo inicial para patrones
        self.triangle_t = 0  # Tiempo inicial para el patrón triangular
        
        # Inicializa un ThreadPoolExecutor
        self.executor = ThreadPoolExecutor(max_workers=6)


    def start_macros(self):
        if self.macros_active["move_stick_down"]:
            self.executor.submit(self.move_stick_down)
        if self.macros_active["dpad_up_delay"]:
            self.executor.submit(self.dpad_up_with_delay)
        if self.macros_active["jitter"]:
            self.executor.submit(self.jitter)
        if self.macros_active["jitterV2"]:
            self.executor.submit(self.jitterV2)  # Ejecutar jitterV2 si está habilitado
        if self.macros_active["double_press_y"]:
            self.executor.submit(self.double_press_y)
        if self.macros_active["auto_strafe"]:
            self.executor.submit(self.auto_strafe)
        if self.macros_active["polar_aim"]:
            self.executor.submit(self.polar_aim)
        if self.macros_active["tracking_assist"]:
            self.executor.submit(self.tracking_assist)
        if self.sticky_aim_enabled:
            self.executor.submit(self.sticky_aim)
        if self.steady_aim_enabled:
            self.executor.submit(self.steady_aim)
        if self.tracker_enabled:
            self.executor.submit(self.tracker)
        if int(self.config['AIM_ASSIST']['enabled']):
            self.executor.submit(self.aim_assist.apply_aim_assist, self.gamepad)

    def shutdown(self):
        self.executor.shutdown(wait=True)

    def move_stick_down(self):
        while self.macros_active["move_stick_down"]:
            if self.left_trigger_pressed and self.right_trigger_pressed:
                amount = float(self.config['MACROS']['move_stick_down_amount'])
                self.gamepad.right_joystick_float(x_value_float=0.0, y_value_float=-amount)
                self.gamepad.update()
            time.sleep(0.001)

    def dpad_up_with_delay(self):
        while True:
            if self.right_trigger_pressed and not self.dpad_up_pressed:
                delay = random.uniform(0.1, 1.0)
                time.sleep(delay)
                
                self.gamepad.press_button(vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP)
                self.gamepad.update()
                time.sleep(0.05)
                self.gamepad.release_button(vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP)
                self.gamepad.update()
                
                self.dpad_up_pressed = True

            time.sleep(0.1)


    def jitter(self):
        while self.macros_active["jitter"]:
            if not self.jitter_active and not self.paused_ref[0]:  # Verifica si el programa no está en modo "Pause"
                jitter_amount = float(self.config['MACROS']['jitter_amount'])
                
                # Mover a la izquierda ligeramente y volver al centro
                self.gamepad.right_joystick_float(x_value_float=-jitter_amount/2, y_value_float=0.0)
                self.gamepad.update()
                time.sleep(0.01)
                self.gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
                self.gamepad.update()
                
                # Mover a la derecha ligeramente y volver al centro
                self.gamepad.right_joystick_float(x_value_float=jitter_amount/2, y_value_float=0.0)
                self.gamepad.update()
                time.sleep(0.01)
                self.gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
                self.gamepad.update()
                
            time.sleep(0.05)
    
    def jitterV2(self):
        """Método principal para ejecutar JitterV2 con control de pausa y activación."""
        while self.macros_active["jitterV2"]:
            if not self.paused_ref[0]:  # Solo procede si no está en pausa
                activation_mode = self.config['JITTER_V2']['activation_mode']
            
                # Comprobar el modo de activación
                if activation_mode == "Always":
                    self.move(self.gamepad)
                elif activation_mode == "On Fire" and self.right_trigger_pressed:
                    self.move(self.gamepad)
                elif activation_mode == "On ADS" and self.left_trigger_pressed:
                    self.move(self.gamepad)
                elif activation_mode == "On ADS & Fire" and (self.right_trigger_pressed or self.left_trigger_pressed):
                    self.move(self.gamepad)
                else:
                    # No hacer nada, no mover ni actualizar el joystick si no se cumplen las condiciones
                    pass
            else:
                # Reinicia el joystick cuando está en pausa para evitar entradas residuales
                self.gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
                self.gamepad.update()

            time.sleep(0.01)

    def move_with_pause(self, gamepad, x, y):
        """Movimiento con pausa imperceptible para permitir input real"""
        # Solo mover el joystick si el jitterV2 está activado y en movimiento
        if self.macros_active["jitterV2"]:
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()

            # Pausa imperceptible para permitir input real
            time.sleep(0.01)

            # Detener el movimiento por un pequeño intervalo
            gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
            gamepad.update()


    # Métodos de movimiento integrados
    def move(self, gamepad):
        """Lógica que aplica el patrón seleccionado"""
        if self.pattern_type == 'Circle':
            self.move_in_circle(gamepad)
        elif self.pattern_type == 'Helix':
            self.move_in_helix(gamepad)
        elif self.pattern_type == 'Tall Oval':
            self.move_in_tall_oval(gamepad)
        elif self.pattern_type == 'Wide Oval':
            self.move_in_wide_oval(gamepad)
        elif self.pattern_type == 'V Infinity':
            self.move_in_v_infinity(gamepad)
        elif self.pattern_type == 'H Infinity':
            self.move_in_h_infinity(gamepad)
        elif self.pattern_type == 'Atomic':
            self.move_in_atomic(gamepad)
        elif self.pattern_type == 'Jupiter':
            self.move_in_jupiter(gamepad)
        elif self.pattern_type == 'Rose':
            self.move_in_rose(gamepad)
        elif self.pattern_type == 'Tartan':
            self.move_in_tartan(gamepad)
        elif self.pattern_type == 'Oscilirate':
            self.move_in_oscilirate(gamepad)
        elif self.pattern_type == 'Triangle':
            self.move_in_triangle(gamepad)  # Nuevo patrón triangular

    def move_in_circle(self, gamepad):
        """Movimiento circular con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.cos(self.angle)
        y = self.movement_size * self.radius * math.sin(self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_helix(self, gamepad):
        """Movimiento en espiral con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.cos(self.angle)
        y = self.movement_size * self.radius * math.sin(self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        self.radius += 0.01  # Incremento del radio para crear el efecto de espiral
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi
        if self.radius > self.movement_size * 2:  # Reiniciar el radio después de cierto punto
            self.radius = self.movement_size

    def move_in_tall_oval(self, gamepad):
        """Movimiento en óvalo alto con pausas imperceptibles"""
        x = self.movement_size * 0.5 * self.radius * math.cos(self.angle)
        y = self.movement_size * self.radius * math.sin(self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_wide_oval(self, gamepad):
        """Movimiento en óvalo ancho con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.cos(self.angle)
        y = self.movement_size * 0.5 * self.radius * math.sin(self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_h_infinity(self, gamepad):
        """Movimiento en infinito horizontal con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.sin(2 * self.angle)
        y = self.movement_size * self.radius * math.sin(self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_v_infinity(self, gamepad):
        """Movimiento en infinito vertical con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.sin(self.angle)
        y = self.movement_size * self.radius * math.sin(2 * self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_atomic(self, gamepad):
        """Movimiento en patrón atómico con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.sin(self.angle) * math.cos(self.angle)
        y = self.movement_size * self.radius * math.sin(self.angle) * math.sin(self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_jupiter(self, gamepad):
        """Movimiento en órbita tipo Júpiter con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.cos(self.angle) * 1.2  # Órbita más grande
        y = self.movement_size * self.radius * math.sin(self.angle) * 1.2
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_rose(self, gamepad):
        """Movimiento en patrón de rosa con pausas imperceptibles"""
        k = 5  # Número de pétalos
        x = self.movement_size * self.radius * math.cos(k * self.angle) * math.cos(self.angle)
        y = self.movement_size * self.radius * math.cos(k * self.angle) * math.sin(self.angle)
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_tartan(self, gamepad):
        """Movimiento en patrón Tartan con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.cos(self.angle)
        y = self.movement_size * self.radius * math.sin(self.angle)
        if (self.angle % (math.pi / 2)) < 0.1:  # Movimiento cuadrado
            x, y = -y, x
        self.move_with_pause(gamepad, x, y)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_oscilirate(self, gamepad):
        """Movimiento de oscilación con pausas imperceptibles"""
        x = self.movement_size * self.radius * math.sin(self.angle)
        self.move_with_pause(gamepad, x, 0)
        self.angle += self.speed_angle
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def move_in_triangle(self, gamepad):
        """Movimiento en forma de triángulo con pausas imperceptibles"""
        total_time = 3.0  # Tiempo total para completar el triángulo
        t = self.triangle_t % total_time

        # Definir los vértices del triángulo equilátero
        V1 = (0.0, self.movement_size * self.radius)
        V2 = (-0.866 * self.movement_size * self.radius, -0.5 * self.movement_size * self.radius)
        V3 = (0.866 * self.movement_size * self.radius, -0.5 * self.movement_size * self.radius)

        if t < 1.0:
            # Mover de V1 a V2
            fraction = t / 1.0
            x = V1[0] + fraction * (V2[0] - V1[0])
            y = V1[1] + fraction * (V2[1] - V1[1])
        elif t < 2.0:
            # Mover de V2 a V3
            fraction = (t - 1.0) / 1.0
            x = V2[0] + fraction * (V3[0] - V2[0])
            y = V2[1] + fraction * (V3[1] - V2[1])
        else:
            # Mover de V3 a V1
            fraction = (t - 2.0) / 1.0
            x = V3[0] + fraction * (V1[0] - V3[0])
            y = V3[1] + fraction * (V1[1] - V3[1])

        self.move_with_pause(gamepad, x, y)

        # Incrementar t
        self.triangle_t += self.speed_angle
        if self.triangle_t > total_time:
            self.triangle_t -= total_time

    def handle_input(self, stroke):
        if stroke.code == self.double_y_key:
            if stroke.state == lib.INTERCEPTION_KEY_DOWN:
                self.toggle_double_y(True)
            elif stroke.state == lib.INTERCEPTION_KEY_UP:
                self.toggle_double_y(False)

    def double_press_y(self):
        while self.double_y_active:
            self.gamepad.press_button(vg.XUSB_BUTTON.XUSB_GAMEPAD_Y)
            self.gamepad.update()
            time.sleep(0.05)
            self.gamepad.release_button(vg.XUSB_BUTTON.XUSB_GAMEPAD_Y)
            self.gamepad.update()
            time.sleep(0.1)
            self.gamepad.press_button(vg.XUSB_BUTTON.XUSB_GAMEPAD_Y)
            self.gamepad.update()
            time.sleep(0.05)
            self.gamepad.release_button(vg.XUSB_BUTTON.XUSB_GAMEPAD_Y)
            self.gamepad.update()
            time.sleep(0.1)

    def toggle_double_y(self, active):
        self.double_y_active = active
        if active:
            self.executor.submit(self.double_press_y)

    def toggle_sensitivity(self):
        if self.current_sensitivity == self.sensitivity_original:
            self.current_sensitivity = self.sensitivity_high
        else:
            self.current_sensitivity = self.sensitivity_original
        self.config['JOYSTICK']['sensitivity_x'] = str(self.current_sensitivity[0])
        self.config['JOYSTICK']['sensitivity_y'] = str(self.current_sensitivity[1])

    def update_button_states(self, left_trigger, right_trigger):
        self.left_trigger_pressed = left_trigger
        self.right_trigger_pressed = right_trigger

        if not right_trigger:
            self.dpad_up_pressed = False

    def auto_strafe(self):
        while self.macros_active["auto_strafe"]:
            if self.left_trigger_pressed and self.right_trigger_pressed:
                self.gamepad.left_joystick_float(x_value_float=-0.25, y_value_float=0.0)
                self.gamepad.update()
                time.sleep(0.05)
                self.gamepad.left_joystick_float(x_value_float=0.0, y_value_float=0.0)
                self.gamepad.update()
                
                self.gamepad.left_joystick_float(x_value_float=0.25, y_value_float=0.0)
                self.gamepad.update()
                time.sleep(0.05)
                self.gamepad.left_joystick_float(x_value_float=0.0, y_value_float=0.0)
                self.gamepad.update()

            time.sleep(0.1)

    def polar_aim(self):
        """Maneja el Polar Aim"""
        while self.macros_active.get("polar_aim", False):
            if self.right_trigger_pressed:
                sensitivity = float(self.config['POLAR_AIM']['polar_aim_sensitivity'])
                angular_step = float(self.config['POLAR_AIM'].get('polar_aim_angular_step', 0.1))
                radius = float(self.config['POLAR_AIM'].get('polar_aim_radius', 1.0))
                direction = self.config['POLAR_AIM'].get('polar_aim_direction', 'clockwise')

                current_x, current_y = self.gamepad.get_right_joystick()
                angle = math.atan2(current_y, current_x)
                
                if direction == 'clockwise':
                    angle += angular_step
                else:
                    angle -= angular_step
                
                new_x = radius * math.cos(angle)
                new_y = radius * math.sin(angle)
                
                self.gamepad.right_joystick_float(x_value_float=new_x, y_value_float=new_y)
                self.gamepad.update()

            time.sleep(0.05)

    def tracking_assist(self):
        """Maneja el Tracking Assist basado en la entrada del jugador"""
        while self.macros_active.get("tracking_assist", False):
            if self.left_trigger_pressed and self.right_trigger_pressed:
                current_x, current_y = self.gamepad.get_right_joystick()

                intensity = float(self.config['TRACKING_ASSIST']['tracking_assist_intensity'])
                adjustment_x = current_x * intensity * 0.1
                adjustment_y = current_y * intensity * 0.1

                new_x = max(min(current_x + adjustment_x, 1.0), -1.0)
                new_y = max(min(current_y + adjustment_y, 1.0), -1.0)

                self.gamepad.right_joystick_float(x_value_float=new_x, y_value_float=new_y)
                self.gamepad.update()
            time.sleep(0.05)

    def sticky_aim(self):
        """Implementa la lógica de Soft Aim y Sticky Aim"""
        while self.sticky_aim_enabled:
            if self.left_trigger_pressed and self.right_trigger_pressed:
                self.aim_assist_booster()

            time.sleep(0.05)

    def aim_assist_booster(self):
        """Lógica del combo aa_booster_combo para ajustar el aim"""
        x_adjustment = random.uniform(-self.aim_assist_size, self.aim_assist_size)
        self.gamepad.right_joystick_float(x_value_float=0.27, y_value_float=x_adjustment)
        self.gamepad.update()
        time.sleep(self.aim_assist_time)
        
        self.gamepad.right_joystick_float(x_value_float=-0.25, y_value_float=x_adjustment)
        self.gamepad.update()
        time.sleep(self.aim_assist_time)

        self.gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
        self.gamepad.update()

    def steady_aim(self):
        """Implementa la estabilización de la mira (Steady Aim)"""
        while self.steady_aim_enabled:
            if self.left_trigger_pressed and not self.paused_ref[0]:
                current_x, current_y = self.gamepad.get_right_joystick()

                adjusted_x = current_x * self.steady_aim_intensity
                adjusted_y = current_y * self.steady_aim_intensity

                self.gamepad.right_joystick_float(x_value_float=adjusted_x, y_value_float=adjusted_y)
                self.gamepad.update()

            time.sleep(0.05)

    def tracker(self):
        """Lógica del Tracker para mover la mira en un patrón circular."""
        angle = 0
        radius = self.initial_radius
        petal_count = 0

        while self.tracker_enabled:
            if self.left_trigger_pressed or self.right_trigger_pressed:
                current_x, current_y = self.gamepad.get_right_joystick()

                offset_x = radius * math.cos(math.radians(angle))
                offset_y = radius * math.sin(math.radians(angle))

                new_x = current_x + offset_x * self.tracker_strength
                new_y = current_y + offset_y * self.tracker_strength

                self.gamepad.right_joystick_float(x_value_float=new_x, y_value_float=new_y)
                self.gamepad.update()

                if self.is_clockwise:
                    angle += self.rotation_speed
                else:
                    angle -= self.rotation_speed

                angle %= 360
                petal_count += 1

                if petal_count >= self.num_petals:
                    radius += self.initial_radius / 2
                    petal_count = 0
                    if radius > self.initial_radius:
                        radius = self.initial_radius

            time.sleep(0.05)
