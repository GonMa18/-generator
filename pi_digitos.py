from math import isqrt
from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox

CHUD_A = 13591409
CHUD_B = 545140134
CHUD_C3_OVER_24 = 10939058860032000  # 640320^3 / 24
BS_BASE = 32  # bloque iterativo para reducir overhead recursivo

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

try:
    import gmpy2  # type: ignore

    GMPY2_DISPONIBLE = True
except ImportError:
    gmpy2 = None
    GMPY2_DISPONIBLE = False


def _rango_iterativo(a: int, b: int) -> tuple[int, int, int]:
    p_total = 1
    q_total = 1
    t_total = 0

    for k in range(a, b):
        if k == 0:
            p = 1
            q = 1
            t = CHUD_A
        else:
            p = (6 * k - 5) * (2 * k - 1) * (6 * k - 1)
            q = k * k * k * CHUD_C3_OVER_24
            t = p * (CHUD_A + CHUD_B * k)
            if k & 1:
                t = -t

        t_total = t_total * q + p_total * t
        p_total *= p
        q_total *= q

    return p_total, q_total, t_total


def _binary_splitting(a: int, b: int) -> tuple[int, int, int]:
    if b - a <= BS_BASE:
        return _rango_iterativo(a, b)

    m = (a + b) // 2
    p1, q1, t1 = _binary_splitting(a, m)
    p2, q2, t2 = _binary_splitting(m, b)
    p = p1 * p2
    q = q1 * q2
    t = t1 * q2 + p1 * t2
    return p, q, t


def calcular_pi_cadena(digitos: int) -> str:
    if digitos == 0:
        return "3"

    extra = 10  # margen para redondeo
    total = digitos + extra
    terminos = total // 14 + 1

    _, q, t = _binary_splitting(0, terminos)

    if GMPY2_DISPONIBLE:
        escala = gmpy2.mpz(10) ** total
        sqrt_c = gmpy2.isqrt(gmpy2.mpz(10005) * escala * escala)
        pi_escalado = (gmpy2.mpz(q) * 426880 * sqrt_c) // gmpy2.mpz(t)
    else:
        escala = 10 ** total
        sqrt_c = isqrt(10005 * escala * escala)
        pi_escalado = (q * 426880 * sqrt_c) // t

    # Redondear quitando digitos de guardia
    pi_redondeado = (pi_escalado + 5 * (10 ** (extra - 1))) // (10**extra)

    texto = str(pi_redondeado)
    if len(texto) <= digitos:
        texto = texto.zfill(digitos + 1)
    return f"{texto[0]}.{texto[1:digitos + 1]}"


def guardar_en_txt(contenido: str) -> Path:
    ruta = Path(__file__).with_name("pi_digitos.txt")
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


def calcular_y_guardar(ventana: tk.Tk, entrada: tk.Entry) -> None:
    valor = entrada.get().strip()
    try:
        x = int(valor)
        if x < 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Introduce un numero entero no negativo.")
        return

    salida = calcular_pi_cadena(x)
    ruta = guardar_en_txt(salida)
    messagebox.showinfo("Exito", f"Se guardaron {x} digitos en:\n{ruta}")
    ventana.destroy()


def main() -> None:
    ventana = tk.Tk()
    ventana.title("Generador de Pi")
    ventana.attributes("-topmost", True)
    ventana.resizable(False, False)
    ventana.configure(bg="#0B1020")

    ancho = 440
    alto = 240
    pantalla_ancho = ventana.winfo_screenwidth()
    pantalla_alto = ventana.winfo_screenheight()
    pos_x = (pantalla_ancho - ancho) // 2
    pos_y = (pantalla_alto - alto) // 2
    ventana.geometry(f"{ancho}x{alto}+{pos_x}+{pos_y}")

    tarjeta = tk.Frame(
        ventana,
        bg="#131A2A",
        padx=20,
        pady=20,
        highlightbackground="#2A3653",
        highlightthickness=1,
    )
    tarjeta.pack(padx=20, pady=20, fill="both", expand=True)

    tk.Label(
        tarjeta,
        text="Digitos de pi",
        bg="#131A2A",
        fg="#E8EEFF",
        font=("Segoe UI Semibold", 17),
    ).grid(row=0, column=0, sticky="w")

    subtitulo = "Introduce cuantos digitos quieres guardar en TXT:"
    if GMPY2_DISPONIBLE:
        subtitulo += " (modo turbo activo)"

    tk.Label(
        tarjeta,
        text=subtitulo,
        bg="#131A2A",
        fg="#AAB7D5",
        font=("Segoe UI", 10),
    ).grid(row=1, column=0, pady=(8, 8), sticky="w")

    entrada = tk.Entry(
        tarjeta,
        width=28,
        font=("Consolas", 12),
        bg="#0E1528",
        fg="#F4F7FF",
        insertbackground="#F4F7FF",
        relief="flat",
        highlightthickness=1,
        highlightbackground="#2A3653",
        highlightcolor="#4CC9F0",
    )
    entrada.grid(row=2, column=0, pady=(0, 16), sticky="w")
    entrada.focus_set()

    boton = tk.Button(
        tarjeta,
        text="Calcular y Guardar",
        command=lambda: calcular_y_guardar(ventana, entrada),
        font=("Segoe UI Semibold", 10),
        bg="#22D3EE",
        fg="#0B1020",
        activebackground="#67E8F9",
        activeforeground="#0B1020",
        relief="flat",
        bd=0,
        padx=16,
        pady=8,
        cursor="hand2",
    )
    boton.grid(row=3, column=0, sticky="w")

    ventana.bind("<Return>", lambda _event: calcular_y_guardar(ventana, entrada))

    ventana.mainloop()


if __name__ == "__main__":
    main()
