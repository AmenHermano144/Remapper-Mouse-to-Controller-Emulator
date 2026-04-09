import customtkinter as ctk
import subprocess
import os
import psutil
import ctypes
from tkinter import filedialog, messagebox
from config import Config
from scancodes import KEY_NAME_TO_SCANCODE
from PIL import Image, ImageTk
import configparser

# Inicializar customtkinter con modo oscuro
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# Colores
ACCENT_COLOR = "#5afcab"
BACKGROUND_COLOR = "#131313"
TEXT_COLOR = "#ffffff"

# Inicializar configuración
config = Config()
config.load()

class KeybindWindow(ctk.CTkToplevel):
    def __init__(self, master, key, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.key = key
        self.title(f"Assign Keys for {key}")
        self.configure(fg_color=BACKGROUND_COLOR)
        # Hacer que la ventana aparezca por encima de todas las demás
        self.attributes('-topmost', True)
        # Configurar el color de la barra de título en Windows
        if os.name == 'nt':
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            DWMWA_CAPTION_COLOR = 35
            set_window_attribute = ctypes.windll.dwmapi.DwmSetWindowAttribute
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            rendering_policy = ctypes.c_int(2)
            set_window_attribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(rendering_policy), ctypes.sizeof(rendering_policy))
            caption_color = ctypes.c_int(int(BACKGROUND_COLOR[1:], 16))
            set_window_attribute(hwnd, DWMWA_CAPTION_COLOR, ctypes.byref(caption_color), ctypes.sizeof(caption_color))

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self.key_vars = []
        for i in range(3):
            label = ctk.CTkLabel(self, text=f"Key {i+1}", text_color=TEXT_COLOR)
            label.grid(row=i, column=0, padx=10, pady=5, sticky="w")
            key_var = ctk.StringVar(value=config.get()['KEY_MAPPINGS'][key].split(", ")[i] if i < len(config.get()['KEY_MAPPINGS'][key].split(", ")) else "None")
            self.key_vars.append(key_var)
            key_option = ctk.CTkComboBox(
                self,
                values=list(KEY_NAME_TO_SCANCODE.keys()) + ["None"],
                variable=key_var,
                fg_color=BACKGROUND_COLOR,
                text_color=TEXT_COLOR,
                dropdown_fg_color=BACKGROUND_COLOR,
                button_color=ACCENT_COLOR,
                button_hover_color="#4de299"
            )
            key_option.grid(row=i, column=1, padx=10, pady=5)
        save_button = ctk.CTkButton(
            self,
            text="Save",
            command=self.save_keybinds,
            fg_color=ACCENT_COLOR,
            text_color=BACKGROUND_COLOR,
            hover_color="#4de299"
        )
        save_button.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        # Establecer el tamaño de la ventana y centrarla después de que todos los widgets se hayan creado
        self.update_idletasks()
        width = 300
        height = 200
        self.geometry(f"{width}x{height}")
        # Centrar la ventana
        self.center_window()

    def center_window(self):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - self.winfo_width()) // 2
        y = (screen_height - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def save_keybinds(self):
        new_keybinds = ", ".join([var.get() for var in self.key_vars])
        config.get()['KEY_MAPPINGS'][self.key] = new_keybinds
        self.master.refresh_keybind_display()

        # Guardar los cambios en el archivo config.ini
        config.save(config.get())  # Asegura que los cambios se escriban en config.ini

        self.destroy()

class ModernRemapperGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Remapper")
        self.geometry("1200x750")
        self.configure(fg_color=BACKGROUND_COLOR)

        # Establecer el icono de la ventana
        self.iconbitmap("512x512.ico")

        # Configurar el color de la barra de título en Windows
        if os.name == 'nt':
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            set_window_attribute = ctypes.windll.dwmapi.DwmSetWindowAttribute
            get_parent = ctypes.windll.user32.GetParent
            hwnd = get_parent(self.winfo_id())
            rendering_policy = ctypes.c_int(2)
            set_window_attribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(rendering_policy), ctypes.sizeof(rendering_policy))

            # Cambiar el color de la barra de título a BACKGROUND_COLOR
            DWMWA_CAPTION_COLOR = 35
            caption_color = ctypes.c_int(int(BACKGROUND_COLOR[1:], 16))
            set_window_attribute(hwnd, DWMWA_CAPTION_COLOR, ctypes.byref(caption_color), ctypes.sizeof(caption_color))

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.widgets = {}  # Diccionario para almacenar referencias a widgets
        self.create_main_frame()
        self.create_menu_buttons()
        self.ensure_all_keys_exist()
        self.create_tabs()
        self.create_action_buttons()

    def create_main_frame(self):
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

    def create_menu_buttons(self):
        menu_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        menu_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        menu_frame.grid_columnconfigure((0, 1), weight=1)

        load_button = ctk.CTkButton(
            menu_frame,
            text="Load Config",
            command=self.load_existing_config,
            fg_color=ACCENT_COLOR,
            text_color=BACKGROUND_COLOR,
            hover_color="#4de299"
        )
        load_button.grid(row=0, column=0, padx=10, sticky="ew")

        save_button = ctk.CTkButton(
            menu_frame,
            text="Save Config",
            command=self.save_new_config,
            fg_color=ACCENT_COLOR,
            text_color=BACKGROUND_COLOR,
            hover_color="#4de299"
        )
        save_button.grid(row=0, column=1, padx=10, sticky="ew")

    def ensure_all_keys_exist(self):
        # Verificar que todas las claves de KEY_MAPPINGS y MACROS existen
        default_keys = [
            "a", "b", "x", "y", "back", "start", "left_shoulder", "right_shoulder",
            "dpad_up", "dpad_down", "dpad_left", "dpad_right", "left_thumb", "right_thumb"
        ]
        if 'KEY_MAPPINGS' not in config.get():
            config.get()['KEY_MAPPINGS'] = {}
        for key in default_keys:
            if key not in config.get()['KEY_MAPPINGS']:
                config.get()['KEY_MAPPINGS'][key] = "None, None, None"
        
        if 'MACROS' not in config.get():
            config.get()['MACROS'] = {}
        # Añadir las nuevas opciones de MACROS con valores predeterminados si no existen
        macros_defaults = {
            "move_stick_down_amount": "0.05",
            "jitterv2": "0"
        }
        for key, value in macros_defaults.items():
            if key not in config.get()['MACROS']:
                config.get()['MACROS'][key] = value

        if 'JITTER_V2' not in config.get():
            config.get()['JITTER_V2'] = {
                'pattern_type': 'Triangle',
                'radius': '1.0',
                'speed_angle': '0.1',
                'movement_size': '0.1',
                'activation_mode': 'On ADS & Fire'
            }
        
        # Añadir las nuevas secciones y claves con valores predeterminados
        new_sections = {
            "STICKY_AIM": {
                "aim_assist_size": "0.2"
            },
            "STEADY_AIM": {
                "steady_aim_intensity": "0.8",
                "enabled": "0"
            },
            "TRACKING_ASSIST": {
                "tracking_assist_intensity": "0.1"
            },
            "TRACKER": {
                "tracker_strength": "0.5",
                "direction": "clockwise"
            },
            "POLAR_AIM": {
                "polar_aim_sensitivity": "3.0",
                "polar_aim_direction": "clockwise"
            },
            "AIM_ASSIST": {
                "ai_strength_rs": "5",
                "ai_tracking": "0",
                "ai_aim_lock": "0",
                "ai_ls_fire_type": "1",
                "taylor_shape": "Circle",
                "boost_on_fire": "0"
            },
            "EXCLUDED_KEYS": {
                "excluded_keys": "None, None, None"
            }
        }

        for section, keys in new_sections.items():
            if section not in config.get():
                config.get()[section] = {}
            for key, value in keys.items():
                if key not in config.get()[section]:
                    config.get()[section][key] = value

    def create_tabs(self):
        self.notebook = ctk.CTkTabview(
            self.main_frame,
            fg_color=BACKGROUND_COLOR,
            segmented_button_fg_color="#2a2a2a",
            segmented_button_selected_color="#3fc184",
            segmented_button_selected_hover_color="#3bb67c",
            segmented_button_unselected_color=BACKGROUND_COLOR,
            segmented_button_unselected_hover_color="#1f1f1f",
            text_color="#ffffff"
        )
        self.notebook.grid(row=1, column=0, sticky="nsew")

        self.tabs = {
            "Keybinds": self.create_keybind_tab,
            "Joystick": self.create_joystick_tab,
            "Macros": self.create_macros_tab,
            "Sticky Aim": self.create_sticky_aim_tab,
            "Steady Aim": self.create_steady_aim_tab,
            "Tracker": self.create_tracker_tab,
            "Polar Aim": self.create_polar_aim_tab,
            "Tracking Assist": self.create_tracking_assist_tab,
            "Excluded Keys": self.create_excluded_keys_tab,
            "Aim Assist": self.create_aim_assist_tab,
            "JitterV2": self.create_jitterv2_tab
        }

        for tab_name, tab_function in self.tabs.items():
            tab = self.notebook.add(tab_name)
            tab_function(tab)

    def create_keybind_tab(self, tab):
        frame = ctk.CTkFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        # Cargar la imagen del control de Xbox
        controller_image = Image.open("Controls Outline White 4k.png")
        controller_image = controller_image.resize((1015, 600), Image.LANCZOS)
        self.controller_photo = ImageTk.PhotoImage(controller_image)

        # Crear un canvas y colocar la imagen
        self.canvas = ctk.CTkCanvas(frame, width=850, height=550, bg=BACKGROUND_COLOR, highlightthickness=0)
        self.canvas.pack(pady=20)
        self.canvas.create_image(425, 300, image=self.controller_photo)

        # Definir las posiciones de los botones
        button_positions = {
            "a": (687, 224), "b": (687, 260), "x": (687, 296), "y": (687, 334),
            "left_shoulder": (175, 77), "right_shoulder": (680, 77),
            "left_thumb": (150, 265), "right_thumb": (752, 448),
            "back": (335, 73), "start": (510, 73),
            "dpad_up": (129, 334), "dpad_right": (129, 372),
            "dpad_down": (129, 410), "dpad_left": (129, 449)
        }

        # Crear botones para cada tecla
        self.button_images = {}  # Almacenar las imágenes de los botones
        self.button_ids = {}  # Almacenar los IDs de los botones
        for key, pos in button_positions.items():
            # Cargar la imagen del botón
            button_image = Image.open(f"utility/{key}.png")
            button_image = button_image.resize((50, 50), Image.LANCZOS)
            self.button_images[key] = ImageTk.PhotoImage(button_image)
            
            # Crear el botón visible
            button_id = self.canvas.create_image(pos[0], pos[1], image=self.button_images[key])
            self.button_ids[key] = button_id
            
            # Vincular eventos
            self.canvas.tag_bind(button_id, '<Enter>', lambda e, k=key: self.on_button_enter(k))
            self.canvas.tag_bind(button_id, '<Leave>', lambda e, k=key: self.on_button_leave(k))
            self.canvas.tag_bind(button_id, '<Button-1>', lambda e, k=key: self.open_keybind_window(k))

        self.keybind_display = ctk.CTkLabel(frame, text="", fg_color="transparent", text_color=TEXT_COLOR)
        self.keybind_display.pack(pady=10)

        self.refresh_keybind_display()

    def on_button_enter(self, key):
        self.canvas.itemconfigure(self.button_ids[key], state='normal')
        self.canvas.config(cursor='hand2')

    def on_button_leave(self, key):
        self.canvas.itemconfigure(self.button_ids[key], state='normal')
        self.canvas.config(cursor='')

    def open_keybind_window(self, key):
        KeybindWindow(self, key)

    def refresh_keybind_display(self):
        display_text = "Current Keybinds:\n"
        for key, value in config.get()['KEY_MAPPINGS'].items():
            display_text += f"{key}: {value}\n"
        self.keybind_display.configure(text=display_text)

    def create_joystick_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        joystick_settings = {
            "sensitivity_x": "Sensitivity X",
            "sensitivity_y": "Sensitivity Y",
            "scaling_factor_x": "Scaling Factor X",
            "scaling_factor_y": "Scaling Factor Y",
            "smoothing_factor": "Smoothing Factor",
            "smoothing_enabled": "Smoothing Enabled",
            "high_sensitivity_x": "High Sensitivity X",
            "high_sensitivity_y": "High Sensitivity Y",
            "sensitivity_toggle_key": "Sensitivity Toggle Key",
            "double_y_key": "Double Y Key",
            "curve_enabled": "Curve Enabled",
            "curve_strength": "Curve Strength"
        }

        for key, label_text in joystick_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key.endswith("_enabled"):  # Switch para opciones habilitadas/deshabilitadas
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['JOYSTICK'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'JOYSTICK-{key}'] = switch  # Almacenar el switch
            elif key in ["sensitivity_toggle_key", "double_y_key"]:  # ComboBox para teclas
                combo = ctk.CTkComboBox(
                    frame,
                    values=list(KEY_NAME_TO_SCANCODE.keys()),
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    dropdown_fg_color=BACKGROUND_COLOR,
                    button_color=ACCENT_COLOR,
                    button_hover_color="#4de299"
                )
                combo.set(config.get()['JOYSTICK'][key])
                combo.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'JOYSTICK-{key}'] = combo
            else:  # Entry para valores numéricos
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['JOYSTICK'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'JOYSTICK-{key}'] = entry  # Almacenar la entrada

            row += 1

        # Añadir el slider stick_max_limit
        label = ctk.CTkLabel(frame, text="Stick Max Limit", fg_color="transparent", text_color=TEXT_COLOR)
        label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

        # Crear la etiqueta que mostrará el valor del slider
        slider_value_label = ctk.CTkLabel(frame, text="0.00", fg_color="transparent", text_color=TEXT_COLOR)
        slider_value_label.grid(row=row, column=2, padx=10, pady=5)

         # Crear el slider
        slider = ctk.CTkSlider(
            frame,
            from_=0.0,  # Valor mínimo
            to=1.0,     # Valor máximo
            number_of_steps=101,  # Incrementos de 0.01
            fg_color=ACCENT_COLOR,
            progress_color=ACCENT_COLOR,
            button_color=ACCENT_COLOR,
            button_hover_color="#4de299",
            command=lambda value: slider_value_label.configure(text=f"{value:.2f}")  # Actualizar etiqueta en tiempo real
        )         

        # Cargar valor desde el archivo de configuración
        current_value = float(config.get()['JOYSTICK'].get('stick_max_limit', 0.0))
        slider.set(current_value)

        # Actualizar la etiqueta para que muestre el valor cargado
        slider_value_label.configure(text=f"{current_value:.2f}")

        slider.grid(row=row, column=1, padx=10, pady=5)

        # Almacenar la referencia al slider para poder guardar el valor más adelante
        self.widgets['JOYSTICK-stick_max_limit'] = slider



        # Incrementar fila para el siguiente widget
        row += 1

    def create_macros_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        macros_settings = {
            "move_stick_down": "Move Stick Down",
            "move_stick_down_amount": "Move Stick Down Amount",
            "dpad_up_delay": "DPad Up Delay",
            "jitterv2": "JitterV2",
            "jitter": "Jitter",
            "jitter_amount": "Jitter Amount",
            "double_press_y": "Double Press Y",
            "double_press_y_delay": "Double Press Y Delay",
            "sensitivity_toggle": "Sensitivity Toggle",
            "auto_strafe": "Auto Strafe"
        }

        for key, label_text in macros_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key in ["move_stick_down", "jitterv2", "jitter", "double_press_y", "sensitivity_toggle", "auto_strafe"]:  # Switches para opciones booleanas
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['MACROS'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'MACROS-{key}'] = switch  # Almacenar el switch

            else:  # Entry para entradas numéricas
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['MACROS'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'MACROS-{key}'] = entry  # Almacenar la entrada

            row += 1

    def create_sticky_aim_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        sticky_aim_settings = {
            "enabled": "Sticky Aim Enabled",
            "aim_assist_time": "Aim Assist Time",
            "aim_assist_op_size": "Aim Assist Op Size",
            "aim_assist_op_time": "Aim Assist Op Time",
            "aim_assist_size": "Aim Assist Size"
        }

        for key, label_text in sticky_aim_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key == "enabled":
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['STICKY_AIM'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'STICKY_AIM-{key}'] = switch
            else:
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['STICKY_AIM'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'STICKY_AIM-{key}'] = entry

            row += 1

    def create_steady_aim_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        steady_aim_settings = {
            "enabled": "Steady Aim Enabled",
            "steady_aim_intensity": "Steady Aim Intensity"
        }

        for key, label_text in steady_aim_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key == "enabled":
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['STEADY_AIM'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'STEADY_AIM-{key}'] = switch
            else:
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['STEADY_AIM'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'STEADY_AIM-{key}'] = entry

            row += 1

    def create_tracker_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        tracker_settings = {
            "enabled": "Tracker Enabled",
            "tracker_speed": "Tracker Speed",
            "initial_radius": "Initial Radius",
            "rotation_speed": "Rotation Speed",
            "num_petals": "Number of Petals",
            "direction": "Direction",
            "tracker_strength": "Tracker Strength"
        }

        for key, label_text in tracker_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key == "enabled":
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['TRACKER'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'TRACKER-{key}'] = switch
            elif key == "direction":
                combo = ctk.CTkComboBox(
                    frame,
                    values=["clockwise", "counterclockwise"],
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    dropdown_fg_color=BACKGROUND_COLOR,
                    button_color=ACCENT_COLOR,
                    button_hover_color="#4de299"
                )
                combo.set(config.get()['TRACKER'][key])
                combo.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'TRACKER-{key}'] = combo
            else:
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['TRACKER'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'TRACKER-{key}'] = entry

            row += 1

    def create_polar_aim_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        polar_aim_settings = {
            "polar_aim_enabled": "Polar Aim Enabled",
            "polar_aim_angular_step": "Polar Aim Angular Step",
            "polar_aim_radius": "Polar Aim Radius",
            "polar_aim_direction": "Polar Aim Direction",
            "polar_aim_sensitivity": "Polar Aim Sensitivity"
        }

        for key, label_text in polar_aim_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key == "polar_aim_enabled":
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['POLAR_AIM'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'POLAR_AIM-{key}'] = switch
            elif key == "polar_aim_direction":
                combo = ctk.CTkComboBox(
                    frame,
                    values=["clockwise", "counterclockwise"],
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    dropdown_fg_color=BACKGROUND_COLOR,
                    button_color=ACCENT_COLOR,
                    button_hover_color="#4de299"
                )
                combo.set(config.get()['POLAR_AIM'][key])
                combo.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'POLAR_AIM-{key}'] = combo
            else:
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['POLAR_AIM'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'POLAR_AIM-{key}'] = entry

            row += 1

    def create_tracking_assist_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        tracking_assist_settings = {
            "tracking_assist_enabled": "Tracking Assist Enabled",
            "tracking_assist_intensity": "Tracking Assist Intensity"
        }

        for key, label_text in tracking_assist_settings.items():
            label = ctk.CTkLabel(frame,text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key == "tracking_assist_enabled":
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['TRACKING_ASSIST'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'TRACKING_ASSIST-{key}'] = switch
            else:
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['TRACKING_ASSIST'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'TRACKING_ASSIST-{key}'] = entry

            row += 1

    def create_excluded_keys_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        label = ctk.CTkLabel(frame, text="Excluded Keys", fg_color="transparent", text_color=TEXT_COLOR)
        label.grid(row=0, column=0, padx=10, pady=5, sticky="e")

        excluded_keys = config.get()['EXCLUDED_KEYS']['excluded_keys'].split(", ")
        for i in range(3):
            combo = ctk.CTkComboBox(
                frame,
                values=list(KEY_NAME_TO_SCANCODE.keys()) + ["None"],
                fg_color=BACKGROUND_COLOR,
                text_color=TEXT_COLOR,
                dropdown_fg_color=BACKGROUND_COLOR,
                button_color=ACCENT_COLOR,
                button_hover_color="#4de299"
            )
            combo.set(excluded_keys[i] if i < len(excluded_keys) else "None")
            combo.grid(row=0, column=i+1, padx=10, pady=5)
            self.widgets[f'EXCLUDED_KEYS-{i}'] = combo

    def create_aim_assist_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        aim_assist_settings = {
            "enabled": "Enabled",
            "ai_strength_rs": "AI Strength RS",
            "ai_strength_ls": "AI Strength LS",
            "ai_tracking": "AI Tracking",
            "ai_aim_lock": "AI Aim Lock",
            "ai_ls_fire_type": "AI LS Fire Type",
            "taylor_shape": "Taylor Shape",
            "radius_size": "Radius Size",
            "speed_angle": "Speed Angle",
            "tracking_speed": "Tracking Speed",
            "tracking_size": "Tracking Size",
            "boost_on_fire": "Boost on Fire",
            "boost_speed": "Boost Speed",
            "boost_max_radius": "Boost Max Radius"
        }

        for key, label_text in aim_assist_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key in ["enabled", "ai_tracking", "ai_aim_lock", "boost_on_fire"]:
                switch = ctk.CTkSwitch(
                    frame,
                    text="",
                    fg_color="#a8ffd6",
                    progress_color=ACCENT_COLOR,
                    button_color=ACCENT_COLOR
                )
                switch.select() if config.get()['AIM_ASSIST'][key] == '1' else switch.deselect()
                switch.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'AIM_ASSIST-{key}'] = switch
            elif key == "taylor_shape":
                combo = ctk.CTkComboBox(
                    frame,
                    values=["Circle", "Helix", "T.Oval", "W.Oval", "H Infinity", "V Infinity", "Atomic", "Jupiter", "Rose", "Tartan", "Oscilirate"],
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    dropdown_fg_color=BACKGROUND_COLOR,
                    button_color=ACCENT_COLOR,
                    button_hover_color="#4de299"
                )
                combo.set(config.get()['AIM_ASSIST'][key])
                combo.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'AIM_ASSIST-{key}'] = combo
            elif key == "ai_ls_fire_type":
                combo = ctk.CTkComboBox(
                    frame,
                    values=["1", "0"],
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    dropdown_fg_color=BACKGROUND_COLOR,
                    button_color=ACCENT_COLOR,
                    button_hover_color="#4de299"
                )
                combo.set("1" if config.get()['AIM_ASSIST'][key] == '0' else "0")
                combo.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'AIM_ASSIST-{key}'] = combo
            else:
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )   
                entry.insert(0, config.get()['AIM_ASSIST'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'AIM_ASSIST-{key}'] = entry

            row += 1

    def create_jitterv2_tab(self, tab):
        frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        frame.pack(fill="both", expand=True)

        row = 0
        jitterv2_settings = {
            "pattern_type": "Pattern Type",
            "radius": "Radius",
            "speed_angle": "Speed Angle",
            "movement_size": "Movement Size",
            "activation_mode": "Activation Mode"
        }

        for key, label_text in jitterv2_settings.items():
            label = ctk.CTkLabel(frame, text=label_text, fg_color="transparent", text_color=TEXT_COLOR)
            label.grid(row=row, column=0, padx=10, pady=5, sticky="e")

            if key == "pattern_type":
                combo = ctk.CTkComboBox(
                    frame,
                    values=["Triangle", "Circle", "Helix", "Tall Oval", "Wide Oval", "V Infinity", "H Infinity", "Atomic", "Jupiter", "Rose", "Tartan", "Oscilirate"],
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    dropdown_fg_color=BACKGROUND_COLOR,
                    button_color=ACCENT_COLOR,
                    button_hover_color="#4de299"
                )
                combo.set(config.get()['JITTER_V2'][key])
                combo.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'JITTER_V2-{key}'] = combo
            elif key == "activation_mode":
                combo = ctk.CTkComboBox(
                    frame,
                    values=["On ADS & Fire", "On ADS", "On Fire", "Always"],
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    dropdown_fg_color=BACKGROUND_COLOR,
                    button_color=ACCENT_COLOR,
                    button_hover_color="#4de299"
                )
                combo.set(config.get()['JITTER_V2'][key])
                combo.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'JITTER_V2-{key}'] = combo
            else:
                entry = ctk.CTkEntry(
                    frame,
                    fg_color=BACKGROUND_COLOR,
                    text_color=TEXT_COLOR,
                    border_color=ACCENT_COLOR
                )
                entry.insert(0, config.get()['JITTER_V2'][key])
                entry.grid(row=row, column=1, padx=10, pady=5)
                self.widgets[f'JITTER_V2-{key}'] = entry

            row += 1

    def create_action_buttons(self):
        button_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        button_frame.grid(row=2, column=0, sticky="ew", pady=(20, 0))
        button_frame.grid_columnconfigure((0, 1, 2), weight=1)

        apply_button = ctk.CTkButton(
            button_frame,
            text="Apply",
            command=self.apply_changes,
            fg_color=ACCENT_COLOR,
            text_color=BACKGROUND_COLOR,
            hover_color="#4de299"
        )
        apply_button.grid(row=0, column=0, padx=10, sticky="ew")

        start_remapper_button = ctk.CTkButton(
            button_frame,
            text="Start Remapper",
            command=self.start_remapper,
            fg_color=ACCENT_COLOR,
            text_color=BACKGROUND_COLOR,
            hover_color="#4de299"
        )
        start_remapper_button.grid(row=0, column=1, padx=10, sticky="ew")

        reload_button = ctk.CTkButton(
            button_frame,
            text="Reload",
            command=self.reload_config,
            fg_color=ACCENT_COLOR,
            text_color=BACKGROUND_COLOR,
            hover_color="#4de299"
        )
        reload_button.grid(row=0, column=2, padx=10, sticky="ew")

    def apply_changes(self):
        # Guardar los cambios en el objeto de configuración
        for section in config.get().sections():
            for key in config.get()[section]:
                widget_key = f'{section}-{key}'
                if widget_key in self.widgets:
                    widget = self.widgets[widget_key]
                    if isinstance(widget, ctk.CTkSwitch):
                        value = '1' if widget.get() else '0'
                    elif isinstance(widget, ctk.CTkComboBox):
                        value = widget.get()
                    elif isinstance(widget, ctk.CTkEntry):
                        value = widget.get()
                    else:
                        continue
                    config.get()[section][key] = value

        # Manejar las teclas excluidas
        excluded_keys = []
        for i in range(3):
            key = self.widgets[f'EXCLUDED_KEYS-{i}'].get()
            if key != "None":
                excluded_keys.append(key)
        config.get()['EXCLUDED_KEYS']['excluded_keys'] = ", ".join(excluded_keys)
        config.get()['JOYSTICK']['stick_max_limit'] = str(self.widgets['JOYSTICK-stick_max_limit'].get())

        # Guardar la configuración en el archivo
        config.save(config.get())
        messagebox.showinfo("Configuration saved", "The changes have been applied and saved.")

    def start_remapper(self):
        # Guardar la configuración actual antes de iniciar el remapper
        self.apply_changes()

        # Verificar si el proceso ya está en ejecución
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] == 'NCRemapXBOX-1024.exe':
                messagebox.showinfo("Remapper", "The remapper is now running.")
                return

        # Iniciar el proceso del remapper
        try:
            subprocess.Popen(['NCRemapXBOX-1024.exe'])
            messagebox.showinfo("Remapper", "The remapper has started successfully.")
        except FileNotFoundError:
            messagebox.showerror("Error", "Could not find the file remapper.exe")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while starting the remapper: {str(e)}")

    def reload_config(self):
        # Finalizar el proceso NCRemapXBOX-1024.exe si está en ejecución
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] == 'NCRemapXBOX-1024.exe':
                proc.terminate()
                proc.wait()  # Esperar a que el proceso termine completamente
                break

        # Recargar la configuración desde el archivo
        config.load()

        # Actualizar los widgets con los nuevos valores
        for section in config.get().sections():
            for key in config.get()[section]:
                widget_key = f'{section}-{key}'
                if widget_key in self.widgets:
                    widget = self.widgets[widget_key]
                    value = config.get()[section][key]
                    if isinstance(widget, ctk.CTkSwitch):
                        widget.select() if value == '1' else widget.deselect()
                    elif isinstance(widget, ctk.CTkComboBox):
                        widget.set(value)
                    elif isinstance(widget, ctk.CTkEntry):
                        widget.delete(0, 'end')
                        widget.insert(0, value)

        # Actualizar las teclas excluidas
        excluded_keys = config.get()['EXCLUDED_KEYS']['excluded_keys'].split(", ")
        for i in range(3):
            self.widgets[f'EXCLUDED_KEYS-{i}'].set(excluded_keys[i] if i < len(excluded_keys) else "None")

        # Actualizar la visualización de los keybinds
        self.refresh_keybind_display()

        messagebox.showinfo("Configuration reloaded", "The configuration has been reloaded from the file.")

    def load_existing_config(self):
        file_path = filedialog.askopenfilename(filetypes=[("INI files", "*.ini")])
        if file_path:
            try:
                new_config = configparser.ConfigParser()
                new_config.read(file_path)
                config.set(new_config)
                self.reload_config()
                messagebox.showinfo("Configuration loaded", "The configuration has been loaded successfully.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load configuration: {str(e)}")

    def save_new_config(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".ini", filetypes=[("INI files", "*.ini")])
        if file_path:
            try:
                with open(file_path, 'w') as configfile:
                    config.get().write(configfile)
                messagebox.showinfo("Configuration saved", "The configuration has been saved successfully.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save configuration: {str(e)}")

if __name__ == "__main__":
    app = ModernRemapperGUI()
    app.mainloop()