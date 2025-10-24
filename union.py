import customtkinter as ctk
import tkinter as tk
import subprocess
import sys
import os
import webbrowser


class FormalColors:
    COLORS = {
        'background': '#EAEAEA',   
        'card_bg': '#FFFFFF',      
        'card_border': '#B0B0B0',  
        'title': '#1A237E',       
        'text_dark': '#333333',   
        'button': '#3949AB',        
        'button_hover': '#5C6BC0', 
    }

    FONTS = {
        'title': ('Segoe UI', 40, 'bold'),
        'card_title': ('Segoe UI', 25, 'bold'),
        'card_desc': ('Segoe UI', 20),
        'button': ('Segoe UI', 15, 'bold')
    }


class ProjectCard(ctk.CTkFrame):
    def __init__(self, parent, title, desc, command, is_url=False):
        super().__init__(
            parent,
            fg_color=FormalColors.COLORS['card_bg'],
            corner_radius=20,
            width=350,
            height=300,
            border_width=3,
            border_color=FormalColors.COLORS['card_border']
        )
        self.command = command
        self.is_url = is_url
        self.title_text = title
        self.pack_propagate(False)


        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=FormalColors.FONTS['card_title'],
            text_color=FormalColors.COLORS['title'],
            wraplength=320,
            justify='center'
        )
        self.title_label.pack(pady=(20,5), padx=10)


        self.desc_label = ctk.CTkLabel(
            self,
            text=desc,
            font=FormalColors.FONTS['card_desc'],
            wraplength=320,
            justify='center',
            text_color=FormalColors.COLORS['text_dark']
        )
        self.desc_label.pack(pady=(0,15), padx=10)


        btn_text = "Abrir Web" if is_url else "Ejecutar"
        self.launch_button = ctk.CTkButton(
            self,
            text=btn_text,
            font=FormalColors.FONTS['button'],
            fg_color=FormalColors.COLORS['button'],
            hover_color=FormalColors.COLORS['button_hover'],
            text_color="#FFFFFF",
            corner_radius=12,
            height=45,
            width=180,
            command=self.launch
        )
        self.launch_button.pack(pady=(0,15))

 
        self.bind("<Enter>", self.on_hover)
        self.bind("<Leave>", self.on_leave)

    def on_hover(self, e):
        self.configure(fg_color="#F7F7F7")  

    def on_leave(self, e):
        self.configure(fg_color=FormalColors.COLORS['card_bg'])

    def launch(self):
        try:
            if self.is_url:
                webbrowser.open(self.command)
            else:
                ruta_completa = os.path.join(os.getcwd(), self.command)
                if os.path.exists(ruta_completa):
                    subprocess.Popen([sys.executable, self.command])
        except Exception as e:
            print(f"Error al iniciar {self.title_text}: {str(e)}")


class GridLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Proyectos - Lenguajes Formales y Automatas")
        self.state('zoomed')
        self.configure(fg_color=FormalColors.COLORS['background'])
        ctk.set_appearance_mode("light")


        title = ctk.CTkLabel(
            self,
            text="Proyectos - Lenguajes Formales y Automatas",
            font=FormalColors.FONTS['title'],
            text_color=FormalColors.COLORS['title']
        )
        title.pack(pady=25)


        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(expand=True, fill="both", padx=50, pady=30)
        container.grid_columnconfigure((0,1), weight=1, uniform="col")
        container.grid_rowconfigure((0,1), weight=1, uniform="row")


        proyectos = [
            {
                'titulo': 'Proyecto 1: Tablas de Verdad',
                'descripcion': 'Generar tablas de verdad y analizar proposiciones booleanas.',
                'archivo': 'proyecto1.py',
                'url': False
            },
            {
                'titulo': 'Proyecto 2: Simplificador Booleano',
                'descripcion': 'Simplifica expresiones booleanas con pasos detallados',
                'archivo': 'proyecto2.py',
                'url': False
            },
            {
                'titulo': 'Proyecto 3: Calculadora Regex (Web)',
                'descripcion': 'Explora expresiones regulares directamente en línea',
                'archivo': 'https://proyectoregex.onrender.com/',
                'url': True
            },
            {
                'titulo': 'Proyecto 4: Analizador de Grafos',
                'descripcion': 'Crea grafos, encuentra rutas más cortas.',
                'archivo': 'proyecto4.py',
                'url': False
            }
        ]


        positions = [(0,0),(0,1),(1,0),(1,1)]
        for p, pos in zip(proyectos, positions):
            card = ProjectCard(
                container,
                title=p['titulo'],
                desc=p['descripcion'],
                command=p['archivo'],
                is_url=p['url']
            )
            card.grid(row=pos[0], column=pos[1], padx=40, pady=40, sticky="nsew")


app = GridLauncher()
app.mainloop()
