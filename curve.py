# curve.py

def floorSqrt(x):
    """Calcula el floor de la raíz cuadrada de un número."""
    if x == 0 or x == 1:
        return x

    i = 1
    result = 1
    while result <= x:
        i += 1
        result = i * i
    return i - 1

class CurveProcessor:
    def __init__(self, config):
        """Inicializa la clase con la configuración cargada desde el archivo config."""
        self.curve_enabled = int(config['JOYSTICK'].get('curve_enabled', 0))  # 0 para desactivar, 1 para activar
        self.curve_strength = float(config['JOYSTICK'].get('curve_strength', 1.0))  # Valor para ajustar la fuerza de la curva

    def apply_curve(self, x_value, y_value):
        """Aplica la curva a los valores x e y si está habilitada."""
        if not self.curve_enabled:
            return x_value, y_value  # Si no está habilitada, devuelve los valores sin modificar.

        # Aplica la función floorSqrt con la fuerza de la curva
        curved_x = floorSqrt(abs(x_value)) * (1 if x_value > 0 else -1) * self.curve_strength
        curved_y = floorSqrt(abs(y_value)) * (1 if y_value > 0 else -1) * self.curve_strength
        return curved_x, curved_y
