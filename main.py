import pygame
import sys
import math
import random
import os
import wave
import struct

# =========================================================
#   --- GENERADOR DE AUDIO REALISTA (SÍNTESIS ORGÁNICA) ---
# =========================================================
def crear_archivos_audio():
    nombre_disparo = "disparo.wav"
    if not os.path.exists(nombre_disparo):
        frecuencia_muestreo = 44100
        duracion = 0.25
        num_muestras = int(frecuencia_muestreo * duracion)
        archivo_wav = wave.open(nombre_disparo, 'w')
        archivo_wav.setparams((1, 2, frecuencia_muestreo, num_muestras, 'NONE', 'not compressed'))
        valores = []
        for i in range(num_muestras):
            tiempo = i / frecuencia_muestreo
            frecuencia = 350 * math.exp(-35 * tiempo)
            ruido = random.uniform(-1.0, 1.0) * math.exp(-12 * tiempo)
            onda = math.sin(2 * math.pi * frecuencia * tiempo) * math.exp(-18 * tiempo)
            señal = (onda * 0.3) + (ruido * 0.7)
            señal = max(-1.0, min(1.0, señal))
            valores.append(struct.pack('<h', int(señal * 32767)))
        archivo_wav.writeframes(b''.join(valores))
        archivo_wav.close()

    nombre_zombie = "zombie.wav"
    if not os.path.exists(nombre_zombie):
        frecuencia_muestreo = 44100
        duracion = 0.85
        num_muestras = int(frecuencia_muestreo * duracion)
        archivo_wav = wave.open(nombre_zombie, 'w')
        archivo_wav.setparams((1, 2, frecuencia_muestreo, num_muestras, 'NONE', 'not compressed'))
        valores = []
        for i in range(num_muestras):
            tiempo = i / frecuencia_muestreo
            mod_garganta_1 = math.sin(2 * math.pi * 45 * tiempo)
            mod_garganta_2 = math.cos(2 * math.pi * 12 * tiempo)
            frec_base = 65 + (mod_garganta_1 * 20) + (mod_garganta_2 * 15)
            onda_1 = math.sin(2 * math.pi * frec_base * tiempo)
            onda_2 = math.sin(2 * math.pi * (frec_base * 1.5) * tiempo) * 0.4
            ruido_aspero = random.uniform(-1.0, 1.0) * 0.85
            envolvente = math.sin(math.pi * (tiempo / duracion)) ** 1.5
            señal = (onda_1 + onda_2 + ruido_aspero) * envolvente * 0.4
            señal = max(-1.0, min(1.0, señal))
            valores.append(struct.pack('<h', int(señal * 32767)))
        archivo_wav.writeframes(b''.join(valores))
        archivo_wav.close()

    nombre_quejido = "quejido.wav"
    if not os.path.exists(nombre_quejido):
        frecuencia_muestreo = 44100
        duracion = 0.22
        num_muestras = int(frecuencia_muestreo * duracion)
        archivo_wav = wave.open(nombre_quejido, 'w')
        archivo_wav.setparams((1, 2, frecuencia_muestreo, num_muestras, 'NONE', 'not compressed'))
        valores = []
        for i in range(num_muestras):
            tiempo = i / frecuencia_muestreo
            frec_dolor = 220 * math.exp(-8 * tiempo)
            onda = math.sin(2 * math.pi * frec_dolor * tiempo)
            ruido = random.uniform(-1.0, 1.0) * 0.3 * math.exp(-15 * tiempo)
            envolvente = (1.0 - (tiempo / duracion))
            señal = (onda + ruido) * envolvente * 0.6
            señal = max(-1.0, min(1.0, señal))
            valores.append(struct.pack('<h', int(señal * 32767)))
        archivo_wav.writeframes(b''.join(valores))
        archivo_wav.close()

crear_archivos_audio()

# Inicialización de Pygame
pygame.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(24)

# Pantalla HD Escalada (Adaptable a ventanas móviles si usas emuladores)
ANCHO = 1000
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Metal Slug: Zombie Outbreak - Mobile Edition")

reloj = pygame.time.Clock()
FPS = 144  

# Carga de Sonidos
try:
    SONIDO_DISPARO = pygame.mixer.Sound("disparo.wav")
    SONIDO_ZOMBIE = pygame.mixer.Sound("zombie.wav")
    SONIDO_QUEJIDO = pygame.mixer.Sound("quejido.wav")
    
    SONIDO_DISPARO.set_volume(0.4)
    SONIDO_ZOMBIE.set_volume(0.45) 
    SONIDO_QUEJIDO.set_volume(0.6)
except Exception:
    SONIDO_DISPARO = SONIDO_ZOMBIE = SONIDO_QUEJIDO = pygame.mixer.Sound(buffer=bytearray(100))

# --- PALETA DE COLORES ORIGINALES DEL MAPA ---
CIELO_GRADIENTE_TOP = (12, 14, 24)      
CIELO_GRADIENTE_BOT = (38, 28, 44)      
COLOR_PIEL_HUMANA = (235, 172, 125)
COLOR_PIEL_HURT = (255, 100, 100)
COLOR_ZOMBIE_VERDE = (68, 112, 75)      
COLOR_ZOMBIE_BOSS = (110, 48, 135)      
COLOR_ZOMBIE_REY = (55, 70, 90)       
COLOR_ZOMBIE_DIOS = (165, 18, 18)       
COLOR_SANGRE = (135, 8, 8) 
COLOR_ORO = (230, 175, 20)

MILITAR_PRIMARIO = (55, 75, 40)
MILITAR_BORDADO = (205, 165, 60)  
SUELO_ASFALTO = (45, 45, 48)

NIVEL_SUELO = ALTO - 120
LONGITUD_MAPA = 4000  

# --- GENERACIÓN DEL ESCENARIO ORIGINAL ---
nubes_fondo = [{"x": random.randint(0, LONGITUD_MAPA), "y": random.randint(20, 140), "ancho": random.randint(120, 250), "alto": random.randint(25, 45), "velocidad": random.uniform(0.1, 0.3)} for _ in range(25)]
edificios_fondo = []
for i in range(0, LONGITUD_MAPA, 200):
    ancho_ed = random.randint(180, 280)
    alto_ed = random.randint(300, 480)
    ventanas = [(col, fila, random.choice([(240, 230, 140), (255, 255, 200)])) for fila in range(NIVEL_SUELO - alto_ed + 30, NIVEL_SUELO - 20, 40) for col in range(20, ancho_ed - 20, 25) if random.random() > 0.4]
    edificios_fondo.append({"x": i + random.randint(-30, 30), "y": NIVEL_SUELO - alto_ed, "ancho": ancho_ed, "alto": alto_ed, "color_base": (random.randint(40, 55), random.randint(38, 48), random.randint(45, 55)), "color_sombra": (random.randint(25, 35), random.randint(22, 30), random.randint(28, 38)), "ventanas": ventanas})

detalles_calle = [{"x": x_c, "tipo": "linea_carretera"} for x_c in range(0, LONGITUD_MAPA, 160)]
estructuras_mapa = [{"x": i, "tipo": random.choice(["sacos_arena", "poste_destruido", "caja_municion"])} for i in range(300, LONGITUD_MAPA - 500, 380)]

# --- CLASES ---
class JugadorMilitar:
    def __init__(self):
        self.x = 150
        self.y = NIVEL_SUELO - 95
        self.ancho = 52
        self.alto = 95
        self.vel_x = 3.6  
        self.vel_y = 0
        self.esta_saltando = False
        self.direccion = 1
        self.frame_anim = 0
        self.puntos = 0
        self.vida = 500  
        self.invulnerable = 0

    def actualizar(self, comandos_movil, bloqueo_jefe):
        mover = 0
        # 📱 Ahora lee el estado de los botones virtuales del móvil
        if comandos_movil["izquierda"]:
            mover = -self.vel_x
            self.direccion = -1
            self.frame_anim += 0.16
        if comandos_movil["derecha"]:
            limite_fase = (bloqueo_jefe == "boss" and self.x >= 800) or (bloqueo_jefe == "rey" and self.x >= 1600) or (bloqueo_jefe == "dios" and self.x >= 2400)
            if not limite_fase:
                mover = self.vel_x
                self.direccion = 1
                self.frame_anim += 0.16
        
        self.x += mover
        if self.x < 0: self.x = 0
        if self.x > LONGITUD_MAPA - self.ancho: self.x = LONGITUD_MAPA - self.ancho

        if comandos_movil["saltar"] and not self.esta_saltando:
            self.vel_y = -11.5
            self.esta_saltando = True

        self.vel_y += 0.35  
        self.y += self.vel_y

        if self.y >= NIVEL_SUELO - self.alto:
            self.y = NIVEL_SUELO - self.alto
            self.vel_y = 0
            self.esta_saltando = False

        if self.invulnerable > 0: self.invulnerable -= 1

    def recibir_daño(self):
        if self.invulnerable == 0:
            self.vida -= 10
            self.invulnerable = 70  
            SONIDO_QUEJIDO.play() 

    def dibujar(self, superficie, scroll):
        if self.invulnerable % 6 in [1, 2, 3]: return
        px = self.x - scroll
        py = self.y
        bob = int(math.sin(self.frame_anim) * 3.5) if not self.esta_saltando else 0

        # Piernas y botas
        pygame.draw.rect(superficie, (40, 50, 30), (px + 12, py + 65 + bob, 13, 30))
        pygame.draw.rect(superficie, (40, 50, 30), (px + 28, py + 65 + bob, 13, 30))
        pygame.draw.rect(superficie, (20, 20, 20), (px + 10, py + 90 + bob, 16, 8)) 
        pygame.draw.rect(superficie, (20, 20, 20), (px + 27, py + 90 + bob, 16, 8))

        # Chaqueta militar
        pygame.draw.rect(superficie, MILITAR_PRIMARIO, (px + 8, py + 26 + bob, 36, 42), border_radius=4)
        pygame.draw.line(superficie, MILITAR_BORDADO, (px + 10, py + 32 + bob), (px + 16, py + 32 + bob), 3) 
        pygame.draw.line(superficie, MILITAR_BORDADO, (px + 36, py + 32 + bob), (px + 42, py + 32 + bob), 3) 
        pygame.draw.rect(superficie, (15, 15, 15), (px + 23, py + 26 + bob, 6, 42)) 

        # Cabeza y rostro
        color_rostro = COLOR_PIEL_HURT if self.invulnerable > 0 else COLOR_PIEL_HUMANA
        pygame.draw.circle(superficie, color_rostro, (px + 26, py + 14 + bob), 12)
        pygame.draw.rect(superficie, (65, 80, 45), (px + 13, py + 1, 26, 12), border_radius=3) 

        # Ojos
        e_y = py + 12 + bob
        if self.direccion == 1:
            pygame.draw.circle(superficie, (255, 255, 255), (px + 31, e_y), 3)
            pygame.draw.circle(superficie, (10, 40, 90), (px + 32, e_y), 1.5) 
            pygame.draw.rect(superficie, (25, 25, 25), (px + 35, py + 34 + bob, 28, 7)) 
        else:
            pygame.draw.circle(superficie, (255, 255, 255), (px + 21, e_y), 3)
            pygame.draw.circle(superficie, (10, 40, 90), (px + 20, e_y), 1.5)
            pygame.draw.rect(superficie, (25, 25, 25), (px - 11, py + 34 + bob, 28, 7))

class ZombieEnemigo:
    def __init__(self, x, tipo_zombie="normal"):
        self.tipo = tipo_zombie  
        if self.tipo == "dios":
            self.ancho, self.alto, self.vel, self.vida = 140, 210, 0.45, 2500
            self.nombre = "APOCALYPTIC DEITY: ZERO" 
        elif self.tipo == "rey":
            self.ancho, self.alto, self.vel, self.vida = 110, 160, 0.6, 1000
            self.nombre = "THE FALLEN MONARCH: GHASTLY" 
        elif self.tipo == "boss":
            self.ancho, self.alto, self.vel, self.vida = 85, 130, 0.8, 250   
            self.nombre = "MUTANT PROTO-TYPE: ABOMINATION" 
        else:
            self.ancho, self.alto, self.vel, self.vida = 42, 75, random.choice([1.0, 1.5]), 50    
            self.nombre = "ZOMBIE WALKER"
            
        self.x = x
        self.y = NIVEL_SUELO - self.alto
        self.anim = random.random()
        self.recibiendo_dano = 0

    def actualizar(self, jugador_x):
        if self.x > jugador_x: self.x -= self.vel
        else: self.x += self.vel 
        self.anim += 0.06
        if self.recibiendo_dano > 0: self.recibiendo_dano -= 1

    def dibujar(self, superficie, scroll):
        ex = self.x - scroll
        ey = self.y
        if -150 < ex < ANCHO + 150:
            osc = int(math.sin(self.anim) * 3)
            if self.tipo == "dios": color_piel = COLOR_ZOMBIE_DIOS
            elif self.tipo == "rey": color_piel = COLOR_ZOMBIE_REY
            elif self.tipo == "boss": color_piel = COLOR_ZOMBIE_BOSS
            else: color_piel = COLOR_ZOMBIE_VERDE
            
            if self.recibiendo_dano > 0: color_piel = (255, 60, 60)

            pygame.draw.rect(superficie, (20, 30, 20), (ex + int(self.ancho*0.2), ey + int(self.alto*0.6) + osc, int(self.ancho*0.25), int(self.alto*0.4)))
            pygame.draw.rect(superficie, (20, 30, 20), (ex + int(self.ancho*0.55), ey + int(self.alto*0.6) + osc, int(self.ancho*0.25), int(self.alto*0.4)))
            pygame.draw.rect(superficie, (40, 48, 65), (ex + int(self.ancho*0.15), ey + int(self.alto*0.25) + osc, int(self.ancho*0.7), int(self.alto*0.4)))
            
            # Cabeza y ojos
            centro_c = (int(ex + self.ancho//2), int(ey + self.alto*0.15) + osc)
            pygame.draw.circle(superficie, color_piel, centro_c, int(self.ancho*0.22))
            pygame.draw.circle(superficie, (235, 215, 60), (centro_c[0] - 3, centro_c[1] - 1), 2) 
            pygame.draw.circle(superficie, (180, 20, 20), (centro_c[0] - 3, centro_c[1] - 1), 0.8)

            pygame.draw.rect(superficie, color_piel, (ex - 20 if self.x > scroll + ANCHO//2 else ex + self.ancho - 5, ey + int(self.alto*0.3) + osc, int(self.ancho*0.6), int(self.alto*0.12)))

            if self.tipo == "rey":
                pygame.draw.rect(superficie, COLOR_ORO, (ex + self.ancho//2 - 22, ey - 10 + osc, 44, 15))

class BalaTrazadora:
    def __init__(self, x, y, direccion):
        self.x = x
        self.y = y
        self.vel = 12 * direccion
        self.vida_util = 80

    def actualizar(self):
        self.x += self.vel
        self.vida_util -= 1

    def dibujar(self, superficie, scroll):
        pygame.draw.rect(superficie, (255, 255, 180), (self.x - scroll, self.y, 22, 5))

class ParticulaSangre:
    def __init__(self, x, y):
        self.x = x + random.randint(-10, 10)
        self.y = y + random.randint(-10, 10)
        self.vel_x = random.uniform(-2.2, 2.2)
        self.vel_y = random.uniform(-3.5, -0.8)
        self.radio = random.randint(3, 5)
        self.vida = random.randint(25, 50)

    def actualizar(self):
        self.x += self.vel_x
        self.vel_y += 0.12 
        self.y += self.vel_y
        self.vida -= 1

    def dibujar(self, superficie, scroll):
        if self.vida > 0: pygame.draw.circle(superficie, COLOR_SANGRE, (int(self.x - scroll), int(self.y)), int(self.radio))

# --- INSTANCIACIÓN ---
jugador = JugadorMilitar()
zombies = []
balas = []
particulas_sangre = []
scroll_camara = 0
cooldown_tiro = 0
destello_fuego = 0
fase_actual = "Fase 1: Las Calles Infestadas"
bloqueo_jefe = "" 

boss_invocado = False
rey_invocado = False
dios_invocado = False

# DICCIONARIO DE ENTRADAS MÓVILES
comandos_movil = {"izquierda": False, "derecha": False, "saltar": False, "disparar": False}

# 📱 DEFINICIÓN DE BOTONES VIRTUALES (Zonas interactivas táctiles)
# Lado Izquierdo (Movimiento)
B_IZQ = pygame.Rect(30, ALTO - 100, 70, 70)
B_DER = pygame.Rect(130, ALTO - 100, 70, 70)
# Lado Derecho (Acciones)
B_SALTAR = pygame.Rect(ANCHO - 210, ALTO - 100, 70, 70)
B_DISPARAR = pygame.Rect(ANCHO - 100, ALTO - 100, 70, 70)

for i in range(800, 1800, 400):
    zombies.append(ZombieEnemigo(i, "normal"))

# --- BUCLE PRINCIPAL (144Hz TICK RATE) ---
while True:
    # 📱 PROCESAMIENTO TÁCTIL (Compatible con multitouch móvil y clics de mouse para pruebas)
    puntos_tactiles = []
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        # Compatibilidad con PC (Mouse simula un toque)
        if evento.type == pygame.MOUSEBUTTONDOWN:
            puntos_tactiles.append(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONUP:
            puntos_tactiles = []

    # En móviles reales usamos el estado constante de colisión de pulsaciones
    # Capturamos clics sostenidos o toques sostenidos
    if pygame.mouse.get_pressed()[0]:
        pos_mouse = pygame.mouse.get_pos()
        puntos_tactiles.append(pos_mouse)

    # Reseteamos comandos antes de evaluar los toques actuales
    comandos_movil["izquierda"] = False
    comandos_movil["derecha"] = False
    comandos_movil["saltar"] = False
    comandos_movil["disparar"] = False

    for pos in puntos_tactiles:
        if B_IZQ.collidepoint(pos): comandos_movil["izquierda"] = True
        if B_DER.collidepoint(pos): comandos_movil["derecha"] = True
        if B_SALTAR.collidepoint(pos): comandos_movil["saltar"] = True
        if B_DISPARAR.collidepoint(pos): comandos_movil["disparar"] = True

    if jugador.vida > 0: jugador.actualizar(comandos_movil, bloqueo_jefe)

    if bloqueo_jefe == "":
        if jugador.x - scroll_camara > ANCHO * 0.5: scroll_camara = int(jugador.x - ANCHO * 0.5)
        elif jugador.x - scroll_camara < ANCHO * 0.2: scroll_camara = int(jugador.x - ANCHO * 0.2)
        scroll_camara = max(0, min(scroll_camara, LONGITUD_MAPA - ANCHO))
    else:
        if bloqueo_jefe == "boss": scroll_camara = int(800 - ANCHO * 0.3)
        elif bloqueo_jefe == "rey": scroll_camara = int(1600 - ANCHO * 0.3)
        elif bloqueo_jefe == "dios": scroll_camara = int(2400 - ANCHO * 0.3)

    if cooldown_tiro > 0: cooldown_tiro -= 1
    if destello_fuego > 0: destello_fuego -= 1
    
    if comandos_movil["disparar"] and cooldown_tiro == 0 and jugador.vida > 0:
        SONIDO_DISPARO.play()  
        bx = jugador.x + 62 if jugador.direccion == 1 else jugador.x - 14
        balas.append(BalaTrazadora(bx, jugador.y + 34, jugador.direccion))
        cooldown_tiro = 12  
        destello_fuego = 6

    balas_activas = []
    for b in balas:
        b.actualizar()
        impacto = False
        for z in list(zombies):
            if z.x < b.x < z.x + z.ancho and z.y < b.y < z.y + z.alto:
                z.vida -= 10  
                z.recibiendo_dano = 5
                impacto = True
                for _ in range(6): particulas_sangre.append(ParticulaSangre(b.x, b.y))
                
                if random.random() > 0.45 or z.tipo != "normal":
                    SONIDO_ZOMBIE.play()

                if z.vida <= 0:
                    for _ in range(30): particulas_sangre.append(ParticulaSangre(z.x + z.ancho//2, z.y + z.alto//2))
                    if z.tipo == bloqueo_jefe: bloqueo_jefe = ""
                    zombies.remove(z)
                    jugador.puntos += 2500 if z.tipo == "dios" else (1000 if z.tipo == "rey" else (500 if z.tipo == "boss" else 100))
                break
        if b.vida_util > 0 and not impacto: balas_activas.append(b)
    balas = balas_activas

    for z in zombies:
        z.actualizar(jugador.x)
        if jugador.vida > 0 and jugador.invulnerable == 0:
            if z.x < jugador.x + jugador.ancho and z.x + z.ancho > jugador.x and z.y < jugador.y + jugador.alto and z.y + z.alto > jugador.y:
                jugador.recibir_daño()

    for p in list(particulas_sangre):
        p.actualizar()
        if p.vida <= 0: particulas_sangre.remove(p)

    if jugador.x >= 800 and jugador.x < 1600:
        fase_actual = "Fase 1: El Nido Mutante"
        if not boss_invocado:
            zombies.append(ZombieEnemigo(jugador.x + 550, "boss"))
            bloqueo_jefe = "boss"
            boss_invocado = True
            SONIDO_ZOMBIE.play()
    elif jugador.x >= 1600 and jugador.x < 2400:
        fase_actual = "Fase 2: El Palacio Real Caído"
        if not rey_invocado:
            zombies.append(ZombieEnemigo(jugador.x + 550, "rey"))
            bloqueo_jefe = "rey"
            rey_invocado = True
            SONIDO_ZOMBIE.play()
    elif jugador.x >= 2400:
        fase_actual = "Fase Final: El Altar del Dios Zombie"
        if not dios_invocado:
            zombies.append(ZombieEnemigo(jugador.x + 550, "dios"))
            bloqueo_jefe = "dios"
            dios_invocado = True
            SONIDO_ZOMBIE.play()

    limite_comunes = 6 if bloqueo_jefe == "dios" else 4
    if len([z for z in zombies if z.tipo == "normal"]) < limite_comunes:
        SONIDO_ZOMBIE.play()
        zombies.append(ZombieEnemigo(scroll_camara + ANCHO + random.randint(100, 400), "normal"))

    # --- MAPA ORIGINAL COHERENTE: RENDER GRÁFICO ---
    for y_linea in range(0, NIVEL_SUELO):
        peso = y_linea / NIVEL_SUELO
        c_linea = (int(CIELO_GRADIENTE_TOP[0]*(1-peso) + CIELO_GRADIENTE_BOT[0]*peso), int(CIELO_GRADIENTE_TOP[1]*(1-peso) + CIELO_GRADIENTE_BOT[1]*peso), int(CIELO_GRADIENTE_TOP[2]*(1-peso) + CIELO_GRADIENTE_BOT[2]*peso))
        pygame.draw.line(pantalla, c_linea, (0, y_linea), (ANCHO, y_linea))

    for nub in nubes_fondo:
        nub["x"] -= nub["velocidad"]
        if nub["x"] + nub["ancho"] < 0: nub["x"] = LONGITUD_MAPA
        nx_f = int(nub["x"] - scroll_camara * 0.2)
        if -250 < nx_f < ANCHO + 250: pygame.draw.ellipse(pantalla, (55, 48, 65, 100), (nx_f, nub["y"], nub["ancho"], nub["alto"]))

    for ed in edificios_fondo:
        ex_f = ed["x"] - int(scroll_camara * 0.45)
        if -300 < ex_f < ANCHO + 300:
            pygame.draw.rect(pantalla, ed["color_base"], (ex_f, ed["y"], ed["ancho"], ed["alto"]))
            for vx, vy, vcol in ed["ventanas"]: pygame.draw.rect(pantalla, vcol, (ex_f + vx, vy, 10, 14))

    # Carretera asfáltica original
    pygame.draw.rect(pantalla, SUELO_ASFALTO, (0, NIVEL_SUELO, ANCHO, ALTO - NIVEL_SUELO))
    
    # Líneas discontinuas de la carretera
    for det in detalles_calle:
        cx_f = det["x"] - scroll_camara
        if -100 < cx_f < ANCHO + 100:
            pygame.draw.rect(pantalla, (220, 220, 190), (cx_f, NIVEL_SUELO + 45, 65, 6))

    for est in estructuras_mapa:
        es_x = est["x"] - scroll_camara
        if -80 < es_x < ANCHO + 80:
            if est["tipo"] == "sacos_arena": pygame.draw.ellipse(pantalla, (75, 80, 65), (es_x, NIVEL_SUELO - 25, 65, 32))
            elif est["tipo"] == "poste_destruido": pygame.draw.rect(pantalla, (35, 35, 40), (es_x, NIVEL_SUELO - 110, 8, 110))
            elif est["tipo"] == "caja_municion": pygame.draw.rect(pantalla, (50, 60, 40), (es_x, NIVEL_SUELO - 32, 45, 32))

    for b in balas: b.dibujar(pantalla, scroll_camara)
    for p in particulas_sangre: p.dibujar(pantalla, scroll_camara)
    for z in zombies: z.dibujar(pantalla, scroll_camara)
    
    if jugador.vida > 0:
        jugador.dibujar(pantalla, scroll_camara)
        if destello_fuego > 0:
            fx = jugador.x + 64 - scroll_camara if jugador.direccion == 1 else jugador.x - 30 - scroll_camara
            pygame.draw.circle(pantalla, (255, 170, 35), (fx + 15, jugador.y + 36), random.randint(12, 22))

    # 📱 RENDERIZADO DE LOS BOTONES VIRTUALES TÁCTILES
    # Diseñados con bordes redondeados y colores semi-transparentes estilo Arcade Móvil
    pygame.draw.rect(pantalla, (60, 60, 70, 150), B_IZQ, border_radius=15)
    pygame.draw.rect(pantalla, (60, 60, 70, 150), B_DER, border_radius=15)
    pygame.draw.rect(pantalla, (40, 90, 180, 150), B_SALTAR, border_radius=35)
    pygame.draw.rect(pantalla, (180, 40, 40, 150), B_DISPARAR, border_radius=35)

    # Flechas y textos guía de los controles táctiles
    fuente_botones = pygame.font.SysFont("Arial", 28, bold=True)
    pantalla.blit(fuente_botones.render("<", True, (255, 255, 255)), (B_IZQ.x + 24, B_IZQ.y + 16))
    pantalla.blit(fuente_botones.render(">", True, (255, 255, 255)), (B_DER.x + 24, B_DER.y + 16))
    pantalla.blit(fuente_botones.render("JMP", True, (255, 255, 255)), (B_SALTAR.x + 10, B_SALTAR.y + 18))
    pantalla.blit(fuente_botones.render("FR", True, (255, 255, 255)), (B_DISPARAR.x + 18, B_DISPARAR.y + 18))

    # HUD Táctico
    fuente_retro = pygame.font.SysFont("Courier", 24, bold=True)
    fuente_jefes = pygame.font.SysFont("Courier", 18, bold=True)
    pygame.draw.rect(pantalla, (100, 0, 0), (20, 20, 250, 20)) 
    pygame.draw.rect(pantalla, (50, 255, 50), (20, 20, int((jugador.vida / 500) * 250) if jugador.vida > 0 else 0, 20)) 
    pantalla.blit(fuente_retro.render(f"HP: {max(0, jugador.vida)}/500", True, (255, 255, 255)), (20, 45))
    pantalla.blit(fuente_retro.render(f"SCORE: {jugador.puntos:06d}", True, (245, 215, 30)), (20, 75))
    pantalla.blit(fuente_retro.render(f"{fase_actual}", True, (255, 150, 150)), (ANCHO - 450, 20))

    # Renderizado de Jefes con nombres
    for z in zombies:
        if z.tipo == "boss":
            pygame.draw.rect(pantalla, (40, 0, 0), (ANCHO//2 - 200, 90, 400, 16))
            pygame.draw.rect(pantalla, (230, 80, 20), (ANCHO//2 - 200, 90, int((z.vida / 250) * 400), 16))
            pantalla.blit(fuente_jefes.render(z.nombre, True, (230, 80, 20)), (ANCHO//2 - 200, 68))
        elif z.tipo == "rey":
            pygame.draw.rect(pantalla, (40, 0, 0), (ANCHO//2 - 250, 90, 500, 18))
            pygame.draw.rect(pantalla, (200, 30, 230), (ANCHO//2 - 250, 90, int((z.vida / 1000) * 500), 18))
            pantalla.blit(fuente_jefes.render(z.nombre, True, (200, 30, 230)), (ANCHO//2 - 250, 66))
        elif z.tipo == "dios":
            pygame.draw.rect(pantalla, (40, 0, 0), (ANCHO//2 - 300, 90, 600, 22))
            pygame.draw.rect(pantalla, (255, 10, 10), (ANCHO//2 - 300, 90, int((z.vida / 2500) * 600), 22))
            pantalla.blit(fuente_jefes.render(z.nombre, True, (255, 40, 40)), (ANCHO//2 - 300, 64))

    if jugador.vida <= 0:
        pantalla.blit(pygame.font.SysFont("Courier", 60, bold=True).render("GAME OVER", True, (220, 30, 30)), (ANCHO//2 - 160, ALTO//2 - 40))

    pygame.display.flip()
    reloj.tick(FPS)