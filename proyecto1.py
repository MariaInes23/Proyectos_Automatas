import itertools
import re

def normalizar(expr):
    return expr.replace("[", "(").replace("]", ")").replace("{", "(").replace("}", ")")


def extraer_variables(expr):
    expr = normalizar(expr)
    return sorted(set(re.findall(r'\b[a-z]\b', expr)))

def filtrar_subexpresiones(subexpresiones, variables):
    variables_set = set(variables)
    resultado = []

    for texto, arbol in subexpresiones:
        if arbol[0] == 'not' and arbol[1][0] == 'var':
            continue
        if texto in variables_set:
            resultado.append((texto, arbol))
            continue
        if arbol[0] in ('and', 'or', 'implica', 'equivale'):
            resultado.append((texto, arbol))

    return resultado



def generar_tabla(expresion, tree):
    expr_limpia = normalizar(expresion)

    try:
        arbol_principal = procesar_expresion(expr_limpia)
        subexpresiones = obtener_subexpresiones(arbol_principal)
    except Exception as e:
        messagebox.showerror("Error al procesar expresión", str(e))
        return

    variables = extraer_variables(expr_limpia)
    if len(variables) > 10:
        messagebox.showerror("Error", "Máximo 10 variables permitidas.")
        return

    combinaciones = list(itertools.product([0, 1], repeat=len(variables)))

    subexpresiones_filtradas = filtrar_subexpresiones(subexpresiones, variables)

    solo_vars = set(variables)
    subexpr_solas = []
    subexpr_compuestas = []

    for texto, arbol in subexpresiones_filtradas:
        if texto in solo_vars:
            subexpr_solas.append((texto, arbol))
        else:
            subexpr_compuestas.append((texto, arbol))

    subexpresiones_ordenadas = subexpr_solas + subexpr_compuestas

    columnas = [texto for texto, _ in subexpresiones_ordenadas]

    for i in tree.get_children():
        tree.delete(i)

    tree["columns"] = columnas
    tree["show"] = "headings"

    for c in columnas:
        tree.heading(c, text=c)
        tree.column(c, width=120, anchor="center")

    for valores in combinaciones:
        contexto = dict(zip(variables, valores))
        fila = []
        try:
            for _, arbol in subexpresiones_ordenadas:
                val = evaluar(arbol, contexto)
                fila.append(val)
        except Exception as e:
            messagebox.showerror("Error al evaluar expresión", str(e))
            return
        tree.insert("", "end", values=fila)



import re

def implica(a, b):
    return int((not a) or b)

def equivale(a, b):
    return int(a == b)

def tokenize(expr):
    token_spec = [
        ('NOT',      r'¬'),
        ('AND',      r'∧'),
        ('OR',       r'∨'),
        ('IMP',      r'→'),
        ('EQ',       r'↔'),
        ('LPAREN',   r'\('),
        ('RPAREN',   r'\)'),
        ('VAR',      r'[a-z]'),
        ('SKIP',     r'\s+'),
        ('MISMATCH', r'.'),  
    ]
    tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in token_spec)
    for mo in re.finditer(tok_regex, expr):
        kind = mo.lastgroup
        value = mo.group()
        if kind == 'SKIP':
            continue
        elif kind == 'MISMATCH':
            raise ValueError(f"Carácter inválido {value} en expresión.")
        else:
            yield (kind, value)

class Parser:
    def __init__(self, tokens):
        self.tokens = list(tokens)
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return (None, None)

    def consume(self, expected_kind=None):
        if self.pos < len(self.tokens):
            tok = self.tokens[self.pos]
            if expected_kind and tok[0] != expected_kind:
                raise ValueError(f"Se esperaba {expected_kind} pero se encontró {tok[0]}")
            self.pos +=1
            return tok
        raise ValueError("No hay más tokens")

    def parse(self):
        result = self.parse_equivalence()
        if self.pos != len(self.tokens):
            raise ValueError("Tokens extra después de la expresión completa")
        return result

    def parse_equivalence(self):
        left = self.parse_implication()
        while True:
            tok = self.peek()
            if tok[0] == 'EQ':
                self.consume('EQ')
                right = self.parse_implication()
                left = ('equivale', left, right)
            else:
                break
        return left

    def parse_implication(self):
        left = self.parse_or()
        while True:
            tok = self.peek()
            if tok[0] == 'IMP':
                self.consume('IMP')
                right = self.parse_or()
                left = ('implica', left, right)
            else:
                break
        return left

    def parse_or(self):
        left = self.parse_and()
        while True:
            tok = self.peek()
            if tok[0] == 'OR':
                self.consume('OR')
                right = self.parse_and()
                left = ('or', left, right)
            else:
                break
        return left

    def parse_and(self):
        left = self.parse_not()
        while True:
            tok = self.peek()
            if tok[0] == 'AND':
                self.consume('AND')
                right = self.parse_not()
                left = ('and', left, right)
            else:
                break
        return left

    def parse_not(self):
        tok = self.peek()
        if tok[0] == 'NOT':
            self.consume('NOT')
            operand = self.parse_not()
            return ('not', operand)
        else:
            return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok[0] == 'VAR':
            self.consume('VAR')
            return ('var', tok[1])
        elif tok[0] == 'LPAREN':
            self.consume('LPAREN')
            expr = self.parse_equivalence()
            if self.peek()[0] != 'RPAREN':
                raise ValueError("Falta paréntesis de cierre")
            self.consume('RPAREN')
            return expr
        else:
            raise ValueError(f"Token inesperado{tok}")

def evaluar(arbol, contexto):
    tipo = arbol[0]

    if tipo == 'var':
        var = arbol[1]
        if var not in contexto:
            raise ValueError(f"Variable {var} sin valor asignado")
        return contexto[var]

    elif tipo == 'not':
        val = evaluar(arbol[1], contexto)
        return int(not val)

    elif tipo == 'and':
        val1 = evaluar(arbol[1], contexto)
        val2 = evaluar(arbol[2], contexto)
        return int(val1 and val2)

    elif tipo == 'or':
        val1 = evaluar(arbol[1], contexto)
        val2 = evaluar(arbol[2], contexto)
        return int(val1 or val2)

    elif tipo == 'implica':
        val1 = evaluar(arbol[1], contexto)
        val2 = evaluar(arbol[2], contexto)
        return implica(val1, val2)

    elif tipo == 'equivale':
        val1 = evaluar(arbol[1], contexto)
        val2 = evaluar(arbol[2], contexto)
        return equivale(val1, val2)

    else:
        raise ValueError(f"Tipo de nodo desconocido: {tipo}")

def procesar_expresion(expresion):
    expresion = expresion.replace("[", "(").replace("]", ")")
    expresion = expresion.replace("{", "(").replace("}", ")")

    tokens = tokenize(expresion)
    parser = Parser(tokens)
    arbol = parser.parse()
    return arbol

def obtener_subexpresiones(arbol):
    subexpresiones = []

    def recorrer(nodo):
        if isinstance(nodo, tuple):
            tipo = nodo[0]
            if tipo == 'var':
                texto = nodo[1]
            elif tipo == 'not':
                hijo = recorrer(nodo[1])
                texto = f'¬{hijo}'
            elif tipo in ('and', 'or', 'implica', 'equivale'):
                izq = recorrer(nodo[1])
                der = recorrer(nodo[2])
                op = {'and': '∧', 'or': '∨', 'implica': '→', 'equivale': '↔'}[tipo]
                texto = f'({izq} {op} {der})'
            else:
                raise ValueError(f"Nodo desconocido: {tipo}")

            if texto not in [s[0] for s in subexpresiones]:
                subexpresiones.append((texto, nodo))

            return texto
        return str(nodo)

    recorrer(arbol)
    return subexpresiones

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

def animar_texto(label, texto, indice=0):
    if indice <= len(texto):
        label.config(text=texto[:indice])
        label.after(100, animar_texto, label, texto, indice + 1)

def agregar_efecto_hover(boton, color_normal, color_hover):
    boton.bind("<Enter>", lambda e: boton.config(bg=color_hover))
    boton.bind("<Leave>", lambda e: boton.config(bg=color_normal))

def mostrar_ventana_principal():
    splash.destroy()
    main()

def mostrar_ayuda():
    messagebox.showinfo("Ayuda", "Ingresa una expresión lógica y presiona 'Generar tabla'.\n\n"
                                 "Puedes usar los símbolos lógicos que aparecen en los botones.\n\n"
                                 "Recuerda que no puedes exceder las 10 variables y debes usar letras minúsculas.")


splash = tk.Tk()
splash.title("Bienvenida")
splash.geometry("1000x600")
splash.configure(bg="#D7D2E6")
splash.eval('tk::PlaceWindow . center')
splash.state('zoomed')

mensaje = tk.Label(splash, text="", font=("Poppins", 52, "bold"), bg="#D7D2E6", fg="#342F3C")
mensaje.pack(pady=(235, 5))
animar_texto(mensaje, "¡Bienvenido, Usuario!")

submensaje = tk.Label(splash, text="Este programa es un generador de tablas de verdad, deberás", font=("Poppins", 20), bg="#D7D2E6", fg="#342F3C")
submensaje.pack(pady=0)
submensaje = tk.Label(splash, text="ingresar una expresión lógica de máximo 10 variables con letras minúsculas.", font=("Poppins", 20), bg="#D7D2E6", fg="#342F3C")
submensaje.pack(pady=0)

boton_comenzar = tk.Button(splash, text="Comenzar", font=("Poppins", 20, "bold"), bg="#68AAB9", fg="white",
                           activebackground="#90BCC6", activeforeground="white", bd=0, relief=tk.FLAT, width=14, height=2,
                           command=mostrar_ventana_principal)
boton_comenzar.pack(pady=25)
agregar_efecto_hover(boton_comenzar, "#68AAB9", "#90BCC6")

def main():
    def insertar_simbolo(simbolo):
        entrada.insert(tk.INSERT, simbolo)
    
    def limpiar():
        entrada.delete(0, tk.END)

        for item in tree.get_children():
            tree.delete(item)
        
        tree["columns"] = ()
        tree["show"] = ""

    ventana = tk.Tk()
    ventana.title("Generador de Tablas de Verdad")
    ventana.geometry("1000x600")
    ventana.configure(bg="#B1A5D4")
    ventana.state('zoomed')

    etiqueta = tk.Label(ventana, text="Ingrese la expresión lógica:", font=("Poppins", 20, "bold"), bg="#B1A5D4", fg="#342F3C")
    etiqueta.pack(pady=(35, 5))

    entrada = tk.Entry(ventana, width=80, font=("Poppins Light", 15), bg="#D7D2E6")
    entrada.pack(pady=7)

    frame_botones = tk.Frame(ventana, bg="#B1A5D4")
    frame_botones.pack()
    
    simbolos = ["¬", "∧", "∨", "→", "↔", "(", ")", "[", "]", "{", "}"]
    
    for simbolo in simbolos:
        boton = tk.Button(frame_botones, text=simbolo, width=6, height= 2, font=("Poppins", 13, "bold"),
                  bg="#D777A7", fg="white", activebackground="#D59DB9", activeforeground= "white", bd=0, relief=tk.FLAT,
                  command=lambda s=simbolo: insertar_simbolo(s))
        boton.pack(side=tk.LEFT, padx=4, pady=10)
        agregar_efecto_hover(boton, "#D777A7", "#D59DB9")
    
    boton_limpiar = tk.Button(frame_botones, text="Limpiar", width=8, height=2, font=("Poppins", 13, "bold"),
                  bg="#9E88C9", fg="white", activebackground="#B1A5D4", activeforeground="white", bd=0, relief=tk.FLAT,
                  command=limpiar)
    boton_limpiar.pack(side=tk.LEFT, padx=4)
    agregar_efecto_hover(boton_limpiar, "#9E88C9", "#A798D4")

    boton = tk.Button(ventana, text="  Generar tabla  ", font=("Poppins", 14), height=2,
                      bg="#68AAB9", fg="white", activebackground="#90BCC6", activeforeground="white", bd=0, relief=tk.FLAT,
                      command=lambda: generar_tabla(entrada.get(), tree))
    boton.pack(pady=(10, 0))
    agregar_efecto_hover(boton, "#68AAB9", "#90BCC6")

    style = ttk.Style()
    style.theme_use("default")
    
    style.configure("Treeview", background="#CFCBDB", fieldbackground="#CFCBDB", foreground="black")
    
    style.map("Treeview", background=[('selected', "#958BD6")], foreground=[('selected', 'white')])
    
    style.configure("Treeview.Heading", relief="flat", background="#CFCBDB", foreground="black")

    tree = ttk.Treeview(ventana)
    tree.pack(padx=20, pady=20, fill="both", expand=True)

    scrollbar = ttk.Scrollbar(ventana, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    boton_ayuda = tk.Button(ventana, text="Ayuda", font=("Poppins", 12, "bold"), bg="#9E88C9", fg="white",
                        activebackground="#A798D4", activeforeground="white", bd=0, relief=tk.FLAT,
                        command=mostrar_ayuda)
    boton_ayuda.pack(pady=(0, 0))
    agregar_efecto_hover(boton_ayuda, "#9E88C9", "#A798D4")

    ventana.mainloop()

def abrirventana():
    main()

splash.mainloop()
