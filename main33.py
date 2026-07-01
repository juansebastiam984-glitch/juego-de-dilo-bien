import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator
import random
import time
import tkinter as tk
from tkinter import messagebox, ttk

sample_rate = 44100
duration = 4  
max_errors = 3
score = 0
errors = 0

words_by_level = {
    "facil": ["gato", "perro", "manzana", "leche", "sol"],
    "medio": ["plátano", "escuela", "amigo", "ventana", "amarillo"],
    "dificil": ["tecnología", "universidad", "información", "pronunciación", "imaginación"]
}

lista_idiomas_random = ["en", "ru", "pt", "id", "pl", "it", "tr"]

idiomas_disponibles = {
    "Inglés": "en", "Ruso": "ru", "Español": "es", 
    "Portugués": "pt", "Indonesio": "id", "Polaco": "pl", 
    "Italiano": "it", "Turco": "tr"
}

translator = Translator()
lista_palabras = []
palabra_espanol = ""
traduccion_correcta = ""

def iniciar_juego():
    global score, errors, lista_palabras
    score = 0
    errors = 0
    modo = combo_modo.get().lower()
    nivel = combo_nivel.get().lower()
    lista_palabras = words_by_level[nivel].copy()
    btn_iniciar.config(state="disabled")
    combo_modo.config(state="disabled")
    combo_nivel.config(state="disabled")
    combo_idioma.config(state="disabled")
    actualizar_marcador()
    siguiente_ronda()

def siguiente_ronda():
    global palabra_espanol, traduccion_correcta, errors
    if errors >= max_errors:
        finalizar_juego(ganado=False)
        return
    if len(lista_palabras) == 0:
        finalizar_juego(ganado=True)
        return
    palabra_espanol = random.choice(lista_palabras)
    lista_palabras.remove(palabra_espanol)
    idioma_nombre = combo_idioma.get()
    idioma_codigo = idiomas_disponibles[idioma_nombre]
    modo = combo_modo.get().lower()
    try:
        traduccion_correcta = translator.translate(palabra_espanol, src="es", dest=idioma_codigo).text.strip().lower()
    except Exception:
        traduccion_correcta = ""
    if modo == "normal":
        palabra_pantalla = palabra_espanol.upper()
    else:
        idioma_pista = random.choice(lista_idiomas_random)
        try:
            palabra_pantalla = translator.translate(palabra_espanol, src="es", dest=idioma_pista).text.upper()
        except Exception:
            palabra_pantalla = palabra_espanol.upper()
    lbl_palabra.config(text=f"[ {palabra_pantalla} ]")
    lbl_estado.config(text="Presiona el boton para hablar (tienes 4 segundos).", fg="blue")
    btn_grabar.config(state="normal")

def procesar_audio():
    global score, errors
    btn_grabar.config(state="disabled")
    lbl_estado.config(text="Grabando... ¡HABLA AHORA!", fg="red")
    ventana.update()
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype="int16")
    sd.wait()
    wav.write("output.wav", sample_rate, recording)
    lbl_estado.config(text="Procesando audio...", fg="orange")
    ventana.update()
    idioma_nombre = combo_idioma.get()
    idioma_codigo = idiomas_disponibles[idioma_nombre]
    recognizer = sr.Recognizer()
    with sr.AudioFile("output.wav") as source:
        audio = recognizer.record(source)
    try:
        texto_pronunciado = recognizer.recognize_google(audio, language=idioma_codigo).strip().lower()
        lbl_escuchado.config(text=f"El sistema escucho: '{texto_pronunciado}'")
    except sr.UnknownValueError:
        texto_pronunciado = ""
        lbl_escuchado.config(text="El sistema no pudo reconocer la voz.")
    except sr.RequestError:
        messagebox.showerror("Error", "Error de conexion con el servicio de voz.")
        return
    if texto_pronunciado == traduccion_correcta:
        score += 1
        messagebox.showinfo("Correcto", f"Has ganado un punto.\nLa traduccion era: {traduccion_correcta}")
    else:
        errors += 1
        messagebox.showerror("Incorrecto", f"La traduccion correcta era: '{traduccion_correcta}'")
    actualizar_marcador()
    siguiente_ronda()

def actualizar_marcador():
    lbl_marcador.config(text=f"Puntuacion: {score}  |  Vidas restantes: {max_errors - errors}")

def finalizar_juego(ganado):
    lbl_palabra.config(text="---")
    btn_grabar.config(state="disabled")
    if ganado:
        messagebox.showinfo("Felicidades", f"¡Has completado el nivel!\nPuntuacion final: {score} puntos.")
    else:
        messagebox.showwarning("Fin del juego", f"Te has quedado sin vidas.\nPuntuacion final: {score} puntos.")
    btn_iniciar.config(state="normal")
    combo_modo.config(state="normal")
    combo_nivel.config(state="normal")
    combo_idioma.config(state="normal")

ventana = tk.Tk()
ventana.title("¡DILO BIEN!")
ventana.geometry("480x530")
ventana.resizable(False, False)

lbl_titulo = tk.Label(ventana, text="¡DILO BIEN!", font=("Arial", 22, "bold"))
lbl_titulo.pack(pady=10)

frame_config = tk.LabelFrame(ventana, text=" Configuracion del Juego ", padx=10, pady=10)
frame_config.pack(pady=10, fill="x", padx=20)

tk.Label(frame_config, text="Modo de Juego:").grid(row=0, column=0, sticky="w", pady=5)
combo_modo = ttk.Combobox(frame_config, values=["Normal", "Extremo"], state="readonly")
combo_modo.grid(row=0, column=1, pady=5, padx=10)
combo_modo.current(0)

tk.Label(frame_config, text="Dificultad:").grid(row=1, column=0, sticky="w", pady=5)
combo_nivel = ttk.Combobox(frame_config, values=["Facil", "Medio", "Dificil"], state="readonly")
combo_nivel.grid(row=1, column=1, pady=5, padx=10)
combo_nivel.current(0)

tk.Label(frame_config, text="Idioma a hablar:").grid(row=2, column=0, sticky="w", pady=5)
combo_idioma = ttk.Combobox(frame_config, values=list(idiomas_disponibles.keys()), state="readonly")
combo_idioma.grid(row=2, column=1, pady=5, padx=10)
combo_idioma.current(0)

btn_iniciar = tk.Button(frame_config, text="Iniciar Desafio", command=iniciar_juego, bg="green", fg="white", font=("Arial", 10, "bold"))
btn_iniciar.grid(row=3, column=0, columnspan=2, pady=10, sticky="we")

frame_juego = tk.LabelFrame(ventana, text=" Zona de Juego ", padx=10, pady=10)
frame_juego.pack(pady=10, fill="both", expand=True, padx=20)

lbl_marcador = tk.Label(frame_juego, text="Puntuacion: 0  |  Vidas restantes: 3", font=("Arial", 11, "bold"))
lbl_marcador.pack(pady=5)

tk.Label(frame_juego, text="Palabra a traducir:", font=("Arial", 10)).pack(pady=5)
lbl_palabra = tk.Label(frame_juego, text="---", font=("Arial", 18, "bold"), fg="darkgreen")
lbl_palabra.pack(pady=5)

btn_grabar = tk.Button(frame_juego, text="Grabar Voz (4s)", command=procesar_audio, state="disabled", font=("Arial", 11, "bold"), bg="lightblue")
btn_grabar.pack(pady=10)

lbl_estado = tk.Label(frame_juego, text="Configura el juego e inicia para empezar.", font=("Arial", 9, "italic"))
lbl_estado.pack(pady=5)

lbl_escuchado = tk.Label(frame_juego, text="", font=("Arial", 10, "bold"), fg="purple")
lbl_escuchado.pack(pady=5)

ventana.mainloop()