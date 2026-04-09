import os
import configparser

class Config:

    config_file = "config.ini"
    default_config = configparser.ConfigParser()

    default_config["KEY_MAPPINGS"] = {
        "A": "Space, Enter",
        "B": "Left Control, C",
        "X": "R, F",
        "Y": "1, G",
        "BACK": "Tab, M",
        "START": "ESC",
        "LEFT_SHOULDER": "Q",
        "RIGHT_SHOULDER": "E",
        "DPAD_UP": "Left Alt",
        "DPAD_DOWN": "Caps Lock",
        "DPAD_LEFT": "4",
        "DPAD_RIGHT": "3, B",
        "LEFT_THUMB": "Left Shift",
        "RIGHT_THUMB": "V"
    }

    default_config["JOYSTICK"] = {
        "sensitivity_x": 1.10,
        "sensitivity_y": 1.08,
        "scaling_factor_x": 4.5,  # Factor de escalado para el eje X del joystick
        "scaling_factor_y": 4.5,  # Factor de escalado para el eje Y del joystick
        "smoothing_factor": 12,   # Valor por defecto para el suavizado
        "smoothing_enabled": "1",  # 1 para habilitar el suavizado, 0 para deshabilitarlo
        "high_sensitivity_x": 6.05,  # Sensibilidad alta especificada por el usuario
        "high_sensitivity_y": 6.03,  # Sensibilidad alta especificada por el usuario
        "sensitivity_toggle_key": "6",  # Tecla configurable para la macro de cambio de sensibilidad
        "double_y_key": "2", # Tecla configurable para activar la macro de doble presión de "Y"
        "curve_enabled": "1",  # 1 para habilitar la curva, 0 para deshabilitarla
        "curve_strength": "1.6",  # Ajusta la fuerza de la curva (más fuerte o más suave)
        "stick_max_limit": 0.85
    }

    default_config["MACROS"] = {
        "move_stick_down": "1",
        "move_stick_down_amount": "0.05",
        "dpad_up_delay": "1",
        "jitterV2": "1",
        "jitter": "0",
        "jitter_amount": "0.13",
        "double_press_y": "1",
        "double_press_y_delay": "0.2",
        "sensitivity_toggle": "1",
        "auto_strafe": "0"  
    }

    default_config["JITTER_V2"] = {
        "pattern_type": "Triangle",  # Tipo de patrón de movimiento: Circle, Helix, V Infinity, etc.
        "radius": 1.0,  # Radio del patrón de movimiento
        "speed_angle": 0.1,  # Velocidad angular del movimiento
        "movement_size": 0.15,  # Tamaño del movimiento (menor valor = movimiento más pequeño)
        "activation_mode": "On ADS & Fire"
    }  

    default_config["AIM_ASSIST"] = {
        "enabled": "1",  # 1 para habilitar, 0 para deshabilitar
        "ai_strength_rs": 4,  # Ajusta la fuerza del Aim Assist en el stick derecho (RS)
        "ai_strength_ls": 4,  # Ajusta la fuerza del Aim Assist en el stick izquierdo (LS)
        "ai_tracking": "1",  # 1 para habilitar el tracking automático, 0 para deshabilitar
        "ai_aim_lock": "1",  # 1 para habilitar el Aim Lock, 0 para deshabilitar
        "ai_ls_fire_type": "1",  # Define el tipo de activación de Aim Assist (1: Ads & Fire, 0: Solo Fire)
        "taylor_shape": "Circle",  # Opciones: Circle, Helix, etc.
        "radius_size": 1.0,  # Tamaño del radio para las formas de Taylor (ej. círculo)
        "speed_angle": 0.1,  # Ángulo de velocidad para el movimiento del Aim Assist
        "tracking_speed": 0.4,  # Velocidad de seguimiento del objetivo
        "tracking_size": 0.4,  # Tamaño del área de seguimiento del objetivo
        "boost_on_fire": "1",  # 1 para habilitar el Boost al disparar, 0 para deshabilitar
        "boost_speed": 2.0,  # Velocidad del Boost al disparar
        "boost_max_radius": 2.0  # Radio máximo del Boost al disparar
    }   

    default_config["POLAR_AIM"] = {
        "polar_aim_enabled": "1",  # 1 para habilitar, 0 para deshabilitar
        "polar_aim_sensitivity": "3.0",  # Ajuste de sensibilidad para Polar Aim
        "polar_aim_angular_step": "0.15",  # Paso angular para el movimiento circular
        "polar_aim_radius": "1.2",  # Radio del círculo para Polar Aim
        "polar_aim_direction": "clockwise"  # Dirección del movimiento circular
    }

    default_config["TRACKING_ASSIST"] = {
        "tracking_assist_enabled": "1",  # 1 para habilitar, 0 para deshabilitar
        "tracking_assist_intensity": "0.10"  # Ajuste de intensidad para Tracking Assist
    }

    # Nueva sección para Sticky Aim
    default_config["STICKY_AIM"] = {
        "enabled": "1",  # 1 para habilitar, 0 para deshabilitar
        "aim_assist_size": "0.22",  # Ajuste del tamaño de la asistencia
        "aim_assist_time": "0.33",  # Ajuste del tiempo de asistencia
        "aim_assist_op_size": "0.17",  # Ajuste del tamaño de la asistencia de operación
        "aim_assist_op_time": "0.27"  # Ajuste del tiempo de operación de la asistencia
    }

    # Nueva sección para Steady Aim
    default_config["STEADY_AIM"] = {
        "enabled": "1",  # 1 para habilitar, 0 para deshabilitar
        "steady_aim_intensity": "0.8"  # Ajusta la intensidad de la estabilización (0 a 1)
    }

    # Nueva sección para Tracker
    default_config["TRACKER"] = {
        "enabled": "1",  # 1 para habilitar, 0 para deshabilitar
        "tracker_strength": "0.5",  # Intensidad de la asistencia de puntería
        "tracker_speed": "1.5",  # Velocidad de rotación
        "initial_radius": "1.0",  # Radio inicial para la rotación
        "rotation_speed": "1.0",  # Velocidad de rotación en grados
        "num_petals": "6",  # Número de rotaciones antes de ajustar el radio
        "direction": "clockwise"  # Dirección de rotación (clockwise o counterclockwise)
    }

    default_config["EXCLUDED_KEYS"] = {
        "excluded_keys": "K"  # This is the list of allowed keys (modifiable)
    }

    def __init__(self):
        self.config = None

    def create_default(self):
        """Crea el archivo de configuración por defecto"""
        with open(self.config_file, 'w') as f:
            self.default_config.write(f)

    def load(self):
        """Carga la configuración desde el archivo config.ini"""
        self.config = configparser.ConfigParser()
        if os.path.exists(self.config_file):
            try:
                self.config.read(self.config_file)
            except Exception as e:
                print(f"Error al leer el archivo de configuración: {e}")
                self.config = None
        else:
            self.create_default()
            self.config.read(self.config_file)

    def save(self, values):
        """Guarda los valores en el archivo de configuración"""
        for section, keys in values.items():
            for key, value in keys.items():
                self.config[section][key] = str(value)
        with open(self.config_file, 'w') as f:
            self.config.write(f)

    def get_sections(self):
        """Devuelve las secciones del archivo de configuración"""
        return self.config.sections()

    def get(self):
        """Devuelve la configuración cargada"""
        return self.config

    def print_debug(self):
        """Imprime todos los valores de la configuración para depuración"""
        for section in self.config.sections():
            for key in self.config[section]:
                print(f"{section}.{key}: {self.config[section][key]}")

    def get_excluded_scancodes(self, key_name_to_scancode):
        """Obtiene los códigos de escaneo de las teclas excluidas"""
        excluded_keys = self.config['EXCLUDED_KEYS']['excluded_keys'].split(",")
        excluded_scancodes = [key_name_to_scancode[key.strip()] for key in excluded_keys if key.strip() in key_name_to_scancode]
        return excluded_scancodes
