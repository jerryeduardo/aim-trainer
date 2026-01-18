import math, os, pygame, random, time, sys

# Configurações básicas
WIDTH, HEIGHT = 854, 480
BG_COLOR = (20, 22, 25)
TARGET_COLOR = (255, 0, 0)
TARGET_HIT_COLOR = (0, 128, 0)
TEXT_COLOR = (230, 230, 230)
TEXT_COLOR_HIGHLIGHT = (200, 200, 50)
TEXT_COLOR_GREENYELLOW = (173,255,47)
TEXT_COLOR_GOLDENROD = (218,165,32)
CROSSHAIR_COLOR = (255, 255, 255)

TARGET_RADIUS = 15
MAX_TARGETS_ON_SCREEN = 1 # Modo "flick": um alvo por vez
SESSION_DURATION = 30  # Duração do treino em segundos
SPAWN_INTERVAL = 0.8  # Segundos entre spawns

USE_MOVING_TARGETS = True # Aqui você escolhe se os alvos se movem ou não

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
# Screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Aim Trainer")
clock = pygame.time.Clock()
font_small = pygame.font.SysFont("Arial", 12)
font_medium = pygame.font.SysFont("Arial", 16)
font_large = pygame.font.SysFont("Arial", 24)

def show_menu():
    global MAX_TARGETS_ON_SCREEN, SESSION_DURATION, SPAWN_INTERVAL
    menu_running = True
    option = 0  # índice da opção selecionada

    while menu_running:
        screen.fill(BG_COLOR)
        options = [
            "Entrar no jogo",
            f"Alvos simultâneos: {MAX_TARGETS_ON_SCREEN}",
            f"Duração da partida: {SESSION_DURATION}s",
            f"Intervalo de surgimento: {SPAWN_INTERVAL:.1f}s"
        ]

        for i, text in enumerate(options):
            color = TEXT_COLOR_HIGHLIGHT if i == option else TEXT_COLOR
            # Fonte maior só para a primeira opção 
            if i == 0: 
                text_surf = font_large.render(text, True, color) 
                # Mais espaçamento abaixo (ex: +30 pixels extras) 
                y_pos = HEIGHT//3 + i*50 
                screen.blit(text_surf, (WIDTH//2 - text_surf.get_width()//2, y_pos)) 
                extra_space = 10 # espaçamento adicional
            else: 
                text_surf = font_medium.render(text, True, color)
                # aplica o espaçamento extra nas opções seguintes 
                y_pos = HEIGHT//3 + i*50 + extra_space 
                screen.blit(text_surf, (WIDTH//2 - text_surf.get_width()//2, y_pos))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    option = (option - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    option = (option + 1) % len(options)
                elif event.key == pygame.K_LEFT:
                    if option == 1: MAX_TARGETS_ON_SCREEN = max(1, MAX_TARGETS_ON_SCREEN - 1)
                    elif option == 2: SESSION_DURATION = max(5, SESSION_DURATION - 5)
                    elif option == 3: SPAWN_INTERVAL = max(0.2, SPAWN_INTERVAL - 0.1)
                elif event.key == pygame.K_RIGHT:
                    if option == 1: MAX_TARGETS_ON_SCREEN += 1
                    elif option == 2: SESSION_DURATION += 5
                    elif option == 3: SPAWN_INTERVAL += 0.1
                elif event.key == pygame.K_RETURN:
                    if option == 0:  # iniciar jogo
                        menu_running = False

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(__file__), relative_path)

def set_icon():
    try:
        icon_path = resource_path(os.path.join("assets", "icons", "aim-trainer.png"))
        pygame.display.set_icon(pygame.image.load(icon_path))
    except:
        return None

set_icon()

def set_audio():
    # Som (opcional): comente se não tiver arquivo
    try:
        audio_path = resource_path(os.path.join("assets", "audio", "disparo-revolver-vintage-cowboys.mp3")) # carregue um .wav se quiser
        return pygame.mixer.Sound(audio_path)
    except:
        return None

hit_sound = set_audio()

class Target:
    def __init__(self, x, y, radius=TARGET_RADIUS):
        self.x = x
        self.y = y
        self.radius = radius
        self.spawn_time = time.time()
        self.hit = False
        self.hit_time = None

    def draw(self, surf):
        color = TARGET_HIT_COLOR if self.hit else TARGET_COLOR
        pygame.draw.circle(surf, color, (int(self.x), int(self.y)), self.radius)
        # Contorno
        pygame.draw.circle(surf, (255, 255, 255), (int(self.x), int(self.y)), self.radius, 2)

    def contains_point(self, px, py):
        return math.hypot(px - self.x, py - self.y) <= self.radius

# Classe alvo móvel (tracking)
class MovingTarget(Target):
    def __init__(self, x, y, radius=TARGET_RADIUS):
        super().__init__(x, y, radius)
        angle = random.uniform(0, 2*math.pi)
        speed = random.uniform(120, 220)  # px/s
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        # Rebate nas bordas
        if self.x < self.radius or self.x > WIDTH - self.radius:
            self.vx *= -1
        if self.y < self.radius + 40 or self.y > HEIGHT - self.radius:
            self.vy *= -1

def spawn_target():
    margin = TARGET_RADIUS + 10
    x = random.randint(margin, WIDTH - margin)
    y = random.randint(margin + 40, HEIGHT - margin)  # deixa espaço para HUD
    if USE_MOVING_TARGETS:
        return MovingTarget(x, y)
    else:
        return Target(x, y)
    
def draw_crosshair(surf, pos, size=12):
    x, y = pos
    pygame.draw.circle(surf, CROSSHAIR_COLOR, (x, y), 13, 2)
    pygame.draw.circle(surf, CROSSHAIR_COLOR, (x, y), 3, 0)

def draw_hud(surf, score, hits, misses, accuracy, time_left, best_reaction, avg_reaction):
    hud_bg = (30, 32, 36)
    pygame.draw.rect(surf, hud_bg, (0, 0, WIDTH, 40))
    text = f"Score: {score}  |  Hits: {hits}  |  Misses: {misses}  |  Acc: {accuracy:.1f}%  |  Time: {time_left:.1f}s"
    surf.blit(font_medium.render(text, True, TEXT_COLOR), (10, 10))
    if best_reaction is not None:
        surf.blit(font_medium.render(f"Best RT: {best_reaction*1000:.0f}ms", True, TEXT_COLOR_GREENYELLOW), (WIDTH - 225, 10))
    if avg_reaction is not None: 
        surf.blit(font_medium.render(f"Avg RT: {avg_reaction*1000:.0f}ms", True, TEXT_COLOR_GOLDENROD), (WIDTH - 110, 10))

def suggest_sensitivity(accuracy, best_reaction, avg_reaction):
    # Função interna para avaliar pelo melhor tempo
    def suggestion_best():
        if accuracy < 60 and best_reaction < 0.45:
            return "Clique rápido, mas precisão baixa (sensibilidade pode estar alta demais)"
        elif 60 <= accuracy < 70 and best_reaction < 0.55:
            return "Tempo razoável, mas precisão limitada (reduza um pouco a sensibilidade)"
        elif 70 <= accuracy <= 85 and 0.50 <= best_reaction <= 0.70:
            return "Cliques consistentes (faça ajustes finos para melhorar)"
        elif accuracy > 85 and best_reaction > 0.70:
            return "Ótima precisão, mas tempos lentos (aumente levemente a sensibilidade)"
        elif best_reaction > 0.80:
            return "Tempo de reação alto (sensibilidade pode estar baixa demais)"
        else:
            return "Sensibilidade equilibrada (continue treinando para evoluir)"

    # Função interna para avaliar pela média
    def suggestion_avg():
        if accuracy < 60 and avg_reaction < 0.50:
            return "Clique rápido, mas precisão baixa (sensibilidade pode estar alta demais)"
        elif 60 <= accuracy < 70 and avg_reaction < 0.60:
            return "Tempos médios razoáveis, mas precisão limitada (reduza um pouco a sensibilidade)"
        elif 70 <= accuracy <= 85 and 0.55 <= avg_reaction <= 0.75:
            return "Cliques consistentes (faça ajustes finos para melhorar)"
        elif accuracy > 85 and avg_reaction > 0.75:
            return "Ótima precisão, mas tempos médios altos (aumente levemente a sensibilidade)"
        elif avg_reaction > 0.85:
            return "Tempos médios altos (sensibilidade pode estar baixa demais)"
        else:
            return "Sensibilidade equilibrada (continue treinando para evoluir)"

    return suggestion_best(), suggestion_avg()

def main():
    show_menu()
    running = True
    waiting_start = True # só no início
    playing = False
    game_over = False
    targets = []
    last_spawn = 0
    start_time = None
    score = 0
    hits = 0
    misses = 0
    best_reaction = None
    avg_reaction = None

    # Log persistente de tempos de reação 
    reactions_log = []

    # Cursor visível e sem travar no centro
    pygame.mouse.set_visible(True)

    while running:
        dt = clock.tick(240) / 1000.0  # delta time
        now = time.time()
        # elapsed = now - start_time
        # time_left = max(0, SESSION_DURATION - elapsed)
        elapsed = (now - start_time) if playing and start_time else 0 
        time_left = max(0, SESSION_DURATION - elapsed) if playing else SESSION_DURATION

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Clique esquerdo
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and time_left > 0:
                if waiting_start: 
                    # Inicia só na primeira vez 
                    waiting_start = False
                    playing = True
                    game_over = False
                    targets.clear()
                    last_spawn = 0
                    start_time = time.time()
                    score = 0
                    hits = 0
                    misses = 0
                    best_reaction = None
                    avg_reaction = None
                    reactions_log.clear()
                elif playing:
                    # Lógica de acerto durante a partida
                    if time_left > 0:
                        mx, my = pygame.mouse.get_pos()
                        # Verifica acerto em qualquer alvo (prioriza o mais recente)
                        hit_any = False
                        for t in reversed(targets):
                            if not t.hit and t.contains_point(mx, my):
                                t.hit = True
                                t.hit_time = now
                                hit_any = True
                                # Pontuação baseada em tempo de reação
                                reaction = t.hit_time - t.spawn_time
                                # Registra no log persistente 
                                reactions_log.append(reaction)
                                # Score simples: mais pontos para reação rápida
                                gained = max(10, int(200 * (1.0 / (reaction + 0.05))))
                                score += gained
                                hits += 1
                                if best_reaction is None or reaction < best_reaction:
                                    best_reaction = reaction
                                if avg_reaction is None: 
                                    avg_reaction = reaction 
                                else: 
                                    avg_reaction = ((avg_reaction * (hits - 1)) + reaction) / hits
                                if hit_sound:
                                    hit_sound.play()
                                break
                        if not hit_any:
                            misses += 1
                            score = max(0, score - 10)

        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            running = False
        # Reset com R: só depois que já começou
        if keys[pygame.K_r]:
            # Reset
            playing = True
            targets.clear()
            last_spawn = 0
            start_time = time.time()
            score = 0
            hits = 0
            misses = 0
            best_reaction = None
            avg_reaction = None
            reactions_log.clear()

        # Spawn de alvos
        if playing and time_left > 0:
            if len(targets) < MAX_TARGETS_ON_SCREEN and (now - last_spawn) >= SPAWN_INTERVAL:
                targets.append(spawn_target())
                last_spawn = now

        # Atualização de alvos móveis 
        if playing:
            for t in targets: 
                if hasattr(t, "update"): 
                    t.update(dt)

            # Limpa alvos já acertados há um tempo (efeito de feedback)
            targets = [t for t in targets if not (t.hit and (now - t.hit_time) > 0.15)]

        # Desenhar
        screen.fill(BG_COLOR)
        for t in targets:
            t.draw(screen)

        if waiting_start: 
            msg = "Clique com o botão esquerdo do mouse para iniciar" 
            text_surf = font_large.render(msg, True, TEXT_COLOR_HIGHLIGHT) 
            screen.blit(text_surf, (WIDTH//2 - text_surf.get_width()//2, HEIGHT//2 - 20)) 
        elif playing:
            total_shots = hits + misses
            accuracy = (hits / total_shots * 100) if total_shots > 0 else 0.0
            draw_hud(screen, score, hits, misses, accuracy, time_left, best_reaction, avg_reaction)
        elif game_over:
            msg = f"Fim! Score: {score} | Hits: {hits} | Misses: {misses} | Acc: {accuracy:.1f}%"
            text_surf = font_large.render(msg, True, TEXT_COLOR_HIGHLIGHT)
            screen.blit(text_surf, (WIDTH//2 - text_surf.get_width()//2, HEIGHT//3 + 20))
            # Mostrar as duas mensagens
            sub1 = font_medium.render(suggestion_best, True, TEXT_COLOR_GREENYELLOW)
            screen.blit(sub1, (WIDTH//2 - sub1.get_width()//2, HEIGHT//3 + 80))
            sub2 = font_medium.render(suggestion_avg, True, TEXT_COLOR_GOLDENROD)
            screen.blit(sub2, (WIDTH//2 - sub2.get_width()//2, HEIGHT//3 + 100))
            # Instrução para reinício 
            sub3 = font_large.render("Pressione R para reiniciar", True, TEXT_COLOR_HIGHLIGHT) 
            screen.blit(sub3, (WIDTH//2 - sub3.get_width()//2, HEIGHT//3 + 150))

            draw_hud(screen, score, hits, misses, accuracy, time_left, best_reaction, avg_reaction)

            keys = pygame.key.get_pressed()
            if keys[pygame.K_ESCAPE]:
                running = False
            if keys[pygame.K_r]:
                # Reset
                targets.clear()
                last_spawn = 0
                start_time = time.time()
                score = 0
                hits = 0
                misses = 0
                best_reaction = None
                avg_reaction = None
                reactions_log.clear()

        # Mira
        draw_crosshair(screen, pygame.mouse.get_pos())
        
        # Fim da sessão
        if playing and time_left <= 0:
            # Calcula média dos tempos de reação
            if reactions_log: 
                avg_reaction = sum(reactions_log) / len(reactions_log)

            suggestion_best, suggestion_avg = suggest_sensitivity(accuracy, best_reaction if best_reaction else 0, avg_reaction if avg_reaction else 0)

            playing = False
            game_over = True

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()