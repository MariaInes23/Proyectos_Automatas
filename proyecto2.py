import tkinter as tk
from tkinter import ttk, messagebox

def ejecutar_simplificacion():
    texto = entrada_expr.get()
    if not texto.strip():
        messagebox.showwarning("Atención", "Debes ingresar una expresión booleana.")
        return
    try:
        expresion = analizar_expresion(texto)
        pasos, expresion_final = simplificar_con_pasos(expresion)

        area_pasos.config(state='normal')
        area_pasos.delete('1.0', tk.END)
        
        for i, (regla, s) in enumerate(pasos):
            if i == 0:
                area_pasos.insert(tk.END, f"{s}\n", "expr_inicial")
            else:
                area_pasos.insert(tk.END, f"Paso {i}: ", "paso")
                area_pasos.insert(tk.END, f"{s}    ", "expr")
                if regla:
                    area_pasos.insert(tk.END, f"[{regla}]\n", "regla")
        area_pasos.insert(tk.END, "\nResultado final: " + str(expresion_final), "final")
        area_pasos.config(state='disabled')
    except Exception as e:
        messagebox.showerror("Error de análisis", str(e))

# Ventana principal
ventana = tk.Tk()
ventana.title("Simplificador Booleano — Paso a Paso")
ventana.state("zoomed") 

# Marco principal
marco = tk.Frame(ventana, bg="#e0f7fa", padx=30, pady=30)
marco.pack(fill='both', expand=True)

# Etiqueta
etiqueta = tk.Label(
    marco, 
    text="Ingresa expresión:", 
    font=("Consolas", 22, "bold"), 
    fg="#006064", 
    bg="#e0f7fa"
)
etiqueta.grid(row=0, column=0, sticky='w', pady=10)

# Entrada de expresión
entrada_expr = ttk.Entry(marco, width=80, font=("Consolas", 28))
entrada_expr.grid(row=1, column=0, sticky='we', pady=6)
  

# Estilo mejorado para el botón
estilo = ttk.Style()
estilo.theme_use('clam')  

estilo.configure(
    "BotonGrande.TButton",
    font=("Consolas", 20, "bold"),
    foreground="white",
    background="#00796b",
    padding=12,
    borderwidth=0,
    focusthickness=3,
    focuscolor='none'
)
estilo.map(
    "BotonGrande.TButton",
    background=[('active', '#004d40'), ('!disabled', '#00796b')],
    foreground=[('active', 'white'), ('!disabled', 'white')]
)

boton = ttk.Button(
    marco,
    text="Simplificar paso a paso",
    command=ejecutar_simplificacion,
    style="BotonGrande.TButton"
)
boton.grid(row=1, column=1, padx=10, pady=6, ipadx=25, ipady=15)

# Ayuda sobre la expresión
ayuda_lbl = tk.Label(
    marco,
    text="(Puede usar +, *, (). Para la negación usar ' o ´. Se pueden usar todas la letras del abecedario)",
    fg="#004d40",
    bg="#e0f7fa",
    font=("Consolas", 18)
)
ayuda_lbl.grid(row=2, column=0, columnspan=2, sticky='w', pady=4)

# Área de pasos
area_pasos = tk.Text(
    marco, 
    height=22, 
    wrap='word', 
    font=("Consolas", 18), 
    bg="#ffffff", 
    fg="#222", 
    relief="groove", 
    borderwidth=2
)
area_pasos.grid(row=3, column=0, columnspan=2, sticky='nsew', pady=10)

# Scrollbar
scroll = ttk.Scrollbar(marco, command=area_pasos.yview)
scroll.grid(row=3, column=2, sticky='ns', padx=(0,10))
area_pasos['yscrollcommand'] = scroll.set
area_pasos.config(state='disabled')

# Configuración de colores en los pasos
area_pasos.tag_config("expr_inicial", foreground="#01579b", font=("Consolas", 26, "bold"))
area_pasos.tag_config("paso", foreground="#e65100", font=("Consolas", 24, "bold"))
area_pasos.tag_config("expr", foreground="#263238", font=("Consolas", 22))
area_pasos.tag_config("regla", foreground="#30ac36", font=("Consolas", 22, "italic"))
area_pasos.tag_config("final", foreground="#b71c1c", font=("Consolas", 26, "bold"))


marco.rowconfigure(3, weight=1)
marco.columnconfigure(0, weight=1)

ventana.mainloop()


def es_complemento(a, b): 
    return (isinstance(a, No) and a.hijo == b) or (isinstance(b, No) and b.hijo == a) 

def contiene(nodo, objetivo): 
    if nodo == objetivo: 
        return True 
    if isinstance(nodo, (Y, O)): 
        return any(contiene(c, objetivo) for c in nodo.hijos) 
    if isinstance(nodo, No): 
        return contiene(nodo.hijo, objetivo) 
    return False 

def a_cadena(expr): 
    return str(expr) 

def aplicar_reglas_una_vez(nodo): 

    if isinstance(nodo, No): 
        nuevo_hijo, regla = aplicar_reglas_una_vez(nodo.hijo) 
        if regla: 
            return (No(nuevo_hijo), regla) 

    if isinstance(nodo, Y) or isinstance(nodo, O): 
        for idx, h in enumerate(nodo.hijos): 
            nuevo_h, regla = aplicar_reglas_una_vez(h) 
            if regla: 
                nuevos_hijos = list(nodo.hijos) 
                nuevos_hijos[idx] = nuevo_h 
                nodo2 = Y(*nuevos_hijos) if isinstance(nodo, Y) else O(*nuevos_hijos) 
                return (nodo2, regla) 

    if isinstance(nodo, O): 
        pass   
    if isinstance(nodo, Y): 
        pass 

    if isinstance(nodo, O): 
        cs = nodo.hijos 
        for i in range(len(cs)): 
            for j in range(i+1, len(cs)): 
                if es_complemento(cs[i], cs[j]): 
                    return (Constante(1), "Complemento: A + A' = 1") 
    if isinstance(nodo, Y): 
        cs = nodo.hijos 
        for i in range(len(cs)): 
            for j in range(i+1, len(cs)): 
                if es_complemento(cs[i], cs[j]): 
                    return (Constante(0), "Complemento: A · A' = 0") 

    if isinstance(nodo, Y): 
        if any(isinstance(c, Constante) and c.valor == 1 for c in nodo.hijos): 
            resto = [c for c in nodo.hijos if not (isinstance(c, Constante) and c.valor == 1)] 
            if not resto: 
                resto = [Constante(1)] 
            return ((resto[0] if len(resto) == 1 else Y(*resto)), "Identidad: A · 1 = A") 
    if isinstance(nodo, O): 
        if any(isinstance(c, Constante) and c.valor == 0 for c in nodo.hijos): 
            resto = [c for c in nodo.hijos if not (isinstance(c, Constante) and c.valor == 0)] 
            if not resto: 
                resto = [Constante(0)] 
            return ((resto[0] if len(resto) == 1 else O(*resto)), "Identidad: A + 0 = A") 

    if isinstance(nodo, O): 
        if any(isinstance(c, Constante) and c.valor == 1 for c in nodo.hijos): 
            return (Constante(1), "Dominación: A + 1 = 1") 
    if isinstance(nodo, Y): 
        if any(isinstance(c, Constante) and c.valor == 0 for c in nodo.hijos): 
            return (Constante(0), "Dominación: A · 0 = 0") 

    if isinstance(nodo, Y): 
        ors = [c for c in nodo.hijos if isinstance(c, O)] 
        if ors: 
            or_nodo = ors[0] 
            otros = [c for c in nodo.hijos if c is not or_nodo] 
            nuevos = [] 
            for termino in or_nodo.hijos: 
                nuevos.append(Y(*(otros + [termino]))) 
            return (O(*nuevos), "Distributiva: A(B+C)=AB+AC") 

    if isinstance(nodo, O): 
        cs = nodo.hijos 
        for i in range(len(cs)): 
            for j in range(i+1, len(cs)): 
                a, b = cs[i], cs[j] 
                if isinstance(a, Y) and isinstance(b, Y): 
                    set_a = set(a.hijos) 
                    set_b = set(b.hijos) 
                    comunes = list(set_a.intersection(set_b)) 
                    if comunes: 
                        f = comunes[0] 
                        resto_a = [x for x in a.hijos if x != f] 
                        resto_b = [x for x in b.hijos if x != f] 
                        izq = Y(*resto_a) if len(resto_a) > 1 else (resto_a[0] if resto_a else Constante(1)) 
                        der = Y(*resto_b) if len(resto_b) > 1 else (resto_b[0] if resto_b else Constante(1)) 
                        nuevo = Y(f, O(izq, der)) 
                        otros = [cs[k] for k in range(len(cs)) if k not in (i, j)] 
                        if otros: 
                            return (O(nuevo, *otros), "Factorización: AB+AC=A(B+C)") 
                        else: 
                            return (nuevo, "Factorización: AB+AC=A(B+C)") 

    if isinstance(nodo, O): 
        cs = nodo.hijos 
        for i in range(len(cs)): 
            for j in range(len(cs)): 
                if i == j: 
                    continue 
                x, y = cs[i], cs[j] 
                if isinstance(y, Y) and any(ch == x for ch in y.hijos): 
                    otro = [ch for ch in y.hijos if ch != x] 
                    Y_ = otro[0] if len(otro) == 1 else Y(*otro) 
                    nuevo = Y(x, O(Constante(1), Y_)) 
                    otros = [cs[k] for k in range(len(cs)) if k not in (i, j)] 
                    if otros: 
                        return (O(nuevo, *otros), "Factorización: A + A·B = A(1+B)") 
                    return (nuevo, "Factorización: A + A·B = A(1+B)") 

    if isinstance(nodo, O): 
        cs = nodo.hijos 
        for i in range(len(cs)): 
            for j in range(len(cs)): 
                if i == j: 
                    continue 
                x, y = cs[i], cs[j] 
                if isinstance(y, Y) and any(ch == x for ch in y.hijos): 
                    return (x.copiar(), "Absorción: A + A·B = A") 
    if isinstance(nodo, Y): 
        cs = nodo.hijos 
        for i in range(len(cs)): 
            for j in range(len(cs)): 
                if i == j: 
                    continue 
                x, y = cs[i], cs[j] 
                if isinstance(y, O) and any(ch == x for ch in y.hijos): 
                    return (x.copiar(), "Absorción: A(A+B) = A") 

    if isinstance(nodo, No): 
        c = nodo.hijo 
        if isinstance(c, Y): 
            return (O(*[No(k) for k in c.hijos]), "De Morgan: ~(AB)=A'+B'") 
        if isinstance(c, O): 
            return (Y(*[No(k) for k in c.hijos]), "De Morgan: ~(A+B)=A'B'") 

    return (nodo, None) 


def simplificar_con_pasos(expr): 
    pasos = [] 
    actual = expr 
    pasos.append(("Expresión inicial", a_cadena(actual))) 
    MAX_PASOS = 60 
    for _ in range(MAX_PASOS): 
        nuevo, regla = aplicar_reglas_una_vez(actual) 
        if not regla: 
            break 
        pasos.append((regla, a_cadena(nuevo))) 
        actual = nuevo 
    return pasos, actual


class AnalizadorLexico:
    def __init__(self, cadena):
        cadena = cadena.replace('’', "'").replace('´', "'")
        self.cadena = ''.join(ch for ch in cadena if ch not in [' ', '\t', '\n'])
        self.i = 0

    def mirar(self):
        return self.cadena[self.i] if self.i < len(self.cadena) else None

    def obtener(self):
        ch = self.mirar()
        if ch is not None:
            self.i += 1
        return ch


def analizar_expresion(texto):
    lx = AnalizadorLexico(texto)
    nodo = analizar_o(lx)
    if lx.mirar() is not None:
        raise ValueError(f"Entrada inesperada en posición {lx.i}: '{lx.mirar()}'")
    return nodo


def analizar_o(lx):
    izquierda = analizar_y(lx)
    while lx.mirar() == '+':
        lx.obtener()
        derecha = analizar_y(lx)
        izquierda = O(izquierda, derecha)
    return izquierda


def analizar_y(lx):
    izquierda = analizar_factor(lx)
    while True:
        ch = lx.mirar()
        if ch is None or ch in [')', '+']:
            break
        if ch == '*':
            lx.obtener()
            derecha = analizar_factor(lx)
            izquierda = Y(izquierda, derecha)
        else:
            if ch.isalpha() or ch == '(' or ch == '0' or ch == '1' or ch == '~' or ch == "'":
                derecha = analizar_factor(lx)
                izquierda = Y(izquierda, derecha)
            else:
                break
    return izquierda


def analizar_factor(lx):
    ch = lx.mirar()
    if ch is None:
        raise ValueError("Expresión incompleta.")

    if ch == '(':
        lx.obtener()
        nodo = analizar_o(lx)
        if lx.obtener() != ')':
            raise ValueError("Falta cerrar paréntesis.")
        if lx.mirar() == "'":
            lx.obtener()
            return No(nodo)
        return nodo

    if ch == '0' or ch == '1':
        lx.obtener()
        nodo = Constante(int(ch))
        if lx.mirar() == "'":
            lx.obtener()
            return No(nodo)  
        return nodo

    if ch == '~':  
        lx.obtener()
        return No(analizar_factor(lx))

    if ch == "'": 
        lx.obtener()
        return No(analizar_factor(lx))

    if ch.isalpha():
        nombre = lx.obtener()
        nodo = Variable(nombre.upper())
        if lx.mirar() == "'":
            lx.obtener()
            nodo = No(nodo)
        return nodo

    raise ValueError(f"Carácter inesperado: '{ch}' en posición {lx.i}")

class Nodo:
    def copiar(self):
        raise NotImplementedError

class Constante(Nodo):
    def __init__(self, valor):  
        self.valor = 1 if str(valor) == '1' else 0

    def __eq__(self, otro): 
        return isinstance(otro, Constante) and self.valor == otro.valor

    def __hash__(self): 
        return hash(('Constante', self.valor))

    def __str__(self): 
        return '1' if self.valor == 1 else '0'

    def copiar(self): 
        return Constante(self.valor)


class Variable(Nodo):
    def __init__(self, nombre):
        self.nombre = nombre

    def __eq__(self, otro): 
        return isinstance(otro, Variable) and self.nombre == otro.nombre

    def __hash__(self): 
        return hash(('Variable', self.nombre))

    def __str__(self): 
        return self.nombre

    def copiar(self): 
        return Variable(self.nombre)


class No(Nodo):
    def __init__(self, hijo):
        self.hijo = hijo

    def __eq__(self, otro): 
        return isinstance(otro, No) and self.hijo == otro.hijo

    def __hash__(self): 
        return hash(('No', self.hijo))

    def __str__(self):
        if isinstance(self.hijo, Variable):
            return f"{self.hijo}'"
        return f"({self.hijo})'"

    def copiar(self): 
        return No(self.hijo.copiar())


class Y(Nodo): 
    def __init__(self, *hijos):
        operaciones = []
        for h in hijos:
            if isinstance(h, Y):
                operaciones.extend(h.hijos)
            else:
                operaciones.append(h)

        unico = []
        visto = set()
        for o in operaciones:
            if o not in visto:
                unico.append(o)
                visto.add(o)

        self.hijos = sorted(unico, key=lambda x: str(x))

    def __eq__(self, otro):
        return isinstance(otro, Y) and self.hijos == otro.hijos

    def __hash__(self):
        return hash(('Y', tuple(self.hijos)))

    def __str__(self):

        partes = []
        for h in self.hijos:
            if isinstance(h, O):
                partes.append(f"({h})")
            else:
                partes.append(str(h))
        return ''.join(partes)

    def copiar(self): 
        return Y(*[h.copiar() for h in self.hijos])


class O(Nodo):  
    def __init__(self, *hijos):
        operaciones = []
        for h in hijos:
            if isinstance(h, O):
                operaciones.extend(h.hijos)
            else:
                operaciones.append(h)

        unico = []
        visto = set()
        for o in operaciones:
            if o not in visto:
                unico.append(o)
                visto.add(o)

        self.hijos = sorted(unico, key=lambda x: str(x))

    def __eq__(self, otro):
        return isinstance(otro, O) and self.hijos == otro.hijos

    def __hash__(self):
        return hash(('O', tuple(self.hijos)))

    def __str__(self):
        return ' + '.join(str(h) for h in self.hijos)

    def copiar(self): 
        return O(*[h.copiar() for h in self.hijos])
