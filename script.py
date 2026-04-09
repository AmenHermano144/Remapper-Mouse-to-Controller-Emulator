import math

class AimAssist:
    def __init__(self, config):
        self.config = config

        # Parámetros del config (leídos de config.ini o config.py)
        self.ai_strength_rs = int(config['AIM_ASSIST']['ai_strength_rs'])
        self.ai_strength_ls = int(config['AIM_ASSIST']['ai_strength_ls'])
        self.ai_tracking = int(config['AIM_ASSIST']['ai_tracking'])
        self.ai_aim_lock = int(config['AIM_ASSIST']['ai_aim_lock'])
        self.ai_ls_fire_type = int(config['AIM_ASSIST']['ai_ls_fire_type'])

        # Parámetros adicionales de Taylor Shapes y Boost on Fire
        self.taylor_shape = config['AIM_ASSIST']['taylor_shape']
        self.radius_size = float(config['AIM_ASSIST']['radius_size'])
        self.speed_angle = float(config['AIM_ASSIST']['speed_angle'])
        self.tracking_speed = float(config['AIM_ASSIST']['tracking_speed'])
        self.tracking_size = float(config['AIM_ASSIST']['tracking_size'])

        self.boost_on_fire = int(config['AIM_ASSIST']['boost_on_fire'])
        self.boost_speed = float(config['AIM_ASSIST']['boost_speed'])
        self.boost_max_radius = float(config['AIM_ASSIST']['boost_max_radius'])

    def apply_aim_assist(self, gamepad):
        """Aplica la lógica de Aim Assist"""
        if self.ai_aim_lock:
            self.lock_on_target(gamepad)
        if self.ai_tracking:
            self.track_target(gamepad)

    def lock_on_target(self, gamepad):
        """Lógica del bloqueo de objetivo"""
        print("AI Aim Lock On")
        rs_x = random.uniform(-self.ai_strength_rs, self.ai_strength_rs)
        rs_y = random.uniform(-self.ai_strength_ls, self.ai_strength_ls)
        gamepad.right_joystick_float(x_value_float=rs_x, y_value_float=rs_y)
        gamepad.update()

    def track_target(self, gamepad):
        """Lógica para seguimiento automático"""
        print("AI Tracking activado")
        tracking_factor_x = self.tracking_speed * 0.1
        tracking_factor_y = self.tracking_size * 0.1
        gamepad.right_joystick_float(x_value_float=tracking_factor_x, y_value_float=tracking_factor_y)
        gamepad.update()

    def apply_taylor_shape(self, gamepad):
        """Aplica la forma de Taylor al movimiento"""
        if self.taylor_shape == 'Circle':
            self.move_in_circle(gamepad)
        elif self.taylor_shape == 'Helix':
            self.move_in_helix(gamepad)
        elif self.taylor_shape == 'T.Oval':
            self.move_in_tall_oval(gamepad)
        elif self.taylor_shape == 'W.Oval':
            self.move_in_wide_oval(gamepad)
        elif self.taylor_shape == 'H Infinity':
            self.move_in_h_infinity(gamepad)
        elif self.taylor_shape == 'V Infinity':
            self.move_in_v_infinity(gamepad)
        elif self.taylor_shape == 'Atomic':
            self.move_in_atomic(gamepad)
        elif self.taylor_shape == 'Jupiter':
            self.move_in_jupiter(gamepad)
        elif self.taylor_shape == 'Rose':
            self.move_in_rose(gamepad)
        elif self.taylor_shape == 'Tartan':
            self.move_in_tartan(gamepad)
        elif self.taylor_shape == 'Oscilirate':
            self.move_in_oscilirate(gamepad)

    def move_in_circle(self, gamepad):
        """Movimiento en patrón circular"""
        angle = 0
        while True:
            x = self.radius_size * math.cos(angle)
            y = self.radius_size * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_helix(self, gamepad):
        """Movimiento en espiral (Helix)"""
        radius = self.radius_size
        angle = 0
        while True:
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            radius += 0.01  # Incrementa gradualmente el radio
            if angle > 360:
                angle -= 360

    def move_in_tall_oval(self, gamepad):
        """Movimiento en un óvalo alto (Tall Oval)"""
        angle = 0
        while True:
            x = self.radius_size * 0.5 * math.cos(angle)
            y = self.radius_size * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_wide_oval(self, gamepad):
        """Movimiento en un óvalo ancho (Wide Oval)"""
        angle = 0
        while True:
            x = self.radius_size * math.cos(angle)
            y = self.radius_size * 0.5 * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_h_infinity(self, gamepad):
        """Movimiento en patrón de infinito horizontal"""
        angle = 0
        while True:
            x = self.radius_size * math.sin(2 * angle)
            y = self.radius_size * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_v_infinity(self, gamepad):
        """Movimiento en patrón de infinito vertical"""
        angle = 0
        while True:
            x = self.radius_size * math.sin(angle)
            y = self.radius_size * math.sin(2 * angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_atomic(self, gamepad):
        """Movimiento en patrón 'Atomic'"""
        angle = 0
        while True:
            x = self.radius_size * math.sin(angle) * math.cos(angle)
            y = self.radius_size * math.sin(angle) * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_jupiter(self, gamepad):
        """Movimiento en patrón 'Jupiter'"""
        angle = 0
        while True:
            x = self.radius_size * math.cos(angle) * 1.2  # Órbita más grande
            y = self.radius_size * math.sin(angle) * 1.2
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_rose(self, gamepad):
        """Movimiento en patrón 'Rose'"""
        angle = 0
        k = 5  # Número de pétalos
        while True:
            x = self.radius_size * math.cos(k * angle) * math.cos(angle)
            y = self.radius_size * math.cos(k * angle) * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_tartan(self, gamepad):
        """Movimiento en patrón 'Tartan'"""
        angle = 0
        while True:
            x = self.radius_size * math.cos(angle)
            y = self.radius_size * math.sin(angle)
            if angle % (math.pi / 2) < 0.1:  # Movimiento cuadrado
                x, y = -y, x
            gamepad.right_joystick_float(x_value_float=x, y_value_float=y)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360

    def move_in_oscilirate(self, gamepad):
        """Movimiento de oscilación (Oscilirate)"""
        angle = 0
        while True:
            x = self.radius_size * math.sin(angle)
            gamepad.right_joystick_float(x_value_float=x, y_value_float=0)
            gamepad.update()
            angle += self.speed_angle
            if angle > 360:
                angle -= 360
