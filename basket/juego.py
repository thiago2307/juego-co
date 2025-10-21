import pygame, sys

pygame.init()

# ----- CONFIGURACIÓN GENERAL -----
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Prevención del CO — Juego Educativo")
reloj = pygame.time.Clock()
fuente = pygame.font.Font(None, 36)

# ----- COLORES -----
PARED = (200, 200, 200)
PUERTA = (139, 69, 19)
VENTANA = (150, 200, 255)
NEGRO = (0, 0, 0)
ROJO = (200, 30, 30)
VERDE = (50, 200, 50)
AZUL = (50, 150, 255)
GRIS = (230, 230, 230)
PISOS = [(240, 220, 180), (210, 240, 210)]  # Nivel 1 y 2

# ----- CARGAR SKINS -----
skins = [
    pygame.transform.scale(pygame.image.load("persona.gif").convert_alpha(), (50, 50)),
    pygame.transform.scale(pygame.image.load("persona2.gif").convert_alpha(), (50, 50)),
    pygame.transform.scale(pygame.image.load("persona3.gif").convert_alpha(), (50, 50))
]
jugador_img = skins[0]
skin_actual = 0

# ----- CARGAR IMÁGENES -----
cocina_img = pygame.transform.scale(pygame.image.load("cocina.png").convert_alpha(), (60, 60))
calefon_img = pygame.transform.scale(pygame.image.load("calefon.png").convert_alpha(), (60, 60))
estufa_img = pygame.transform.scale(pygame.image.load("estufa.png").convert_alpha(), (60, 60))

# ----- FUNCIONES -----
def dibujar_texto(texto, x, y, color=NEGRO):
    render = fuente.render(texto, True, color)
    pantalla.blit(render, (x, y))

def boton(texto, x, y, ancho, alto, color, hover_color, accion=None):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    rect = pygame.Rect(x, y, ancho, alto)
    if rect.collidepoint(mouse):
        pygame.draw.rect(pantalla, hover_color, rect, border_radius=10)
        if click[0] == 1 and accion:
            pygame.time.delay(200)
            accion()
    else:
        pygame.draw.rect(pantalla, color, rect, border_radius=10)
    dibujar_texto(texto, x + 20, y + 10)

# ----- NIVELES -----
def run_juego(nivel):
    global jugador_img
    jugador = pygame.Rect(100, 450, 50, 50)
    gas = 0
    gas_max = 100
    velocidad_gas = 2 if nivel == 0.5 else 4
    velocidad_jugador = 5
    puerta_abierta = False
    mensaje = ""
    juego_activo = True
    tiempo = 0

    # ----- HABITACIONES -----
    habitaciones = [
        pygame.Rect(100, 100, 250, 300),  # habitación 1
        pygame.Rect(450, 100, 250, 300)   # habitación 2
    ]
    puerta_rect = pygame.Rect(350, 250, 50, 100)
    ventana_rect = pygame.Rect(180, 120, 80, 40)

    # ----- RIESGOS -----
    if nivel == 1:
        riesgos = [
            {"rect": pygame.Rect(150, 300, 60, 60), "activo": True, "nombre": "Cocina", "img": cocina_img},
            {"rect": pygame.Rect(500, 200, 60, 60), "activo": True, "nombre": "Estufa", "img": estufa_img},
        ]
    else:
        riesgos = [
            {"rect": pygame.Rect(150, 300, 60, 60), "activo": True, "nombre": "Cocina", "img": cocina_img},
            {"rect": pygame.Rect(500, 200, 60, 60), "activo": True, "nombre": "Calefón", "img": calefon_img},
            {"rect": pygame.Rect(600, 350, 60, 60), "activo": True, "nombre": "Estufa", "img": estufa_img},
        ]

    # ----- BUCLE DEL NIVEL -----
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        teclas = pygame.key.get_pressed()

        if juego_activo:
            # Movimiento del jugador
            if teclas[pygame.K_LEFT]: jugador.x -= velocidad_jugador
            if teclas[pygame.K_RIGHT]: jugador.x += velocidad_jugador
            if teclas[pygame.K_UP]: jugador.y -= velocidad_jugador
            if teclas[pygame.K_DOWN]: jugador.y += velocidad_jugador
            jugador.clamp_ip(pantalla.get_rect())

            # Gas aumenta con el tiempo
            tiempo += 1
            if tiempo % 60 == 0:
                gas += velocidad_gas

            # Abrir la puerta
            if jugador.colliderect(puerta_rect) and not puerta_abierta and teclas[pygame.K_e]:
                puerta_abierta = True
                mensaje = "Abriste la puerta 🚪"
                gas -= 10
                if gas < 0: gas = 0

            # Solo apagar riesgos si la puerta está abierta
            if puerta_abierta:
                for r in riesgos:
                    if jugador.colliderect(r["rect"]) and r["activo"]:
                        if teclas[pygame.K_SPACE]:
                            r["activo"] = False
                            mensaje = f"Apagaste la {r['nombre']} ✅"
                            gas -= 5
                            if gas < 0: gas = 0

            # Revisar fin del nivel
            if all(not r["activo"] for r in riesgos):
                juego_activo = False
                mensaje = f"✅ ¡Nivel {nivel} completado! Presioná R para volver al menú"
            elif gas >= gas_max:
                juego_activo = False
                mensaje = "💀 ¡Te intoxicás con CO! Presioná R para reiniciar nivel"

        # ----- DIBUJO -----
        pantalla.fill(PISOS[nivel - 1])
        for h in habitaciones:
            pygame.draw.rect(pantalla, (230, 220, 190), h)
            pygame.draw.rect(pantalla, PARED, h, 8)

        pygame.draw.rect(pantalla, VENTANA, ventana_rect)
        pygame.draw.rect(pantalla, NEGRO, ventana_rect, 2)

        pygame.draw.rect(pantalla, (180, 120, 70) if puerta_abierta else PUERTA, puerta_rect)

        pygame.draw.rect(pantalla, NEGRO, (50, 40, 200, 25), 2)
        pygame.draw.rect(pantalla, ROJO, (50, 40, 2 * gas, 25))
        dibujar_texto("CO", 260, 40)

        for r in riesgos:
            if r["activo"]:
                pantalla.blit(r["img"], r["rect"])
            else:
                pygame.draw.rect(pantalla, VERDE, r["rect"], border_radius=8)
            dibujar_texto(r["nombre"], r["rect"].x - 10, r["rect"].y - 30)

        pantalla.blit(jugador_img, jugador)

        if mensaje:
            dibujar_texto(mensaje, 100, 550, NEGRO)

        pygame.display.flip()
        reloj.tick(60)

        if not juego_activo and teclas[pygame.K_r]:
            return  # vuelve al menú

# ----- MENÚ SKINS -----
def menu_skins():
    global skin_actual, jugador_img
    seleccionando = True
    while seleccionando:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        pantalla.fill((230, 240, 255))
        dibujar_texto("Elegí tu personaje:", 280, 80, AZUL)

        for i, skin in enumerate(skins):
            x = 250 + i * 100
            pantalla.blit(skin, (x, 200))
            if i == skin_actual:
                pygame.draw.rect(pantalla, VERDE, (x - 5, 195, 60, 60), 3)
            else:
                pygame.draw.rect(pantalla, NEGRO, (x - 5, 195, 60, 60), 1)

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            skin_actual = (skin_actual - 1) % len(skins)
            pygame.time.delay(150)
        elif keys[pygame.K_RIGHT]:
            skin_actual = (skin_actual + 1) % len(skins)
            pygame.time.delay(150)
        elif keys[pygame.K_RETURN]:
            jugador_img = skins[skin_actual]
            seleccionando = False
            return

        dibujar_texto("← → para elegir — ENTER para confirmar", 190, 400, NEGRO)
        pygame.display.flip()
        reloj.tick(30)

# ----- MENÚ PRINCIPAL -----
def menu_principal():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        pantalla.fill(GRIS)
        dibujar_texto("Prevención del Monóxido de Carbono", 180, 100, AZUL)

        boton("JUGAR", 300, 220, 200, 60, VERDE, (100, 255, 100), lambda: elegir_nivel())
        boton("SKINS", 300, 300, 200, 60, AZUL, (150, 200, 255), lambda: menu_skins())
        boton("SALIR", 300, 380, 200, 60, ROJO, (255, 120, 120), lambda: sys.exit())

        pygame.display.flip()
        reloj.tick(30)

# ----- ELECCIÓN DE NIVEL -----
def elegir_nivel():
    eligiendo = True
    while eligiendo:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        pantalla.fill((240, 250, 255))
        dibujar_texto("Elegí un nivel:", 300, 120, AZUL)
        boton("Nivel 1 — Básico", 280, 220, 240, 60, VERDE, (100, 255, 100), lambda: run_juego(1))
        boton("Nivel 2 — Avanzado", 280, 320, 240, 60, AZUL, (150, 200, 255), lambda: run_juego(2))
        boton("Volver", 330, 420, 140, 50, ROJO, (255, 120, 120), lambda: menu_principal())

        pygame.display.flip()
        reloj.tick(30)

# ----- INICIO -----
menu_principal()
