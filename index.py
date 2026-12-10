import io
import math
import os
import random
import struct
import sys
import urllib.request
import wave
import pygame

pygame.init()
try:
  pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
except pygame.error:
  pass

ANCHO, ALTO = 1100, 630
FILAS, COLS = 5, 9
TAM_CELDA = 82
MARGEN_IZQ = 145
MARGEN_SUP = 132
FPS = 60

pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption(
    "Huerto vs. Zombis - 15 Niveles, Fusiones, Niveles Extra, Pausa y Almanaque"
)

fuente = pygame.font.SysFont("Segoe UI", 18, bold=True)
fuente_grande = pygame.font.SysFont("Segoe UI", 32, bold=True)
fuente_peq = pygame.font.SysFont("Segoe UI", 12, bold=True)
fuente_mini = pygame.font.SysFont("Segoe UI", 11, bold=True)

COSTES = {
    "manzano": 50,
    "lanzaguisantes": 100,
    "patata": 50,
    "cerezas": 125,
    "ajo": 75,
    "pina": 150,
    "coco": 175,
    "zarzamora": 200,
    "seta": 25,
    "seta_congelada": 350,
    "seta_explosiva": 150,
    "fiestera": 75,
}

URL_MUSICA_MENU = "https://vgmtreasurechest.com/soundtracks/plants-vs.-zombies/riqggoam/04.%20Grasswalk.mp3"
URL_MUSICA_DIA = "https://vgmtreasurechest.com/soundtracks/plants-vs.-zombies/jjrjtqzy/05.%20Loonboon.mp3"
URL_MUSICA_NOCHE = "https://vgmtreasurechest.com/soundtracks/plants-vs.-zombies/rjrkxixp/11.%20Rigor%20Mormist.mp3"
URL_MUSICA_ELEGIR_PLANTAS = "https://vgmtreasurechest.com/soundtracks/plants-vs.-zombies/tbzsrfzi/03.%20Choose%20Your%20Seeds.mp3"
URL_MUSICA_NIVELES_EXTRA = "https://vgmtreasurechest.com/soundtracks/plants-vs.-zombies/zqhpcqxr/10.%20Ultimate%20Battle.mp3"


def _generar_tono_wav(frecuencias, duracion=0.14, volumen=0.28):
  sample_rate = 22050
  n_muestras = int(sample_rate * duracion)
  buf = io.BytesIO()
  with wave.open(buf, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sample_rate)
    frames = bytearray()
    for i in range(n_muestras):
      t = i / sample_rate
      progreso = i / max(1, n_muestras)
      envolvente = max(0.0, 1.0 - progreso)
      idx_f = min(len(frecuencias) - 1, int(progreso * len(frecuencias)))
      freq = frecuencias[idx_f]
      onda = math.sin(2.0 * math.pi * freq * t)
      muestra = int(32767 * volumen * envolvente * onda)
      frames.extend(struct.pack("<h", muestra))
    wf.writeframes(bytes(frames))
  buf.seek(0)
  return buf


class GestorAudio:

  def __init__(self):
    self.habilitado = pygame.mixer.get_init() is not None
    self.sonido_manzana = None
    self.sonido_muerte = None
    self.sonido_golpe = None
    self.sonido_explosion = None
    self.sonido_disparo_zombi = None
    self.sonido_enfado = None
    self.sonido_congelar = None
    self.sonido_teletransporte = None
    self.sonido_fuego = None
    self.sonido_curar = None
    self.pista_actual = None
    if not self.habilitado:
      return
    try:
      self.sonido_manzana = pygame.mixer.Sound(
          _generar_tono_wav([660, 880, 1175], duracion=0.13, volumen=0.25)
      )
      self.sonido_muerte = pygame.mixer.Sound(
          _generar_tono_wav([260, 190, 120], duracion=0.22, volumen=0.30)
      )
      self.sonido_golpe = pygame.mixer.Sound(
          _generar_tono_wav([420, 310], duracion=0.06, volumen=0.14)
      )
      self.sonido_explosion = pygame.mixer.Sound(
          _generar_tono_wav([160, 110, 75, 55], duracion=0.35, volumen=0.38)
      )
      self.sonido_disparo_zombi = pygame.mixer.Sound(
          _generar_tono_wav([310, 210], duracion=0.08, volumen=0.18)
      )
      self.sonido_enfado = pygame.mixer.Sound(
          _generar_tono_wav([180, 240, 320, 440], duracion=0.25, volumen=0.30)
      )
      self.sonido_congelar = pygame.mixer.Sound(
          _generar_tono_wav([980, 1240, 1560, 1320], duracion=0.38, volumen=0.32)
      )
      self.sonido_teletransporte = pygame.mixer.Sound(
          _generar_tono_wav([520, 780, 1040, 620], duracion=0.18, volumen=0.25)
      )
      self.sonido_fuego = pygame.mixer.Sound(
          _generar_tono_wav([220, 165, 115], duracion=0.22, volumen=0.26)
      )
      self.sonido_curar = pygame.mixer.Sound(
          _generar_tono_wav([580, 760, 960], duracion=0.16, volumen=0.20)
      )
    except pygame.error:
      pass

  def reproducir_manzana(self):
    if self.habilitado and self.sonido_manzana:
      self.sonido_manzana.play()

  def reproducir_muerte_zombi(self):
    if self.habilitado and self.sonido_muerte:
      self.sonido_muerte.play()

  def reproducir_golpe(self):
    if self.habilitado and self.sonido_golpe:
      self.sonido_golpe.play()

  def reproducir_explosion(self):
    if self.habilitado and self.sonido_explosion:
      self.sonido_explosion.play()

  def reproducir_disparo_zombi(self):
    if self.habilitado and self.sonido_disparo_zombi:
      self.sonido_disparo_zombi.play()

  def reproducir_enfado(self):
    if self.habilitado and self.sonido_enfado:
      self.sonido_enfado.play()

  def reproducir_congelar(self):
    if self.habilitado and self.sonido_congelar:
      self.sonido_congelar.play()

  def reproducir_teletransporte(self):
    if self.habilitado and self.sonido_teletransporte:
      self.sonido_teletransporte.play()

  def reproducir_fuego(self):
    if self.habilitado and self.sonido_fuego:
      self.sonido_fuego.play()

  def reproducir_curar(self):
    if self.habilitado and self.sonido_curar:
      self.sonido_curar.play()

  def reproducir_pista(self, ruta_local, url_objetivo):
    if not self.habilitado:
      return
    if self.pista_actual == ruta_local and pygame.mixer.music.get_busy():
      return
    if not os.path.exists(ruta_local):
      try:
        urllib.request.urlretrieve(url_objetivo, ruta_local)
      except Exception:
        return
    try:
      pygame.mixer.music.load(ruta_local)
      pygame.mixer.music.set_volume(0.35)
      pygame.mixer.music.play(-1)
      self.pista_actual = ruta_local
    except pygame.error:
      self.pista_actual = None

  def iniciar_musica_menu(self):
    self.reproducir_pista("pvzostmenu.mp3", URL_MUSICA_MENU)

  def iniciar_musica_elegir_plantas(self):
    self.reproducir_pista("pvzost_elegir.mp3", URL_MUSICA_ELEGIR_PLANTAS)

  def iniciar_musica(self, es_noche=False, es_nivel_extra=False):
    if es_nivel_extra:
      self.reproducir_pista("pvz_extra.mp3", URL_MUSICA_NIVELES_EXTRA)
      return
    ruta_local = "pvzost2.mp3" if es_noche else "pvzost.mp3"
    url_objetivo = URL_MUSICA_NOCHE if es_noche else URL_MUSICA_DIA
    self.reproducir_pista(ruta_local, url_objetivo)


audio = GestorAudio()


def dibujar_icono_planta(clave, cx, cy, escala=1.0):
  """Dibuja un mini retrato detallado de cada planta y fusión para cartas, selector y almanaque."""
  s = escala
  if clave == "manzano":
    pygame.draw.rect(
        pantalla,
        (115, 70, 32),
        (int(cx - 4 * s), int(cy + 3 * s), int(8 * s), int(12 * s)),
    )
    pygame.draw.circle(
        pantalla, (42, 155, 52), (int(cx), int(cy - 3 * s)), int(13 * s)
    )
    pygame.draw.circle(
        pantalla, (230, 42, 42), (int(cx - 5 * s), int(cy - 4 * s)), int(3 * s)
    )
    pygame.draw.circle(
        pantalla, (230, 42, 42), (int(cx + 5 * s), int(cy - 2 * s)), int(3 * s)
    )
  elif clave == "peral":
    pygame.draw.rect(
        pantalla, (95, 58, 25), (int(cx - 5 * s), int(cy + 3 * s), int(10 * s), int(12 * s))
    )
    pygame.draw.circle(
        pantalla, (55, 175, 70), (int(cx), int(cy - 3 * s)), int(14 * s)
    )
    pygame.draw.circle(
        pantalla, (230, 220, 50), (int(cx - 5 * s), int(cy - 4 * s)), int(3.5 * s)
    )
    pygame.draw.circle(
        pantalla, (230, 220, 50), (int(cx + 5 * s), int(cy - 2 * s)), int(3.5 * s)
    )
  elif clave == "lanzaguisantes":
    pygame.draw.rect(
        pantalla,
        (38, 145, 38),
        (int(cx - 2 * s), int(cy + 2 * s), int(5 * s), int(13 * s)),
    )
    pygame.draw.circle(
        pantalla, (58, 200, 58), (int(cx - 2 * s), int(cy - 4 * s)), int(10 * s)
    )
    pygame.draw.rect(
        pantalla,
        (58, 200, 58),
        (int(cx + 3 * s), int(cy - 8 * s), int(11 * s), int(8 * s)),
        border_radius=3,
    )
    pygame.draw.circle(
        pantalla, (20, 65, 20), (int(cx + 13 * s), int(cy - 4 * s)), int(3 * s)
    )
    pygame.draw.circle(
        pantalla, (255, 255, 255), (int(cx), int(cy - 6 * s)), int(2.5 * s)
    )
  elif clave == "repetidora":
    pygame.draw.rect(
        pantalla, (30, 125, 35), (int(cx - 2 * s), int(cy + 2 * s), int(5 * s), int(13 * s))
    )
    pygame.draw.circle(
        pantalla, (35, 155, 48), (int(cx - 2 * s), int(cy - 4 * s)), int(10.5 * s)
    )
    pygame.draw.rect(
        pantalla, (35, 155, 48), (int(cx + 3 * s), int(cy - 8 * s), int(12 * s), int(8 * s)), border_radius=3
    )
    pygame.draw.circle(pantalla, (255, 230, 70), (int(cx - 6 * s), int(cy - 11 * s)), int(3 * s))
  elif clave == "guisante_cereza":
    pygame.draw.rect(
        pantalla, (40, 145, 40), (int(cx - 2 * s), int(cy + 2 * s), int(5 * s), int(13 * s))
    )
    pygame.draw.circle(
        pantalla, (215, 42, 42), (int(cx - 2 * s), int(cy - 4 * s)), int(10.5 * s)
    )
    pygame.draw.rect(
        pantalla, (215, 42, 42), (int(cx + 3 * s), int(cy - 8 * s), int(11 * s), int(8 * s)), border_radius=3
    )
    pygame.draw.circle(pantalla, (240, 35, 45), (int(cx - 8 * s), int(cy - 13 * s)), int(4 * s))
  elif clave == "guisante_blindado":
    pygame.draw.rect(
        pantalla, (45, 130, 55), (int(cx - 2 * s), int(cy + 2 * s), int(5 * s), int(13 * s))
    )
    pygame.draw.circle(
        pantalla, (150, 165, 180), (int(cx - 2 * s), int(cy - 4 * s)), int(11 * s)
    )
    pygame.draw.circle(
        pantalla, (75, 190, 75), (int(cx + 8 * s), int(cy - 4 * s)), int(6 * s)
    )
  elif clave == "guisantralladora":
    pygame.draw.rect(
        pantalla, (32, 120, 40), (int(cx - 3 * s), int(cy + 2 * s), int(6 * s), int(13 * s))
    )
    pygame.draw.circle(
        pantalla, (45, 175, 55), (int(cx - 2 * s), int(cy - 4 * s)), int(11.5 * s)
    )
    for dy_b in (-8, -4, 0):
      pygame.draw.rect(
          pantalla, (65, 210, 65), (int(cx + 3 * s), int(cy + dy_b * s), int(12 * s), int(3.5 * s)), border_radius=1
      )
    pygame.draw.circle(pantalla, (235, 240, 210), (int(cx - 9 * s), int(cy - 12 * s)), int(4 * s))
  elif clave == "patata":
    pygame.draw.ellipse(
        pantalla,
        (192, 142, 78),
        (int(cx - 11 * s), int(cy - 13 * s), int(22 * s), int(27 * s)),
    )
    pygame.draw.ellipse(
        pantalla,
        (110, 75, 35),
        (int(cx - 11 * s), int(cy - 13 * s), int(22 * s), int(27 * s)),
        2,
    )
    pygame.draw.circle(
        pantalla, (255, 255, 255), (int(cx - 4 * s), int(cy - 4 * s)), int(3 * s)
    )
    pygame.draw.circle(
        pantalla, (255, 255, 255), (int(cx + 4 * s), int(cy - 4 * s)), int(3 * s)
    )
    pygame.draw.circle(
        pantalla, (0, 0, 0), (int(cx - 3 * s), int(cy - 4 * s)), int(1.5 * s)
    )
    pygame.draw.circle(
        pantalla, (0, 0, 0), (int(cx + 5 * s), int(cy - 4 * s)), int(1.5 * s)
    )
  elif clave == "patata_blindada":
    pygame.draw.ellipse(
        pantalla, (150, 160, 175), (int(cx - 12 * s), int(cy - 14 * s), int(24 * s), int(28 * s))
    )
    pygame.draw.ellipse(
        pantalla, (75, 85, 100), (int(cx - 12 * s), int(cy - 14 * s), int(24 * s), int(28 * s)), 2
    )
    pygame.draw.rect(
        pantalla, (195, 205, 220), (int(cx - 8 * s), int(cy - 10 * s), int(16 * s), int(6 * s)), border_radius=2
    )
  elif clave == "cerezas":
    pygame.draw.line(
        pantalla,
        (50, 150, 40),
        (int(cx - 6 * s), int(cy + 3 * s)),
        (int(cx), int(cy - 10 * s)),
        2,
    )
    pygame.draw.line(
        pantalla,
        (50, 150, 40),
        (int(cx + 7 * s), int(cy + 4 * s)),
        (int(cx), int(cy - 10 * s)),
        2,
    )
    pygame.draw.circle(
        pantalla, (220, 28, 38), (int(cx - 6 * s), int(cy + 5 * s)), int(6.5 * s)
    )
    pygame.draw.circle(
        pantalla, (220, 28, 38), (int(cx + 7 * s), int(cy + 6 * s)), int(6.5 * s)
    )
  elif clave in ("ajo", "ajo_real"):
    pts = (
        (int(cx - 11 * s), int(cy + 10 * s)),
        (int(cx + 11 * s), int(cy + 10 * s)),
        (int(cx), int(cy - 14 * s)),
    )
    pygame.draw.polygon(pantalla, (242, 236, 215), pts)
    pygame.draw.polygon(pantalla, (145, 135, 115), pts, 2)
    pygame.draw.circle(
        pantalla, (70, 50, 40), (int(cx - 3 * s), int(cy)), int(2 * s)
    )
    pygame.draw.circle(
        pantalla, (70, 50, 40), (int(cx + 3 * s), int(cy)), int(2 * s)
    )
    if clave == "ajo_real":
      pygame.draw.circle(pantalla, (255, 220, 75), (int(cx), int(cy - 16 * s)), int(4 * s))
  elif clave in ("pina", "pina_real"):
    c_hojas = (
        (int(cx - 7 * s), int(cy - 8 * s)),
        (int(cx), int(cy - 18 * s)),
        (int(cx + 7 * s), int(cy - 8 * s)),
    )
    pygame.draw.polygon(pantalla, (40, 170, 55), c_hojas)
    pygame.draw.ellipse(
        pantalla,
        (240, 185, 32),
        (int(cx - 10 * s), int(cy - 9 * s), int(20 * s), int(23 * s)),
    )
    pygame.draw.ellipse(
        pantalla,
        (165, 115, 15),
        (int(cx - 10 * s), int(cy - 9 * s), int(20 * s), int(23 * s)),
        2,
    )
  elif clave in ("coco", "coco_doble"):
    pygame.draw.rect(
        pantalla,
        (115, 74, 38),
        (int(cx - 12 * s), int(cy + 5 * s), int(24 * s), int(8 * s)),
        border_radius=3,
    )
    pygame.draw.circle(
        pantalla, (128, 80, 42), (int(cx + 4 * s), int(cy - 5 * s)), int(8 * s)
    )
    pygame.draw.circle(
        pantalla, (72, 42, 20), (int(cx + 4 * s), int(cy - 5 * s)), int(8 * s), 2
    )
  elif clave == "guisante_catapulta":
    pygame.draw.rect(
        pantalla, (115, 74, 38), (int(cx - 12 * s), int(cy + 5 * s), int(24 * s), int(8 * s)), border_radius=3
    )
    pygame.draw.circle(
        pantalla, (75, 195, 70), (int(cx - 3 * s), int(cy - 5 * s)), int(9 * s)
    )
    pygame.draw.circle(
        pantalla, (130, 82, 42), (int(cx + 8 * s), int(cy - 7 * s)), int(6 * s)
    )
  elif clave == "zarzamora":
    pygame.draw.ellipse(
        pantalla,
        (36, 102, 42),
        (int(cx - 14 * s), int(cy - 4 * s), int(28 * s), int(17 * s)),
    )
    for dx, dy in ((-6, 0), (0, -4), (6, 1), (-2, 5), (4, 5)):
      pygame.draw.circle(
          pantalla,
          (95, 28, 135),
          (int(cx + dx * s), int(cy + dy * s)),
          int(4 * s),
      )
  elif clave == "seta_manzano":
    pygame.draw.rect(
        pantalla, (232, 224, 242), (int(cx - 5 * s), int(cy + 1 * s), int(10 * s), int(11 * s)), border_radius=3
    )
    pygame.draw.ellipse(
        pantalla, (145, 48, 205), (int(cx - 12 * s), int(cy - 11 * s), int(24 * s), int(15 * s))
    )
    pygame.draw.circle(pantalla, (235, 42, 42), (int(cx - 5 * s), int(cy - 4 * s)), int(3.5 * s))
    pygame.draw.circle(pantalla, (235, 42, 42), (int(cx + 5 * s), int(cy - 4 * s)), int(3.5 * s))
  elif clave == "seta":
    pygame.draw.rect(
        pantalla,
        (232, 224, 242),
        (int(cx - 5 * s), int(cy + 1 * s), int(10 * s), int(11 * s)),
        border_radius=3,
    )
    pygame.draw.ellipse(
        pantalla,
        (145, 48, 205),
        (int(cx - 12 * s), int(cy - 11 * s), int(24 * s), int(15 * s)),
    )
    pygame.draw.circle(
        pantalla, (228, 165, 255), (int(cx - 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
    pygame.draw.circle(
        pantalla, (228, 165, 255), (int(cx + 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
  elif clave == "seta_congelada":
    pygame.draw.rect(
        pantalla,
        (195, 235, 255),
        (int(cx - 6 * s), int(cy + 2 * s), int(12 * s), int(11 * s)),
        border_radius=3,
    )
    pygame.draw.ellipse(
        pantalla,
        (65, 185, 245),
        (int(cx - 14 * s), int(cy - 12 * s), int(28 * s), int(17 * s)),
    )
    pygame.draw.ellipse(
        pantalla,
        (210, 248, 255),
        (int(cx - 14 * s), int(cy - 12 * s), int(28 * s), int(17 * s)),
        2,
    )
    pygame.draw.circle(
        pantalla, (235, 252, 255), (int(cx - 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
    pygame.draw.circle(
        pantalla, (235, 252, 255), (int(cx + 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
  elif clave == "seta_explosiva":
    pygame.draw.rect(
        pantalla,
        (65, 55, 65),
        (int(cx - 6 * s), int(cy + 2 * s), int(12 * s), int(11 * s)),
        border_radius=3,
    )
    pygame.draw.ellipse(
        pantalla,
        (215, 42, 32),
        (int(cx - 14 * s), int(cy - 12 * s), int(28 * s), int(17 * s)),
    )
    pygame.draw.ellipse(
        pantalla,
        (255, 195, 55),
        (int(cx - 14 * s), int(cy - 12 * s), int(28 * s), int(17 * s)),
        2,
    )
    pygame.draw.circle(
        pantalla, (255, 225, 70), (int(cx - 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
    pygame.draw.circle(
        pantalla, (255, 225, 70), (int(cx + 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
  elif clave == "fiestera":
    pygame.draw.rect(
        pantalla,
        (225, 85, 175),
        (int(cx - 5 * s), int(cy + 2 * s), int(10 * s), int(11 * s)),
        border_radius=3,
    )
    pygame.draw.ellipse(
        pantalla,
        (245, 70, 175),
        (int(cx - 13 * s), int(cy - 11 * s), int(26 * s), int(16 * s)),
    )
    pygame.draw.circle(
        pantalla, (255, 225, 95), (int(cx - 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
    pygame.draw.circle(
        pantalla, (115, 235, 255), (int(cx + 5 * s), int(cy - 5 * s)), int(2.5 * s)
    )
    gorro = (
        (int(cx - 5 * s), int(cy - 11 * s)),
        (int(cx + 5 * s), int(cy - 11 * s)),
        (int(cx), int(cy - 21 * s)),
    )
    pygame.draw.polygon(pantalla, (255, 215, 55), gorro)


def dibujar_retrato_zombi_almanaque(tipo, cx, cy):
  """Dibuja una vista previa clara de cada zombi para el almanaque."""
  pygame.draw.ellipse(pantalla, (30, 52, 42), (cx - 18, cy + 22, 36, 10))
  if tipo == "yeti":
    pygame.draw.rect(
        pantalla, (220, 238, 250), (cx - 18, cy - 14, 36, 36), border_radius=7
    )
    pygame.draw.circle(pantalla, (185, 215, 240), (cx, cy - 22), 13)
    pygame.draw.circle(pantalla, (70, 195, 255), (cx - 4, cy - 23), 3)
    pygame.draw.circle(pantalla, (70, 195, 255), (cx + 4, cy - 23), 3)
    return
  if tipo == "cajamusica":
    pygame.draw.rect(pantalla, (235, 235, 240), (cx - 12, cy - 4, 24, 26), border_radius=4)
    pygame.draw.circle(pantalla, (122, 166, 112), (cx, cy - 14), 12)
    pygame.draw.rect(pantalla, (215, 50, 50), (cx - 21, cy - 6, 14, 14), border_radius=2)
    pygame.draw.line(pantalla, (255, 220, 80), (cx - 14, cy - 6), (cx - 14, cy - 12), 2)
    return
  if tipo == "tanque_espada":
    pygame.draw.rect(pantalla, (175, 42, 42), (cx - 18, cy - 12, 36, 34), border_radius=5)
    pygame.draw.circle(pantalla, (100, 145, 95), (cx, cy - 20), 12)
    pygame.draw.rect(pantalla, (240, 200, 50), (cx - 12, cy - 26, 24, 5))
    pygame.draw.polygon(pantalla, (225, 235, 245), ((cx - 20, cy + 2), (cx - 38, cy - 16), (cx - 16, cy - 4)))
    return
  if tipo == "bailarin":
    pygame.draw.rect(pantalla, (225, 225, 235), (cx - 12, cy - 4, 24, 26), border_radius=4)
    pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 14), 12)
    pygame.draw.circle(pantalla, (75, 45, 25), (cx, cy - 21), 13)
    pygame.draw.rect(pantalla, (255, 105, 180), (cx - 10, cy - 17, 20, 5))
    return
  if tipo == "angel_disparo":
    pygame.draw.polygon(pantalla, (245, 250, 255), ((cx + 6, cy - 6), (cx + 24, cy - 18), (cx + 16, cy + 6)))
    pygame.draw.rect(pantalla, (235, 242, 255), (cx - 12, cy - 4, 24, 26), border_radius=4)
    pygame.draw.circle(pantalla, (135, 180, 135), (cx, cy - 14), 12)
    pygame.draw.ellipse(pantalla, (255, 225, 85), (cx - 10, cy - 31, 20, 5), 2)
    return
  if tipo == "angel_cura":
    pygame.draw.polygon(pantalla, (225, 255, 235), ((cx + 6, cy - 6), (cx + 24, cy - 18), (cx + 16, cy + 6)))
    pygame.draw.rect(pantalla, (110, 210, 155), (cx - 12, cy - 4, 24, 26), border_radius=4)
    pygame.draw.circle(pantalla, (135, 180, 135), (cx, cy - 14), 12)
    pygame.draw.ellipse(pantalla, (140, 255, 175), (cx - 10, cy - 31, 20, 5), 2)
    return
  if tipo == "angel_volador":
    pygame.draw.polygon(pantalla, (215, 240, 255), ((cx + 6, cy - 8), (cx + 26, cy - 22), (cx + 18, cy + 4)))
    pygame.draw.rect(pantalla, (125, 195, 245), (cx - 12, cy - 6, 24, 26), border_radius=4)
    pygame.draw.circle(pantalla, (135, 180, 135), (cx, cy - 16), 12)
    pygame.draw.ellipse(pantalla, (140, 235, 255), (cx - 10, cy - 33, 20, 5), 2)
    return
  if tipo == "arcangel":
    pygame.draw.polygon(pantalla, (255, 245, 210), ((cx + 12, cy - 16), (cx + 38, cy - 36), (cx + 26, cy + 8)))
    pygame.draw.rect(pantalla, (240, 225, 165), (cx - 22, cy - 16, 44, 38), border_radius=7)
    pygame.draw.circle(pantalla, (145, 185, 140), (cx - 2, cy - 28), 12)
    pygame.draw.ellipse(pantalla, (255, 215, 55), (cx - 14, cy - 46, 24, 6), 3)
    return
  if tipo == "demonio":
    pygame.draw.rect(
        pantalla, (145, 24, 24), (cx - 12, cy - 4, 24, 26), border_radius=4
    )
    pygame.draw.circle(pantalla, (195, 38, 38), (cx, cy - 14), 12)
    pygame.draw.polygon(pantalla, (255, 215, 80), ((cx - 9, cy - 22), (cx - 4, cy - 22), (cx - 11, cy - 33)))
    pygame.draw.polygon(pantalla, (255, 215, 80), ((cx + 4, cy - 22), (cx + 9, cy - 22), (cx + 11, cy - 33)))
    return
  if tipo == "diablo":
    pygame.draw.rect(
        pantalla, (95, 20, 125), (cx - 12, cy - 4, 24, 26), border_radius=4
    )
    pygame.draw.circle(pantalla, (155, 35, 165), (cx, cy - 14), 12)
    pygame.draw.polygon(pantalla, (255, 95, 195), ((cx - 8, cy - 22), (cx - 3, cy - 22), (cx - 9, cy - 32)))
    pygame.draw.polygon(pantalla, (255, 95, 195), ((cx + 3, cy - 22), (cx + 8, cy - 22), (cx + 9, cy - 32)))
    return
  if tipo == "reydemonio":
    pygame.draw.rect(
        pantalla, (125, 14, 18), (cx - 22, cy - 16, 44, 38), border_radius=7
    )
    pygame.draw.circle(pantalla, (175, 25, 28), (cx - 2, cy - 28), 12)
    corona = ((cx - 12, cy - 38), (cx - 8, cy - 48), (cx - 2, cy - 40), (cx + 4, cy - 48), (cx + 8, cy - 38))
    pygame.draw.polygon(pantalla, (255, 215, 45), corona)
    return
  if tipo == "zombistein":
    pygame.draw.rect(
        pantalla, (85, 62, 42), (cx - 22, cy - 16, 44, 38), border_radius=7
    )
    pygame.draw.circle(pantalla, (112, 152, 98), (cx - 3, cy - 28), 11)
    pygame.draw.circle(pantalla, (255, 65, 65), (cx - 7, cy - 29), 3)
    pygame.draw.line(
        pantalla, (125, 85, 45), (cx - 20, cy - 18), (cx - 30, cy + 20), 6
    )
    return
  if tipo in ("tanque", "cubo_tanque"):
    pygame.draw.rect(
        pantalla, (55, 65, 75), (cx - 18, cy - 12, 36, 34), border_radius=5
    )
    pygame.draw.circle(pantalla, (100, 145, 95), (cx, cy - 20), 12)
    if tipo == "cubo_tanque":
      pygame.draw.rect(pantalla, (165, 175, 190), (cx - 12, cy - 36, 24, 17))
    return
  if tipo == "ladron":
    pygame.draw.rect(
        pantalla, (35, 38, 46), (cx - 12, cy - 4, 24, 26), border_radius=4
    )
    pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 14), 12)
    pygame.draw.rect(pantalla, (20, 20, 24), (cx - 11, cy - 18, 22, 6))
    pygame.draw.circle(pantalla, (255, 225, 80), (cx - 4, cy - 15), 2)
    pygame.draw.circle(pantalla, (255, 225, 80), (cx + 4, cy - 15), 2)
    pygame.draw.circle(pantalla, (145, 105, 60), (cx + 15, cy + 6), 9)
    return
  if tipo == "asaltador":
    pygame.draw.rect(
        pantalla, (42, 58, 76), (cx - 12, cy - 4, 24, 26), border_radius=4
    )
    pygame.draw.rect(pantalla, (30, 34, 42), (cx - 26, cy - 4, 26, 6))
    pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 14), 12)
    pygame.draw.arc(
        pantalla, (32, 48, 66), (cx - 13, cy - 28, 26, 20), 0, math.pi, 6
    )
    pygame.draw.rect(pantalla, (90, 210, 255), (cx - 9, cy - 17, 12, 4))
    return

  color_traje = {
      "normal": (65, 75, 105),
      "cono": (65, 75, 105),
      "cubo": (65, 75, 105),
      "atletico": (185, 45, 45),
      "rugby": (30, 85, 175),
      "soldado": (62, 92, 54),
      "tumbarocas": (72, 62, 56),
      "periodico": (105, 78, 52),
  }.get(tipo, (65, 75, 105))
  pygame.draw.rect(
      pantalla, color_traje, (cx - 11, cy - 4, 22, 26), border_radius=4
  )
  pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 14), 12)
  pygame.draw.circle(pantalla, (255, 235, 90), (cx - 4, cy - 15), 2)
  if tipo == "cono":
    pygame.draw.polygon(
        pantalla, (240, 120, 20), ((cx - 10, cy - 22), (cx + 10, cy - 22), (cx, cy - 42))
    )
  elif tipo == "cubo":
    pygame.draw.rect(pantalla, (160, 170, 185), (cx - 10, cy - 36, 20, 17))
  elif tipo == "periodico":
    pygame.draw.rect(pantalla, (242, 240, 232), (cx - 19, cy - 8, 14, 18))


class Particula:

  def __init__(self, x, y, vx, vy, color, radio=4, vida=0.45, gravedad=180.0):
    self.x = float(x)
    self.y = float(y)
    self.vx = float(vx)
    self.vy = float(vy)
    self.color = color
    self.radio = radio
    self.vida = vida
    self.vida_max = vida
    self.gravedad = gravedad

  def actualizar(self, dt):
    self.vida -= dt
    self.vy += self.gravedad * dt
    self.x += self.vx * dt
    self.y += self.vy * dt

  def dibujar(self):
    if self.vida <= 0:
      return
    alfa = max(0, int(255 * (self.vida / self.vida_max)))
    r = max(1, int(self.radio * (0.4 + 0.6 * (self.vida / self.vida_max))))
    surf = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(surf, (*self.color, alfa), (r + 1, r + 1), r)
    pantalla.blit(surf, (int(self.x) - r - 1, int(self.y) - r - 1))


class TextoFlotante:

  def __init__(self, x, y, texto, color=(255, 240, 110)):
    self.x = float(x)
    self.y = float(y)
    self.texto = texto
    self.color = color
    self.vida = 0.85
    self.vida_max = 0.85

  def actualizar(self, dt):
    self.vida -= dt
    self.y -= 36.0 * dt

  def dibujar(self):
    if self.vida <= 0:
      return
    alfa = max(0, int(255 * (self.vida / self.vida_max)))
    render_sombra = fuente_peq.render(self.texto, True, (20, 20, 20))
    render_txt = fuente_peq.render(self.texto, True, self.color)
    render_sombra.set_alpha(alfa)
    render_txt.set_alpha(alfa)
    pantalla.blit(render_sombra, (int(self.x) + 1, int(self.y) + 1))
    pantalla.blit(render_txt, (int(self.x), int(self.y)))


class Explosion:

  def __init__(self, x, y, radio_max=105, color_ext=(255, 100, 20)):
    self.x = int(x)
    self.y = int(y)
    self.tiempo = 0.52
    self.max_tiempo = 0.52
    self.radio_max = radio_max
    self.color_ext = color_ext

  def actualizar(self, dt):
    self.tiempo -= dt

  def dibujar(self):
    progreso = 1.0 - (self.tiempo / self.max_tiempo)
    radio = int(26 + progreso * self.radio_max)
    surf = pygame.Surface((radio * 2 + 12, radio * 2 + 12), pygame.SRCALPHA)
    centro = (radio + 6, radio + 6)
    alpha = max(0, int(230 * (1.0 - progreso)))
    pygame.draw.circle(
        surf, (255, 255, 240, int(alpha * 0.7)), centro, radio + 4, 4
    )
    pygame.draw.circle(surf, (*self.color_ext, alpha), centro, radio)
    pygame.draw.circle(
        surf, (220, 245, 255, alpha), centro, int(radio * 0.65)
    )
    pygame.draw.circle(
        surf, (255, 255, 255, alpha), centro, int(radio * 0.30)
    )
    pantalla.blit(surf, (self.x - radio - 6, self.y - radio - 6))


class Crater:

  def __init__(self, fila, col):
    self.fila = fila
    self.col = col
    self.x = float(MARGEN_IZQ + col * TAM_CELDA + TAM_CELDA // 2)
    self.y = float(MARGEN_SUP + fila * TAM_CELDA + TAM_CELDA // 2)
    self.duracion = 45.0

  def actualizar(self, dt):
    self.duracion -= dt

  def dibujar(self):
    cx, cy = int(self.x), int(self.y)
    pygame.draw.ellipse(pantalla, (22, 18, 22), (cx - 32, cy - 18, 64, 40))
    pygame.draw.ellipse(pantalla, (48, 36, 32), (cx - 26, cy - 13, 52, 30))
    pygame.draw.ellipse(pantalla, (85, 62, 48), (cx - 32, cy - 18, 64, 40), 2)
    pygame.draw.line(pantalla, (12, 10, 12), (cx - 18, cy), (cx + 16, cy + 4), 3)
    pygame.draw.line(pantalla, (12, 10, 12), (cx - 6, cy - 10), (cx + 4, cy + 12), 2)


class Tumba:

  def __init__(self, fila, col):
    self.fila = fila
    self.col = col
    self.x = float(MARGEN_IZQ + col * TAM_CELDA + TAM_CELDA // 2)
    self.y = float(MARGEN_SUP + fila * TAM_CELDA + TAM_CELDA // 2)
    self.vida = 320.0
    self.vida_max = 320.0
    self.timer_invocar = random.uniform(6.0, 9.0)

  def actualizar(self, dt, zombis, particulas):
    self.timer_invocar -= dt
    if self.timer_invocar <= 0:
      self.timer_invocar = random.uniform(11.5, 15.0)
      nuevo = Zombi("normal", self.fila)
      nuevo.x = self.x - 6.0
      zombis.append(nuevo)
      for _ in range(12):
        ang = random.uniform(0, math.pi * 2)
        vel = random.uniform(30, 95)
        particulas.append(
            Particula(
                self.x,
                self.y + 8,
                math.cos(ang) * vel,
                math.sin(ang) * vel - 30,
                (115, 95, 80),
                radio=4,
                vida=0.45,
                gravedad=160.0,
            )
        )

  def dibujar(self):
    cx, cy = int(self.x), int(self.y)
    pygame.draw.ellipse(pantalla, (72, 50, 32), (cx - 26, cy + 12, 52, 18))
    pygame.draw.ellipse(pantalla, (98, 68, 42), (cx - 22, cy + 10, 44, 14))
    pygame.draw.rect(
        pantalla,
        (115, 120, 128),
        (cx - 17, cy - 22, 34, 38),
        border_top_left_radius=14,
        border_top_right_radius=14,
    )
    pygame.draw.rect(
        pantalla,
        (70, 74, 82),
        (cx - 17, cy - 22, 34, 38),
        3,
        border_top_left_radius=14,
        border_top_right_radius=14,
    )
    pygame.draw.line(pantalla, (65, 68, 75), (cx, cy - 12), (cx, cy + 6), 3)
    pygame.draw.line(
        pantalla, (65, 68, 75), (cx - 7, cy - 5), (cx + 7, cy - 5), 3
    )
    if self.vida < self.vida_max:
      ancho_b = int((self.vida / self.vida_max) * 36)
      pygame.draw.rect(pantalla, (50, 20, 20), (cx - 18, cy + 28, 36, 4))
      pygame.draw.rect(
          pantalla, (185, 195, 210), (cx - 18, cy + 28, ancho_b, 4)
      )


class Manzana:

  def __init__(self, x, y, destino_y, valor=25):
    self.x = float(x)
    self.y = float(y)
    self.destino_y = float(destino_y)
    self.valor = valor
    self.vida = 10.5
    self.tiempo = random.uniform(0.0, 6.28)
    self.aterrizo = False
    self.rebote = 0.0
    self.rect = pygame.Rect(int(self.x - 22), int(self.y - 22), 44, 44)

  def actualizar(self, dt, particulas):
    self.tiempo += dt
    if self.y < self.destino_y:
      self.y += 82 * dt
      if random.random() < 0.45:
        particulas.append(
            Particula(
                self.x + random.uniform(-8, 8),
                self.y - 10,
                random.uniform(-14, 14),
                random.uniform(-25, -5),
                (255, 240, 130),
                radio=3,
                vida=0.35,
                gravedad=0.0,
            )
        )
      if self.y >= self.destino_y and not self.aterrizo:
        self.y = self.destino_y
        self.aterrizo = True
        self.rebote = 0.28
        for _ in range(7):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(25, 65)
          particulas.append(
              Particula(
                  self.x,
                  self.y + 8,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 25,
                  (255, 235, 110),
                  radio=3,
                  vida=0.38,
                  gravedad=120.0,
              )
          )

    if self.rebote > 0:
      self.rebote = max(0.0, self.rebote - dt)

    self.vida -= dt
    self.rect.center = (int(self.x), int(self.y))

  def dibujar(self):
    pulso = math.sin(self.tiempo * 5.0) * 2.5
    salto_rebote = (
        -math.sin((self.rebote / 0.28) * math.pi) * 9.0
        if self.rebote > 0
        else 0.0
    )
    cx, cy = int(self.x), int(self.y + salto_rebote)

    dist_suelo = max(0.0, self.destino_y - self.y)
    escala_sombra = max(0.45, 1.0 - dist_suelo / 240.0)
    sw = int(28 * escala_sombra)
    sh = int(9 * escala_sombra)
    pygame.draw.ellipse(
        pantalla, (28, 82, 28), (cx - sw // 2, int(self.destino_y) + 12, sw, sh)
    )

    halo_r = int(23 + pulso)
    halo_surf = pygame.Surface((halo_r * 2 + 4, halo_r * 2 + 4), pygame.SRCALPHA)
    pygame.draw.circle(
        halo_surf, (255, 245, 150, 95), (halo_r + 2, halo_r + 2), halo_r
    )
    pantalla.blit(halo_surf, (cx - halo_r - 2, cy - halo_r - 2))

    pygame.draw.circle(pantalla, (165, 20, 25), (cx, cy + 1), 16)
    pygame.draw.circle(pantalla, (225, 38, 38), (cx, cy), 15)
    pygame.draw.circle(pantalla, (255, 145, 145), (cx - 5, cy - 5), 4)
    pygame.draw.line(pantalla, (100, 60, 20), (cx, cy - 13), (cx, cy - 20), 3)
    pygame.draw.ellipse(pantalla, (60, 195, 60), (cx + 1, cy - 20, 11, 6))


class Proyectil:

  def __init__(self, fila, x, y, tipo="guisante", max_distancia=None):
    self.fila = fila
    self.x = float(x)
    self.x_inicio = float(x)
    self.y = float(y)
    self.y_base = float(y)
    self.tipo = tipo
    self.tiempo = 0.0
    self.max_distancia = max_distancia

    if tipo == "guisante":
      self.vel = 385.0
      self.dano = 22
    elif tipo == "guisante_rojo":
      self.vel = 385.0
      self.dano = 32
    elif tipo == "espora":
      self.vel = 340.0
      self.dano = 20
    elif tipo == "espora_rosa":
      self.vel = 365.0
      self.dano = 28
    elif tipo == "bola_fuego":
      self.vel = -295.0
      self.dano = 48
    elif tipo == "rayo_angel":
      self.vel = -345.0
      self.dano = 46
    elif tipo == "mini_ajo":
      self.vel = 330.0
      self.dano = 10
    elif tipo == "trozo_pina":
      self.vel = 350.0
      self.dano = 27
    elif tipo == "bala_zombi":
      self.vel = -310.0
      self.dano = 28
    elif tipo == "bala_asaltador":
      self.vel = -355.0
      self.dano = 34
    else:
      self.vel = 280.0
      self.dano = 105

  def actualizar(self, dt):
    self.tiempo += dt
    self.x += self.vel * dt
    if self.tipo == "coco":
      arco = -abs(math.sin(self.tiempo * 5.2)) * 28.0
      self.y = self.y_base + arco

  def fuera_de_rango(self):
    if self.max_distancia is None:
      return False
    return abs(self.x - self.x_inicio) >= self.max_distancia

  def dano_contra(self, zombi):
    if self.tipo == "coco" and zombi.vida_max >= 850:
      return int(self.dano * 1.50)
    return self.dano

  def dibujar(self):
    cx, cy = int(self.x), int(self.y)
    if self.tipo == "guisante":
      pygame.draw.circle(pantalla, (35, 125, 35), (cx, cy), 9)
      pygame.draw.circle(pantalla, (95, 235, 95), (cx, cy), 7)
      pygame.draw.circle(pantalla, (215, 255, 215), (cx - 2, cy - 2), 3)
    elif self.tipo == "guisante_rojo":
      pygame.draw.circle(pantalla, (165, 20, 25), (cx, cy), 10)
      pygame.draw.circle(pantalla, (245, 55, 55), (cx, cy), 8)
      pygame.draw.circle(pantalla, (255, 195, 175), (cx - 2, cy - 2), 3)
    elif self.tipo == "espora":
      pygame.draw.circle(pantalla, (125, 45, 175), (cx, cy), 8)
      pygame.draw.circle(pantalla, (205, 125, 255), (cx, cy), 5)
      pygame.draw.circle(pantalla, (250, 225, 255), (cx - 2, cy - 2), 2)
    elif self.tipo == "espora_rosa":
      pygame.draw.circle(pantalla, (215, 45, 145), (cx, cy), 9)
      pygame.draw.circle(pantalla, (255, 130, 210), (cx, cy), 6)
      pygame.draw.circle(pantalla, (255, 230, 248), (cx - 2, cy - 2), 2)
    elif self.tipo == "bola_fuego":
      pygame.draw.circle(pantalla, (235, 55, 15), (cx, cy), 11)
      pygame.draw.circle(pantalla, (255, 165, 30), (cx - 2, cy), 7)
      pygame.draw.circle(pantalla, (255, 240, 140), (cx - 4, cy), 4)
    elif self.tipo == "rayo_angel":
      pygame.draw.circle(pantalla, (255, 225, 95), (cx, cy), 11)
      pygame.draw.circle(pantalla, (255, 250, 205), (cx - 2, cy), 7)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx - 4, cy), 4)
    elif self.tipo == "mini_ajo":
      pts = ((cx - 7, cy + 5), (cx + 7, cy + 5), (cx, cy - 8))
      pygame.draw.polygon(pantalla, (245, 240, 222), pts)
      pygame.draw.polygon(pantalla, (165, 155, 130), pts, 2)
    elif self.tipo == "trozo_pina":
      rombo = ((cx - 9, cy), (cx, cy - 7), (cx + 9, cy), (cx, cy + 7))
      pygame.draw.polygon(pantalla, (250, 200, 35), rombo)
      pygame.draw.polygon(pantalla, (175, 120, 15), rombo, 2)
    elif self.tipo == "bala_zombi":
      pygame.draw.ellipse(pantalla, (235, 70, 45), (cx - 9, cy - 5, 18, 10))
      pygame.draw.circle(pantalla, (255, 215, 90), (cx - 5, cy), 4)
    elif self.tipo == "bala_asaltador":
      pygame.draw.ellipse(pantalla, (55, 185, 255), (cx - 11, cy - 5, 22, 10))
      pygame.draw.circle(pantalla, (220, 250, 255), (cx - 6, cy), 4)
    else:
      pygame.draw.circle(pantalla, (30, 75, 30), (cx, int(self.y_base) + 12), 10)
      pygame.draw.circle(pantalla, (115, 72, 38), (cx, cy), 13)
      pygame.draw.circle(pantalla, (80, 48, 24), (cx, cy), 13, 3)
      pygame.draw.circle(pantalla, (60, 35, 18), (cx - 3, cy - 3), 2)
      pygame.draw.circle(pantalla, (60, 35, 18), (cx + 3, cy - 3), 2)
      pygame.draw.circle(pantalla, (60, 35, 18), (cx, cy + 3), 2)


class Planta:

  def __init__(self, tipo, fila, col):
    self.tipo = tipo
    self.fila = fila
    self.col = col
    self.x = MARGEN_IZQ + col * TAM_CELDA + TAM_CELDA // 2
    self.y = MARGEN_SUP + fila * TAM_CELDA + TAM_CELDA // 2
    self.timer = 0.0
    self.timer_disparo_ajo = 8.5
    self.segundo_disparo = -1.0
    self.rafaga_restante = 0
    self.timer_rafaga = 0.0
    self.explotar_ahora = False
    self.congelar_ahora = False
    self.explotar_seta_ahora = False
    self.anim_disparo = 0.0
    self.presa = None
    self.timer_dano_mora = 0.0
    self.congelado_timer = 0.0

    if tipo == "patata":
      self.vida = 480
      self.vida_max = 480
    elif tipo in ("patata_blindada", "guisante_blindado"):
      self.vida = 1250 if tipo == "guisante_blindado" else 1150
      self.vida_max = self.vida
    elif tipo == "ajo":
      self.vida = 420
      self.vida_max = 420
    elif tipo == "ajo_real":
      self.vida = 680
      self.vida_max = 680
    elif tipo in ("cerezas", "seta_congelada"):
      self.vida = 999
      self.vida_max = 999
    elif tipo == "seta_explosiva":
      self.vida = 80
      self.vida_max = 80
    elif tipo in ("guisante_cereza", "guisantralladora", "guisante_catapulta"):
      self.vida = 195
      self.vida_max = 195
    elif tipo in ("coco", "coco_doble"):
      self.vida = 210 if tipo == "coco_doble" else 150
      self.vida_max = self.vida
    elif tipo == "pina_real":
      self.vida = 185
      self.vida_max = 185
    elif tipo == "zarzamora":
      self.vida = 260
      self.vida_max = 260
    elif tipo in ("seta", "seta_manzano", "fiestera"):
      self.vida = 125 if tipo == "seta_manzano" else (110 if tipo == "fiestera" else 95)
      self.vida_max = self.vida
    else:
      self.vida = 115
      self.vida_max = 115

  def evolucionar(self):
    if self.tipo == "manzano":
      self.tipo = "peral"
      self.vida = 170
      self.vida_max = 170
      return True
    if self.tipo == "lanzaguisantes":
      self.tipo = "repetidora"
      self.vida = 170
      self.vida_max = 170
      return True
    if self.tipo == "patata":
      self.tipo = "patata_blindada"
      self.vida = 1150
      self.vida_max = 1150
      return True
    if self.tipo == "pina":
      self.tipo = "pina_real"
      self.vida = 185
      self.vida_max = 185
      return True
    if self.tipo == "ajo":
      self.tipo = "ajo_real"
      self.vida = 680
      self.vida_max = 680
      return True
    if self.tipo == "coco":
      self.tipo = "coco_doble"
      self.vida = 210
      self.vida_max = 210
      return True
    return False

  def actualizar(self, dt, zombis, proyectiles, manzanas, particulas, textos):
    if self.congelado_timer > 0:
      self.congelado_timer = max(0.0, self.congelado_timer - dt)
      return
    self.timer += dt
    if self.anim_disparo > 0:
      self.anim_disparo = max(0.0, self.anim_disparo - dt)

    if self.tipo == "cerezas":
      if self.timer >= 0.72:
        self.explotar_ahora = True
      return

    if self.tipo == "seta_congelada":
      if self.timer >= 0.55:
        self.congelar_ahora = True
      return

    if self.tipo == "seta_explosiva":
      if self.vida < self.vida_max:
        self.explotar_seta_ahora = True
      return

    if self.tipo == "ajo":
      return

    if self.tipo == "ajo_real":
      self.timer_disparo_ajo += dt
      hay_zombi = any(z.fila == self.fila and z.x > self.x for z in zombis)
      if hay_zombi and self.timer_disparo_ajo >= 10.0:
        self.timer_disparo_ajo = 0.0
        self.anim_disparo = 0.18
        proyectiles.append(
            Proyectil(self.fila, self.x + 18, self.y - 6, "mini_ajo")
        )
      return

    if self.tipo == "fiestera":
      hay_zombi_sin_gorro = any(
          z.fila == self.fila and z.x > self.x and not z.gorro_fiesta
          for z in zombis
      )
      if hay_zombi_sin_gorro and self.timer >= 1.35:
        self.timer = 0.0
        self.anim_disparo = 0.15
        proyectiles.append(
            Proyectil(self.fila, self.x + 18, self.y - 5, "espora_rosa")
        )
      return

    if self.tipo == "seta":
      rango_seta = TAM_CELDA * 3.1
      hay_zombi_cerca = any(
          z.fila == self.fila and 0 < (z.x - self.x) <= rango_seta
          for z in zombis
      )
      if hay_zombi_cerca and self.timer >= 1.35:
        self.timer = 0.0
        self.anim_disparo = 0.14
        proyectiles.append(
            Proyectil(
                self.fila,
                self.x + 16,
                self.y - 4,
                "espora",
                max_distancia=rango_seta,
            )
        )
      return

    if self.tipo == "zarzamora":
      if self.presa is not None:
        if self.presa not in zombis or self.presa.vida <= 0:
          self.presa = None
        else:
          self.presa.atrapado_por = self
          self.presa.x = float(self.x + 6)
          self.timer_dano_mora += dt
          if self.timer_dano_mora >= 0.45:
            self.timer_dano_mora = 0.0
            dano_mora = 48
            self.presa.recibir_dano(dano_mora)
            textos.append(
                TextoFlotante(
                    self.presa.x - 10,
                    self.presa.y - 28,
                    f"-{dano_mora}",
                    (195, 95, 255),
                )
            )
            for _ in range(5):
              ang = random.uniform(0, math.pi * 2)
              vel = random.uniform(25, 75)
              particulas.append(
                  Particula(
                      self.presa.x,
                      self.presa.y,
                      math.cos(ang) * vel,
                      math.sin(ang) * vel - 15,
                      (145, 45, 175),
                      radio=3,
                      vida=0.35,
                      gravedad=120.0,
                  )
              )
      else:
        for z in zombis:
          if (
              z.fila == self.fila
              and z.atrapado_por is None
              and abs(z.x - self.x) < 38
          ):
            self.presa = z
            z.atrapado_por = self
            self.timer_dano_mora = 0.0
            break
      return

    if self.tipo in ("manzano", "peral", "seta_manzano"):
      cadencia_m = 6.2 if self.tipo == "seta_manzano" else 6.8
      if self.timer >= cadencia_m:
        self.timer = 0.0
        valor = 50 if self.tipo in ("peral", "seta_manzano") else 25
        manzanas.append(
            Manzana(
                self.x + random.randint(-15, 15),
                self.y - 10,
                self.y + 15,
                valor,
            )
        )

    if self.tipo == "guisantralladora":
      if self.rafaga_restante > 0:
        self.timer_rafaga -= dt
        if self.timer_rafaga <= 0:
          self.rafaga_restante -= 1
          self.timer_rafaga = 0.14
          self.anim_disparo = 0.12
          proyectiles.append(
              Proyectil(self.fila, self.x + 22, self.y - 8, "guisante")
          )
      else:
        hay_zombi = any(z.fila == self.fila and z.x > self.x for z in zombis)
        if hay_zombi and self.timer >= 1.65:
          self.timer = 0.0
          self.rafaga_restante = 3
          self.timer_rafaga = 0.0
      return

    if self.tipo == "guisante_catapulta":
      if self.timer >= 1.85:
        hay_misma_fila = any(z.fila == self.fila and z.x > self.x for z in zombis)
        if hay_misma_fila:
          self.timer = 0.0
          self.anim_disparo = 0.22
          proyectiles.append(
              Proyectil(self.fila, self.x + 22, self.y - 12, "coco")
          )
        else:
          filas_cercanas = [
              f for f in (self.fila - 1, self.fila + 1)
              if 0 <= f < FILAS and any(z.fila == f and z.x > self.x for z in zombis)
          ]
          if filas_cercanas:
            self.timer = 0.0
            self.anim_disparo = 0.20
            f_obj = random.choice(filas_cercanas)
            y_obj = MARGEN_SUP + f_obj * TAM_CELDA + TAM_CELDA // 2 - 8
            proyectiles.append(
                Proyectil(f_obj, self.x + 22, y_obj, "guisante_rojo")
            )
      return

    if self.tipo in ("lanzaguisantes", "repetidora", "guisante_cereza", "guisante_blindado"):
      hay_zombi = any(z.fila == self.fila and z.x > self.x for z in zombis)
      if hay_zombi and self.timer >= 1.5:
        self.timer = 0.0
        self.anim_disparo = 0.16
        tipo_p = "guisante_rojo" if self.tipo == "guisante_cereza" else "guisante"
        proyectiles.append(
            Proyectil(self.fila, self.x + 22, self.y - 8, tipo_p)
        )
        if self.tipo == "repetidora":
          self.segundo_disparo = 0.22

      if self.segundo_disparo > 0:
        self.segundo_disparo -= dt
        if self.segundo_disparo <= 0:
          self.segundo_disparo = -1.0
          self.anim_disparo = 0.16
          proyectiles.append(
              Proyectil(self.fila, self.x + 22, self.y - 8, "guisante")
          )

    elif self.tipo in ("pina", "pina_real"):
      filas_obj = []
      if self.fila > 0:
        filas_obj.append(self.fila - 1)
      if self.tipo == "pina_real":
        filas_obj.append(self.fila)
      if self.fila < FILAS - 1:
        filas_obj.append(self.fila + 1)

      hay_zombi_objetivo = any(
          z.fila in filas_obj and z.x > self.x for z in zombis
      )
      if hay_zombi_objetivo and self.timer >= 1.60:
        self.timer = 0.0
        self.anim_disparo = 0.18
        for f_dest in filas_obj:
          y_dest = MARGEN_SUP + f_dest * TAM_CELDA + TAM_CELDA // 2 - 6
          proyectiles.append(
              Proyectil(f_dest, self.x + 20, y_dest, "trozo_pina")
          )

    elif self.tipo in ("coco", "coco_doble"):
      cadencia_coco = 1.35 if self.tipo == "coco_doble" else 2.55
      hay_zombi = any(z.fila == self.fila and z.x > self.x for z in zombis)
      if hay_zombi and self.timer >= cadencia_coco:
        self.timer = 0.0
        self.anim_disparo = 0.22
        proyectiles.append(
            Proyectil(self.fila, self.x + 22, self.y - 12, "coco")
        )

  def dibujar(self):
    retroceso = -3 if self.anim_disparo > 0 else 0
    cx, cy = self.x + retroceso, self.y
    pygame.draw.ellipse(pantalla, (30, 86, 30), (self.x - 24, cy + 20, 48, 13))

    if self.tipo == "manzano":
      pygame.draw.rect(pantalla, (120, 75, 35), (cx - 6, cy + 4, 12, 23))
      pygame.draw.circle(pantalla, (45, 155, 55), (cx, cy - 7), 24)
      pygame.draw.circle(pantalla, (225, 45, 45), (cx - 9, cy - 8), 5)
      pygame.draw.circle(pantalla, (225, 45, 45), (cx + 10, cy - 4), 5)

    elif self.tipo == "peral":
      pygame.draw.rect(pantalla, (95, 58, 25), (cx - 8, cy + 3, 16, 25))
      pygame.draw.circle(pantalla, (55, 175, 70), (cx, cy - 8), 27)
      pygame.draw.circle(pantalla, (230, 220, 50), (cx - 10, cy - 8), 6)
      pygame.draw.circle(pantalla, (230, 220, 50), (cx + 10, cy - 6), 6)
      pygame.draw.circle(pantalla, (230, 220, 50), (cx, cy - 18), 6)

    elif self.tipo in ("seta", "seta_manzano"):
      pygame.draw.rect(
          pantalla, (230, 220, 240), (cx - 8, cy + 2, 16, 18), border_radius=4
      )
      pygame.draw.ellipse(pantalla, (135, 45, 195), (cx - 21, cy - 18, 42, 26))
      pygame.draw.ellipse(
          pantalla, (85, 25, 130), (cx - 21, cy - 18, 42, 26), 2
      )
      if self.tipo == "seta_manzano":
        pygame.draw.circle(pantalla, (235, 42, 42), (cx - 9, cy - 8), 5)
        pygame.draw.circle(pantalla, (235, 42, 42), (cx + 8, cy - 8), 5)
        pygame.draw.circle(pantalla, (235, 42, 42), (cx, cy - 13), 4)
      else:
        pygame.draw.circle(pantalla, (225, 160, 255), (cx - 9, cy - 8), 4)
        pygame.draw.circle(pantalla, (225, 160, 255), (cx + 8, cy - 9), 4)
        pygame.draw.circle(pantalla, (225, 160, 255), (cx, cy - 13), 3)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx - 4, cy + 8), 3)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx + 4, cy + 8), 3)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx - 3, cy + 8), 2)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx + 5, cy + 8), 2)

    elif self.tipo == "fiestera":
      pygame.draw.rect(
          pantalla, (225, 95, 175), (cx - 9, cy + 2, 18, 19), border_radius=4
      )
      pygame.draw.ellipse(pantalla, (240, 65, 170), (cx - 22, cy - 18, 44, 27))
      pygame.draw.ellipse(
          pantalla, (165, 25, 110), (cx - 22, cy - 18, 44, 27), 2
      )
      pygame.draw.circle(pantalla, (255, 225, 85), (cx - 10, cy - 8), 4)
      pygame.draw.circle(pantalla, (110, 235, 255), (cx + 9, cy - 8), 4)
      pygame.draw.circle(pantalla, (150, 255, 145), (cx, cy - 12), 3)
      gorro_p = ((cx - 8, cy - 18), (cx + 8, cy - 18), (cx, cy - 33))
      pygame.draw.polygon(pantalla, (255, 215, 50), gorro_p)
      pygame.draw.circle(pantalla, (255, 80, 180), (cx, cy - 34), 3)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx - 4, cy + 8), 3)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx + 4, cy + 8), 3)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx - 3, cy + 8), 2)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx + 5, cy + 8), 2)

    elif self.tipo == "seta_congelada":
      pulso = int(self.timer * 14)
      pygame.draw.rect(
          pantalla, (195, 238, 255), (cx - 10, cy + 2, 20, 19), border_radius=5
      )
      pygame.draw.ellipse(
          pantalla,
          (60, 185, 245),
          (cx - 24 - pulso, cy - 22 - pulso, 48 + pulso * 2, 30 + pulso * 2),
      )
      pygame.draw.ellipse(
          pantalla,
          (225, 250, 255),
          (cx - 24 - pulso, cy - 22 - pulso, 48 + pulso * 2, 30 + pulso * 2),
          3,
      )
      pygame.draw.circle(pantalla, (235, 252, 255), (cx - 10, cy - 10), 4)
      pygame.draw.circle(pantalla, (235, 252, 255), (cx + 10, cy - 10), 4)
      pygame.draw.circle(pantalla, (235, 252, 255), (cx, cy - 16), 4)

    elif self.tipo == "seta_explosiva":
      latido = int(abs(math.sin(self.timer * 6.0)) * 3)
      pygame.draw.rect(
          pantalla, (60, 52, 62), (cx - 10, cy + 2, 20, 19), border_radius=5
      )
      pygame.draw.ellipse(
          pantalla,
          (215, 38, 28),
          (cx - 24 - latido, cy - 21 - latido, 48 + latido * 2, 29 + latido * 2),
      )
      pygame.draw.ellipse(
          pantalla,
          (255, 205, 65),
          (cx - 24 - latido, cy - 21 - latido, 48 + latido * 2, 29 + latido * 2),
          3,
      )
      pygame.draw.circle(pantalla, (255, 225, 70), (cx - 9, cy - 9), 4)
      pygame.draw.circle(pantalla, (255, 225, 70), (cx + 9, cy - 9), 4)
      pygame.draw.line(pantalla, (255, 245, 160), (cx, cy - 21), (cx + 4, cy - 31), 3)
      pygame.draw.circle(pantalla, (255, 120, 30), (cx + 4, cy - 32), 4)

    elif self.tipo == "guisante_blindado":
      pygame.draw.ellipse(pantalla, (145, 160, 175), (cx - 18, cy - 6, 36, 32))
      pygame.draw.ellipse(pantalla, (75, 85, 100), (cx - 18, cy - 6, 36, 32), 3)
      pygame.draw.circle(pantalla, (65, 200, 65), (cx + 6, cy - 12), 15)
      pygame.draw.rect(pantalla, (65, 200, 65), (cx + 12, cy - 17, 15, 11), border_radius=3)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx + 8, cy - 15), 3)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx + 9, cy - 15), 1.5)

    elif self.tipo == "guisantralladora":
      pygame.draw.rect(pantalla, (32, 120, 40), (cx - 5, cy + 2, 10, 24))
      pygame.draw.circle(pantalla, (45, 175, 55), (cx - 2, cy - 8), 19)
      for dy_b in (-16, -9, -2):
        pygame.draw.rect(pantalla, (65, 210, 65), (cx + 8, cy + dy_b, 18, 6), border_radius=2)
      pygame.draw.polygon(pantalla, (240, 245, 225), ((cx - 14, cy - 24), (cx - 4, cy - 24), (cx - 9, cy - 36)))

    elif self.tipo == "guisante_catapulta":
      pygame.draw.rect(pantalla, (115, 74, 38), (cx - 22, cy + 10, 44, 14), border_radius=4)
      pygame.draw.circle(pantalla, (75, 195, 70), (cx - 6, cy - 8), 16)
      pygame.draw.rect(pantalla, (75, 195, 70), (cx + 4, cy - 13, 14, 10), border_radius=3)
      pygame.draw.circle(pantalla, (125, 78, 42), (cx + 12, cy - 20), 10)
      pygame.draw.circle(pantalla, (75, 45, 22), (cx + 12, cy - 20), 10, 2)

    elif self.tipo in ("lanzaguisantes", "repetidora", "guisante_cereza"):
      pygame.draw.rect(pantalla, (40, 150, 40), (cx - 4, cy, 8, 25))
      if self.tipo == "guisante_cereza":
        color_cabeza = (215, 42, 42)
      elif self.tipo == "lanzaguisantes":
        color_cabeza = (55, 195, 55)
      else:
        color_cabeza = (30, 145, 45)
      pygame.draw.circle(pantalla, color_cabeza, (cx, cy - 8), 18)
      pygame.draw.rect(
          pantalla, color_cabeza, (cx + 8, cy - 15, 18, 13), border_radius=4
      )
      pygame.draw.circle(pantalla, (20, 60, 20), (cx + 25, cy - 8), 5)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx + 4, cy - 12), 4)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx + 5, cy - 12), 2)
      if self.tipo == "repetidora":
        hoja1 = ((cx - 16, cy - 16), (cx - 26, cy - 22), (cx - 20, cy - 8))
        hoja2 = ((cx - 16, cy - 6), (cx - 26, cy - 4), (cx - 18, cy + 4))
        pygame.draw.polygon(pantalla, (30, 120, 30), hoja1)
        pygame.draw.polygon(pantalla, (30, 120, 30), hoja2)
      elif self.tipo == "guisante_cereza":
        pygame.draw.line(pantalla, (50, 165, 45), (cx - 6, cy - 24), (cx - 14, cy - 34), 3)
        pygame.draw.circle(pantalla, (235, 35, 45), (cx - 16, cy - 28), 7)

    elif self.tipo == "patata":
      color_patata = (190, 140, 78) if self.vida > 240 else (145, 100, 48)
      pygame.draw.ellipse(pantalla, color_patata, (cx - 20, cy - 25, 40, 50))
      pygame.draw.ellipse(pantalla, (110, 75, 35), (cx - 20, cy - 25, 40, 50), 3)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx - 7, cy - 8), 5)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx + 7, cy - 8), 5)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx - 6, cy - 8), 2)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx + 8, cy - 8), 2)

    elif self.tipo == "patata_blindada":
      pygame.draw.ellipse(pantalla, (150, 160, 175), (cx - 23, cy - 27, 46, 54))
      pygame.draw.ellipse(pantalla, (75, 85, 100), (cx - 23, cy - 27, 46, 54), 4)
      pygame.draw.rect(
          pantalla, (195, 205, 220), (cx - 16, cy - 18, 32, 12), border_radius=3
      )
      pygame.draw.circle(pantalla, (255, 230, 90), (cx - 7, cy + 2), 4)
      pygame.draw.circle(pantalla, (255, 230, 90), (cx + 7, cy + 2), 4)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx - 6, cy + 2), 2)
      pygame.draw.circle(pantalla, (0, 0, 0), (cx + 8, cy + 2), 2)

    elif self.tipo in ("ajo", "ajo_real"):
      ajo_pts = ((cx - 19, cy + 17), (cx + 19, cy + 17), (cx, cy - 27))
      color_ajo = (248, 244, 226) if self.tipo == "ajo_real" else (238, 232, 212)
      pygame.draw.polygon(pantalla, color_ajo, ajo_pts)
      pygame.draw.polygon(pantalla, (150, 140, 120), ajo_pts, 3)
      pygame.draw.line(
          pantalla, (185, 175, 155), (cx - 6, cy - 8), (cx - 8, cy + 14), 2
      )
      pygame.draw.line(
          pantalla, (185, 175, 155), (cx + 6, cy - 8), (cx + 8, cy + 14), 2
      )
      pygame.draw.circle(pantalla, (70, 50, 40), (cx - 5, cy - 2), 3)
      pygame.draw.circle(pantalla, (70, 50, 40), (cx + 5, cy - 2), 3)
      if self.tipo == "ajo_real":
        pygame.draw.circle(pantalla, (215, 245, 195), (cx + 16, cy + 4), 6)
        pygame.draw.circle(pantalla, (115, 165, 95), (cx + 16, cy + 4), 6, 2)

    elif self.tipo == "cerezas":
      escala = int(self.timer * 10)
      pygame.draw.line(
          pantalla, (50, 150, 40), (cx - 10, cy + 5), (cx, cy - 18), 3
      )
      pygame.draw.line(
          pantalla, (50, 150, 40), (cx + 12, cy + 7), (cx, cy - 18), 3
      )
      pygame.draw.circle(
          pantalla, (215, 25, 35), (cx - 10, cy + 8), 11 + escala
      )
      pygame.draw.circle(
          pantalla, (215, 25, 35), (cx + 12, cy + 10), 11 + escala
      )
      pygame.draw.circle(pantalla, (255, 255, 255), (cx - 12, cy + 5), 3)
      pygame.draw.circle(pantalla, (255, 255, 255), (cx + 10, cy + 7), 3)

    elif self.tipo in ("pina", "pina_real"):
      corona1 = ((cx - 14, cy - 16), (cx - 18, cy - 32), (cx - 4, cy - 20))
      corona2 = ((cx - 6, cy - 18), (cx, cy - 36), (cx + 6, cy - 18))
      corona3 = ((cx + 4, cy - 20), (cx + 18, cy - 32), (cx + 14, cy - 16))
      pygame.draw.polygon(pantalla, (35, 155, 50), corona1)
      pygame.draw.polygon(pantalla, (45, 175, 60), corona2)
      pygame.draw.polygon(pantalla, (35, 155, 50), corona3)
      color_cuerpo = (255, 195, 35) if self.tipo == "pina_real" else (235, 180, 30)
      pygame.draw.ellipse(pantalla, color_cuerpo, (cx - 18, cy - 18, 36, 44))
      pygame.draw.ellipse(pantalla, (170, 120, 15), (cx - 18, cy - 18, 36, 44), 2)
      pygame.draw.line(
          pantalla, (170, 120, 15), (cx - 10, cy - 8), (cx + 10, cy + 12), 2
      )
      pygame.draw.line(
          pantalla, (170, 120, 15), (cx + 10, cy - 8), (cx - 10, cy + 12), 2
      )
      if self.tipo == "pina_real":
        corona_oro = (
            (cx - 12, cy - 31),
            (cx - 8, cy - 42),
            (cx, cy - 34),
            (cx + 8, cy - 42),
            (cx + 12, cy - 31),
        )
        pygame.draw.polygon(pantalla, (255, 235, 70), corona_oro)
        pygame.draw.circle(pantalla, (220, 50, 40), (cx + 15, cy + 3), 6)

    elif self.tipo in ("coco", "coco_doble"):
      color_base = (150, 95, 42) if self.tipo == "coco_doble" else (110, 72, 38)
      pygame.draw.rect(
          pantalla, color_base, (cx - 22, cy + 10, 44, 14), border_radius=4
      )
      pygame.draw.line(
          pantalla, (140, 92, 48), (cx - 16, cy + 10), (cx + 10, cy - 16), 6
      )
      pygame.draw.circle(pantalla, (125, 78, 42), (cx + 12, cy - 18), 11)
      pygame.draw.circle(pantalla, (75, 45, 22), (cx + 12, cy - 18), 11, 2)
      if self.tipo == "coco_doble":
        pygame.draw.circle(pantalla, (105, 62, 32), (cx - 6, cy - 14), 10)
        pygame.draw.rect(
            pantalla, (235, 195, 60), (cx - 20, cy + 13, 40, 4), border_radius=2
        )

    elif self.tipo == "zarzamora":
      pygame.draw.ellipse(pantalla, (32, 95, 38), (cx - 26, cy - 12, 52, 34))
      pygame.draw.arc(
          pantalla, (55, 130, 50), (cx - 25, cy - 18, 50, 36), 0, math.pi, 4
      )
      for dx, dy in ((-20, -6), (0, -16), (20, -6), (-14, 10), (14, 10)):
        pygame.draw.polygon(
            pantalla,
            (215, 235, 195),
            (
                (cx + dx - 3, cy + dy),
                (cx + dx + 3, cy + dy),
                (cx + dx, cy + dy - 8),
            ),
        )
      for mx_b, my_b in ((-11, 0), (0, -5), (12, 2), (-5, 10), (8, 11)):
        pygame.draw.circle(pantalla, (75, 20, 105), (cx + mx_b, cy + my_b), 6)
        pygame.draw.circle(
            pantalla, (145, 55, 190), (cx + mx_b - 2, cy + my_b - 2), 2
        )

    if self.congelado_timer > 0:
      hielo_p = pygame.Surface((56, 62), pygame.SRCALPHA)
      pygame.draw.rect(hielo_p, (120, 220, 255, 130), (0, 0, 56, 62), border_radius=10)
      pygame.draw.rect(hielo_p, (220, 250, 255, 210), (0, 0, 56, 62), 3, border_radius=10)
      pantalla.blit(hielo_p, (self.x - 28, cy - 31))

    if self.vida < self.vida_max and self.tipo not in ("cerezas", "seta_congelada"):
      ancho_b = int((self.vida / self.vida_max) * 42)
      pygame.draw.rect(pantalla, (60, 20, 20), (self.x - 21, cy + 27, 42, 5))
      pygame.draw.rect(pantalla, (80, 230, 80), (self.x - 21, cy + 27, ancho_b, 5))

  def dibujar_enredadera_frontal(self):
    if self.tipo == "zarzamora" and self.presa is not None:
      cx, cy = int(self.x + 4), int(self.y)
      pulso = int(math.sin(self.timer * 14.0) * 2)
      pygame.draw.arc(
          pantalla,
          (60, 135, 50),
          (cx - 22, cy - 18 + pulso, 44, 34),
          math.pi,
          math.pi * 2,
          5,
      )
      pygame.draw.line(
          pantalla, (85, 30, 115), (cx - 18, cy - 4), (cx + 18, cy + 6), 4
      )
      pygame.draw.line(
          pantalla, (85, 30, 115), (cx - 16, cy + 10), (cx + 16, cy - 6), 4
      )


class Zombi:

  def __init__(self, tipo, fila, x_inicial=None):
    self.tipo = tipo
    self.fila = fila
    self.x = float(ANCHO + 35) if x_inicial is None else float(x_inicial)
    self.y = float(MARGEN_SUP + fila * TAM_CELDA + TAM_CELDA // 2)
    self.tiene_pertiga = tipo == "atletico"
    self.saltando = 0.0
    self.cooldown_ajo = 0.0
    self.flash_dano = 0.0
    self.congelado_timer = 0.0
    self.paso = random.uniform(0.0, 6.28)
    self.timer_habilidad = random.uniform(1.0, 2.2)
    self.tumbas_puestas = 0
    self.atrapado_por = None
    self.tiene_periodico = tipo == "periodico"
    self.vida_periodico = 140.0 if tipo == "periodico" else 0.0
    self.enfadado = False
    self.huyendo = False
    self.planta_robada = None
    self.timer_regreso_ladron = 0.0
    self.gorro_fiesta = False
    self.teletransportado = False
    self.invoco_bailarines = False
    self.esquives_restantes = 1 if tipo == "angel_volador" else 0
    self.vuelo_arcangel_usado = False

    if tipo == "normal":
      self.vida = 100
      self.vida_max = 100
      self.vel = 21.0
      self.dano_mordisco = 35.0
    elif tipo == "cono":
      self.vida = 240
      self.vida_max = 240
      self.vel = 21.0
      self.dano_mordisco = 35.0
    elif tipo == "periodico":
      self.vida = 210
      self.vida_max = 210
      self.vel = 19.0
      self.dano_mordisco = 35.0
    elif tipo == "cajamusica":
      self.vida = 260
      self.vida_max = 260
      self.vel = 32.0
      self.dano_mordisco = 40.0
    elif tipo == "bailarin":
      self.vida = 340
      self.vida_max = 340
      self.vel = 24.0
      self.dano_mordisco = 42.0
    elif tipo == "soldado":
      self.vida = 240
      self.vida_max = 240
      self.vel = 20.0
      self.dano_mordisco = 35.0
    elif tipo == "asaltador":
      self.vida = 300
      self.vida_max = 300
      self.vel = 21.0
      self.dano_mordisco = 40.0
    elif tipo == "tumbarocas":
      self.vida = 380
      self.vida_max = 380
      self.vel = 18.0
      self.dano_mordisco = 45.0
    elif tipo == "cubo":
      self.vida = 460
      self.vida_max = 460
      self.vel = 19.0
      self.dano_mordisco = 35.0
    elif tipo == "atletico":
      self.vida = 165
      self.vida_max = 165
      self.vel = 45.0
      self.dano_mordisco = 35.0
    elif tipo == "ladron":
      self.vida = 220
      self.vida_max = 220
      self.vel = 45.0
      self.dano_mordisco = 35.0
    elif tipo == "rugby":
      self.vida = 340
      self.vida_max = 340
      self.vel = 36.0
      self.dano_mordisco = 52.0
    elif tipo == "tanque":
      self.vida = 1100
      self.vida_max = 1100
      self.vel = 12.0
      self.dano_mordisco = 70.0
    elif tipo == "tanque_espada":
      self.vida = 1350
      self.vida_max = 1350
      self.vel = 25.0
      self.dano_mordisco = 135.0
    elif tipo == "cubo_tanque":
      self.vida = 1550
      self.vida_max = 1550
      self.vel = 11.0
      self.dano_mordisco = 75.0
    elif tipo == "zombistein":
      self.vida = 3200
      self.vida_max = 3200
      self.vel = 10.5
      self.dano_mordisco = 260.0
    elif tipo == "yeti":
      self.vida = 1100
      self.vida_max = 1100
      self.vel = 15.0
      self.dano_mordisco = 55.0
    elif tipo == "demonio":
      self.vida = 360
      self.vida_max = 360
      self.vel = 20.0
      self.dano_mordisco = 45.0
    elif tipo == "diablo":
      self.vida = 290
      self.vida_max = 290
      self.vel = 25.0
      self.dano_mordisco = 40.0
    elif tipo == "reydemonio":
      self.vida = 3200
      self.vida_max = 3200
      self.vel = 11.5
      self.dano_mordisco = 240.0
    elif tipo == "angel_disparo":
      self.vida = 480
      self.vida_max = 480
      self.vel = 22.0
      self.dano_mordisco = 55.0
    elif tipo == "angel_cura":
      self.vida = 450
      self.vida_max = 450
      self.vel = 20.0
      self.dano_mordisco = 45.0
    elif tipo == "angel_volador":
      self.vida = 420
      self.vida_max = 420
      self.vel = 28.0
      self.dano_mordisco = 55.0
    elif tipo == "arcangel":
      self.vida = 4200
      self.vida_max = 4200
      self.vel = 13.0
      self.dano_mordisco = 290.0

  def recibir_dano(self, cantidad, particulas=None, textos=None):
    if self.tipo == "angel_volador" and self.esquives_restantes > 0:
      self.esquives_restantes -= 1
      self.x = max(MARGEN_IZQ + 40, self.x - TAM_CELDA)
      audio.reproducir_teletransporte()
      if textos is not None:
        textos.append(
            TextoFlotante(self.x - 20, self.y - 40, f"¡ESQUIVA! ({self.esquives_restantes})", (160, 235, 255))
        )
      if particulas is not None:
        for _ in range(14):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(40, 120)
          particulas.append(
              Particula(
                  self.x,
                  self.y,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 20,
                  (190, 240, 255),
                  radio=4,
                  vida=0.4,
                  gravedad=40.0,
              )
          )
      return False

    self.flash_dano = 0.09
    if self.tiene_periodico:
      self.vida_periodico -= cantidad
      if self.vida_periodico <= 0:
        sobrante = abs(self.vida_periodico)
        self.tiene_periodico = False
        self.enfadado = True
        self.vel = 46.0
        self.dano_mordisco = 78.0
        self.vida -= sobrante
        audio.reproducir_enfado()
        if textos is not None:
          textos.append(
              TextoFlotante(self.x - 16, self.y - 38, "¡ENFADADO!", (255, 70, 70))
          )
        if particulas is not None:
          for _ in range(14):
            ang = random.uniform(0, math.pi * 2)
            vel = random.uniform(40, 125)
            particulas.append(
                Particula(
                    self.x - 12,
                    self.y,
                    math.cos(ang) * vel,
                    math.sin(ang) * vel - 20,
                    (240, 240, 235),
                    radio=4,
                    vida=0.45,
                    gravedad=160.0,
                )
            )
    else:
      self.vida -= cantidad
      if (
          self.tipo == "arcangel"
          and not self.vuelo_arcangel_usado
          and 0 < self.vida <= self.vida_max * 0.70
      ):
        self.vuelo_arcangel_usado = True
        self.x = max(MARGEN_IZQ + 50, self.x - TAM_CELDA * 2)
        audio.reproducir_teletransporte()
        if textos is not None:
          textos.append(
              TextoFlotante(self.x - 28, self.y - 54, "¡VUELO CELESTIAL!", (255, 235, 115))
          )
        if particulas is not None:
          for _ in range(26):
            ang = random.uniform(0, math.pi * 2)
            vel = random.uniform(55, 175)
            particulas.append(
                Particula(
                    self.x,
                    self.y,
                    math.cos(ang) * vel,
                    math.sin(ang) * vel - 25,
                    (255, 240, 145),
                    radio=5,
                    vida=0.55,
                    gravedad=30.0,
                )
            )
      if self.tipo == "diablo" and not self.teletransportado and self.vida > 0:
        self.teletransportado = True
        audio.reproducir_teletransporte()
        if particulas is not None:
          for _ in range(18):
            ang = random.uniform(0, math.pi * 2)
            vel = random.uniform(45, 140)
            particulas.append(
                Particula(
                    self.x,
                    self.y,
                    math.cos(ang) * vel,
                    math.sin(ang) * vel,
                    (210, 75, 245),
                    radio=4,
                    vida=0.45,
                    gravedad=60.0,
                )
            )
        nueva_fila = random.randint(0, FILAS - 1)
        nueva_col = random.randint(2, COLS - 1)
        self.fila = nueva_fila
        self.y = float(MARGEN_SUP + nueva_fila * TAM_CELDA + TAM_CELDA // 2)
        self.x = float(MARGEN_IZQ + nueva_col * TAM_CELDA + TAM_CELDA // 2)
        if textos is not None:
          textos.append(
              TextoFlotante(self.x - 24, self.y - 38, "¡TELETRANSPORTE!", (235, 130, 255))
          )
        if particulas is not None:
          for _ in range(18):
            ang = random.uniform(0, math.pi * 2)
            vel = random.uniform(45, 140)
            particulas.append(
                Particula(
                    self.x,
                    self.y,
                    math.cos(ang) * vel,
                    math.sin(ang) * vel,
                    (255, 110, 210),
                    radio=4,
                    vida=0.45,
                    gravedad=60.0,
                )
            )
    return True

  def cambiar_fila_aleatoria(self):
    candidatas = []
    if self.fila > 0:
      candidatas.append(self.fila - 1)
    if self.fila < FILAS - 1:
      candidatas.append(self.fila + 1)
    if not candidatas:
      return
    nueva_fila = random.choice(candidatas)
    self.fila = nueva_fila
    self.y = float(MARGEN_SUP + nueva_fila * TAM_CELDA + TAM_CELDA // 2)

  def _desviar_por_ajo(self, planta_ajo):
    self.cambiar_fila_aleatoria()
    self.x += 22.0
    self.cooldown_ajo = 1.2
    planta_ajo.vida -= 45.0

  def actualizar(self, dt, plantas, proyectiles, tumbas, zombis, particulas, textos):
    if self.flash_dano > 0:
      self.flash_dano = max(0.0, self.flash_dano - dt)
    if self.cooldown_ajo > 0:
      self.cooldown_ajo -= dt

    if self.congelado_timer > 0:
      self.congelado_timer = max(0.0, self.congelado_timer - dt)
      return

    self.paso += dt * (self.vel * 0.25)

    if self.tipo == "bailarin" and not self.invoco_bailarines and self.x <= ANCHO - 85:
      self.invoco_bailarines = True
      textos.append(
          TextoFlotante(self.x - 24, self.y - 42, "¡BAILE DE APOYO!", (255, 135, 225))
      )
      posiciones_apoyo = [
          (self.fila, self.x - 54),
          (self.fila, self.x + 54),
          (max(0, self.fila - 1), self.x),
          (min(FILAS - 1, self.fila + 1), self.x),
      ]
      for f_ap, x_ap in posiciones_apoyo:
        apoyo = Zombi("normal", f_ap, x_inicial=x_ap)
        apoyo.vel = 24.0
        zombis.append(apoyo)
        for _ in range(10):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(30, 95)
          particulas.append(
              Particula(
                  x_ap,
                  MARGEN_SUP + f_ap * TAM_CELDA + TAM_CELDA // 2,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 20,
                  (255, 130, 220),
                  radio=4,
                  vida=0.45,
                  gravedad=100.0,
              )
          )

    if self.tipo == "angel_cura":
      self.timer_habilidad -= dt
      if self.timer_habilidad <= 0:
        self.timer_habilidad = 2.6
        curados = 0
        for aliado in zombis:
          if aliado is not self and abs(aliado.fila - self.fila) <= 1 and abs(aliado.x - self.x) <= 150:
            if aliado.vida < aliado.vida_max:
              aliado.vida = min(aliado.vida_max, aliado.vida + 140)
              curados += 1
              textos.append(
                  TextoFlotante(aliado.x - 10, aliado.y - 30, "+140", (120, 255, 165))
              )
        if curados > 0:
          audio.reproducir_curar()
          for _ in range(14):
            ang = random.uniform(0, math.pi * 2)
            vel = random.uniform(35, 110)
            particulas.append(
                Particula(
                    self.x,
                    self.y,
                    math.cos(ang) * vel,
                    math.sin(ang) * vel - 25,
                    (120, 255, 175),
                    radio=4,
                    vida=0.45,
                    gravedad=40.0,
                )
            )

    if self.tipo == "ladron":
      if self.timer_regreso_ladron > 0:
        self.timer_regreso_ladron -= dt
        if self.timer_regreso_ladron <= 0:
          self.huyendo = False
          self.planta_robada = None
          self.fila = random.randint(0, FILAS - 1)
          self.y = float(MARGEN_SUP + self.fila * TAM_CELDA + TAM_CELDA // 2)
          self.x = float(ANCHO + 30)
          textos.append(
              TextoFlotante(ANCHO - 140, self.y - 25, "¡VUELVE EL LADRÓN!", (255, 190, 80))
          )
        return

      if self.huyendo:
        self.x += (self.vel * 1.15) * dt
        if self.x > ANCHO + 55:
          self.timer_regreso_ladron = random.uniform(7.5, 10.5)
        return

    if self.atrapado_por is not None:
      if self.atrapado_por not in plantas or self.atrapado_por.vida <= 0:
        self.atrapado_por = None
      else:
        self.atrapado_por.vida -= 14.0 * dt
        return

    if self.saltando > 0:
      self.saltando -= dt
      self.x -= 95 * dt
      return

    if self.tipo == "tumbarocas" and self.tumbas_puestas < 2:
      ultima_col = COLS - 1
      x_ultima = MARGEN_IZQ + ultima_col * TAM_CELDA + TAM_CELDA // 2
      if abs(self.x - x_ultima) < 28:
        ya_hay_tumba = any(
            t.fila == self.fila and t.col == ultima_col for t in tumbas
        )
        if not ya_hay_tumba:
          tumbas.append(Tumba(self.fila, ultima_col))
          self.tumbas_puestas += 1
          for _ in range(14):
            ang = random.uniform(0, math.pi * 2)
            vel = random.uniform(35, 110)
            particulas.append(
                Particula(
                    x_ultima,
                    self.y + 10,
                    math.cos(ang) * vel,
                    math.sin(ang) * vel - 25,
                    (125, 125, 130),
                    radio=4,
                    vida=0.45,
                    gravedad=180.0,
                )
            )

    if self.tipo in ("demonio", "reydemonio", "angel_disparo", "arcangel"):
      es_angel = self.tipo in ("angel_disparo", "arcangel")
      es_jefe = self.tipo in ("reydemonio", "arcangel")
      rango_fuego = TAM_CELDA * (6.4 if es_jefe else 4.8)
      objetivos_fuego = [
          p
          for p in plantas
          if p.tipo not in ("cerezas", "seta_congelada")
          and p.fila == self.fila
          and 36 < (self.x - p.x) <= rango_fuego
      ]
      if objetivos_fuego:
        self.timer_habilidad -= dt
        if self.timer_habilidad <= 0:
          self.timer_habilidad = 1.55 if es_jefe else 2.05
          tipo_proj = "rayo_angel" if es_angel else "bola_fuego"
          proyectiles.append(
              Proyectil(self.fila, self.x - 22, self.y - 8, tipo_proj)
          )
          audio.reproducir_fuego()
        if not es_jefe:
          return

    if self.tipo in ("soldado", "asaltador"):
      rango_px = TAM_CELDA * (5.2 if self.tipo == "asaltador" else 3.15)
      objetivos_en_rango = [
          p
          for p in plantas
          if p.tipo not in ("cerezas", "seta_congelada")
          and p.fila == self.fila
          and 36 < (self.x - p.x) <= rango_px
      ]
      if objetivos_en_rango:
        self.timer_habilidad -= dt
        if self.timer_habilidad <= 0:
          self.timer_habilidad = 1.75 if self.tipo == "asaltador" else 1.95
          tipo_bala = (
              "bala_asaltador" if self.tipo == "asaltador" else "bala_zombi"
          )
          proyectiles.append(
              Proyectil(self.fila, self.x - 20, self.y - 8, tipo_bala)
          )
          audio.reproducir_disparo_zombi()
        return

    planta_objetivo = None
    for p in plantas:
      if (
          p.tipo not in ("cerezas", "seta_congelada")
          and p.fila == self.fila
          and abs(p.x - self.x) < 36
          and p.x < self.x + 15
      ):
        planta_objetivo = p
        break

    if planta_objetivo:
      if self.tipo == "ladron" and not self.huyendo:
        self.planta_robada = planta_objetivo.tipo
        self.huyendo = True
        if planta_objetivo.presa is not None:
          planta_objetivo.presa.atrapado_por = None
        plantas.remove(planta_objetivo)
        textos.append(
            TextoFlotante(self.x - 18, self.y - 34, "¡PLANTA ROBADA!", (255, 120, 90))
        )
        for _ in range(12):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(35, 100)
          particulas.append(
              Particula(
                  self.x,
                  self.y,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 20,
                  (255, 210, 90),
                  radio=4,
                  vida=0.4,
                  gravedad=140.0,
              )
          )
      elif self.tiene_pertiga:
        self.tiene_pertiga = False
        self.saltando = 0.65
        self.vel = 22.0
      elif (
          planta_objetivo.tipo in ("ajo", "ajo_real")
          and self.cooldown_ajo <= 0
      ):
        self._desviar_por_ajo(planta_objetivo)
      else:
        planta_objetivo.vida -= self.dano_mordisco * dt
        if self.tipo == "yeti":
          planta_objetivo.congelado_timer = 3.5
    else:
      self.x -= self.vel * dt

  def _dibujar_gorro_fiesta(self, cx, top_y):
    if self.gorro_fiesta:
      pts = ((cx - 10, top_y), (cx + 10, top_y), (cx, top_y - 22))
      pygame.draw.polygon(pantalla, (255, 65, 175), pts)
      pygame.draw.polygon(pantalla, (255, 235, 85), pts, 2)
      pygame.draw.circle(pantalla, (95, 235, 255), (cx, top_y - 23), 4)

  def _aplicar_tinte_congelado(self, cx, cy, radio=24):
    if self.congelado_timer > 0:
      surf = pygame.Surface((radio * 2 + 6, radio * 2 + 6), pygame.SRCALPHA)
      pygame.draw.circle(
          surf, (110, 215, 255, 115), (radio + 3, radio + 3), radio
      )
      pygame.draw.circle(
          surf, (220, 250, 255, 180), (radio + 3, radio + 3), radio, 2
      )
      pantalla.blit(surf, (cx - radio - 3, cy - radio - 3))

  def dibujar(self):
    if self.tipo == "ladron" and self.timer_regreso_ladron > 0:
      return

    cx = int(self.x)
    balanceo = (
        int(math.sin(self.paso) * 2)
        if (self.atrapado_por is None and self.congelado_timer <= 0)
        else 0
    )
    salto_y = -26 if self.saltando > 0 else 0
    cy = int(self.y) + salto_y + balanceo

    if self.tipo == "cajamusica":
      pygame.draw.ellipse(pantalla, (25, 45, 32), (cx - 17, int(self.y) + 22, 34, 11))
      col_camisa = (255, 255, 255) if self.flash_dano > 0 else (225, 228, 235)
      pygame.draw.rect(pantalla, col_camisa, (cx - 13, cy - 5, 26, 32), border_radius=5)
      pygame.draw.line(pantalla, (45, 50, 62), (cx - 8, cy - 5), (cx + 8, cy + 12), 4)
      pygame.draw.line(pantalla, (45, 50, 62), (cx + 8, cy - 5), (cx - 8, cy + 12), 4)
      pygame.draw.circle(pantalla, (122, 166, 112), (cx, cy - 17), 14)
      pygame.draw.circle(pantalla, (255, 70, 70), (cx - 5, cy - 18), 3)
      pygame.draw.circle(pantalla, (255, 70, 70), (cx + 3, cy - 18), 3)
      pygame.draw.rect(pantalla, (215, 45, 45), (cx - 25, cy - 4, 17, 17), border_radius=3)
      pygame.draw.rect(pantalla, (255, 215, 75), (cx - 25, cy - 4, 17, 17), 2, border_radius=3)
      manivela = int(math.sin(self.paso * 3.0) * 4)
      pygame.draw.line(pantalla, (240, 240, 245), (cx - 17, cy - 4), (cx - 17 + manivela, cy - 12), 2)
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    if self.tipo == "bailarin":
      pygame.draw.ellipse(pantalla, (30, 35, 65), (cx - 18, int(self.y) + 22, 36, 11))
      col_traje = (255, 220, 245) if self.flash_dano > 0 else (235, 235, 245)
      pygame.draw.rect(pantalla, col_traje, (cx - 14, cy - 5, 28, 32), border_radius=5)
      pygame.draw.polygon(pantalla, (255, 85, 185), ((cx - 12, cy - 5), (cx, cy + 8), (cx + 12, cy - 5)))
      pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 16), 14)
      pygame.draw.circle(pantalla, (75, 45, 25), (cx, cy - 24), 16)
      pygame.draw.rect(pantalla, (255, 105, 195), (cx - 12, cy - 19, 24, 6), border_radius=2)
      self._aplicar_tinte_congelado(cx, cy, 25)
      return

    if self.tipo == "tanque_espada":
      pygame.draw.ellipse(pantalla, (28, 45, 28), (cx - 26, int(self.y) + 22, 52, 14))
      col_arm = (230, 95, 95) if self.flash_dano > 0 else (168, 34, 34)
      pygame.draw.rect(pantalla, col_arm, (cx - 22, cy - 16, 44, 44), border_radius=6)
      pygame.draw.rect(pantalla, (240, 195, 55), (cx - 22, cy - 16, 44, 44), 3, border_radius=6)
      pygame.draw.circle(pantalla, (215, 175, 45), (cx - 21, cy - 10), 10)
      pygame.draw.circle(pantalla, (215, 175, 45), (cx + 21, cy - 10), 10)
      pygame.draw.circle(pantalla, (105, 150, 95), (cx, cy - 26), 15)
      pygame.draw.rect(pantalla, (240, 200, 50), (cx - 15, cy - 33, 30, 6), border_radius=2)
      pygame.draw.circle(pantalla, (255, 235, 80), (cx - 5, cy - 26), 3)
      hoja_espada = ((cx - 20, cy + 4), (cx - 48, cy - 22), (cx - 15, cy - 5))
      pygame.draw.polygon(pantalla, (225, 238, 248), hoja_espada)
      pygame.draw.polygon(pantalla, (120, 135, 155), hoja_espada, 2)
      pygame.draw.line(pantalla, (245, 200, 55), (cx - 23, cy - 6), (cx - 13, cy + 6), 4)
      ancho_t = int((self.vida / self.vida_max) * 52)
      pygame.draw.rect(pantalla, (50, 15, 15), (cx - 26, cy - 52, 52, 6))
      pygame.draw.rect(pantalla, (255, 90, 50), (cx - 26, cy - 52, ancho_t, 6))
      self._aplicar_tinte_congelado(cx, cy - 8, 30)
      return

    if self.tipo in ("angel_disparo", "angel_cura", "angel_volador"):
      vuelo_y = -12 if self.tipo == "angel_volador" else 0
      cy_a = cy + vuelo_y
      pygame.draw.ellipse(pantalla, (45, 55, 75), (cx - 18, int(self.y) + 22, 36, 11))
      ala_izq = ((cx + 4, cy_a - 6), (cx + 28, cy_a - 24), (cx + 20, cy_a + 10))
      ala_der = ((cx + 2, cy_a - 2), (cx + 22, cy_a - 14), (cx + 15, cy_a + 14))
      pygame.draw.polygon(pantalla, (245, 250, 255), ala_izq)
      pygame.draw.polygon(pantalla, (205, 225, 248), ala_der)
      if self.tipo == "angel_disparo":
        col_tunica = (255, 255, 255) if self.flash_dano > 0 else (232, 240, 255)
        col_halo = (255, 225, 75)
      elif self.tipo == "angel_cura":
        col_tunica = (180, 255, 210) if self.flash_dano > 0 else (95, 205, 145)
        col_halo = (125, 255, 175)
      else:
        col_tunica = (190, 235, 255) if self.flash_dano > 0 else (110, 185, 245)
        col_halo = (135, 235, 255)
      pygame.draw.rect(pantalla, col_tunica, (cx - 14, cy_a - 6, 28, 33), border_radius=6)
      pygame.draw.circle(pantalla, (135, 180, 135), (cx, cy_a - 17), 14)
      pygame.draw.ellipse(pantalla, col_halo, (cx - 12, cy_a - 37, 24, 6), 3)
      if self.tipo == "angel_volador" and self.esquives_restantes > 0:
        for i in range(self.esquives_restantes):
          pygame.draw.circle(pantalla, (145, 240, 255), (cx - 10 + i * 10, cy_a - 44), 3)
      self._aplicar_tinte_congelado(cx, cy_a, 24)
      return

    if self.tipo == "arcangel":
      pygame.draw.ellipse(pantalla, (55, 50, 35), (cx - 34, int(self.y) + 24, 68, 16))
      ala_g1 = ((cx + 12, cy - 18), (cx + 52, cy - 48), (cx + 34, cy + 16))
      ala_g2 = ((cx + 8, cy - 10), (cx + 42, cy - 30), (cx + 26, cy + 20))
      pygame.draw.polygon(pantalla, (255, 250, 225), ala_g1)
      pygame.draw.polygon(pantalla, (245, 220, 145), ala_g2)
      col_arc = (255, 255, 240) if self.flash_dano > 0 else (238, 220, 155)
      pygame.draw.rect(pantalla, col_arc, (cx - 28, cy - 22, 56, 52), border_radius=9)
      pygame.draw.rect(pantalla, (255, 245, 210), (cx - 24, cy - 34, 48, 22), border_radius=6)
      pygame.draw.circle(pantalla, (145, 185, 140), (cx - 4, cy - 42), 13)
      pygame.draw.ellipse(pantalla, (255, 220, 55), (cx - 18, cy - 62, 28, 7), 3)
      pygame.draw.circle(pantalla, (255, 245, 130), (cx - 34, cy - 6), 11)
      ancho_arc = int((self.vida / self.vida_max) * 64)
      pygame.draw.rect(pantalla, (50, 40, 15), (cx - 32, cy - 74, 64, 7))
      pygame.draw.rect(pantalla, (255, 225, 70), (cx - 32, cy - 74, ancho_arc, 7))
      self._aplicar_tinte_congelado(cx, cy - 10, 38)
      return

    if self.tipo == "yeti":
      pygame.draw.ellipse(
          pantalla, (28, 78, 28), (cx - 25, int(self.y) + 22, 50, 14)
      )
      color_pelaje = (245, 252, 255) if self.flash_dano > 0 else (210, 232, 248)
      pygame.draw.rect(
          pantalla, color_pelaje, (cx - 22, cy - 16, 44, 44), border_radius=8
      )
      pygame.draw.rect(
          pantalla, (130, 175, 210), (cx - 22, cy - 16, 44, 44), 3, border_radius=8
      )
      pygame.draw.circle(pantalla, (185, 215, 240), (cx, cy - 26), 15)
      pygame.draw.circle(pantalla, (65, 195, 255), (cx - 5, cy - 27), 3)
      pygame.draw.circle(pantalla, (65, 195, 255), (cx + 4, cy - 27), 3)
      ancho_y = int((self.vida / self.vida_max) * 50)
      pygame.draw.rect(pantalla, (25, 45, 65), (cx - 25, cy - 50, 50, 6))
      pygame.draw.rect(pantalla, (110, 225, 255), (cx - 25, cy - 50, ancho_y, 6))
      self._aplicar_tinte_congelado(cx, cy - 8, 30)
      return

    if self.tipo == "demonio":
      pygame.draw.ellipse(
          pantalla, (45, 15, 15), (cx - 17, int(self.y) + 22, 34, 11)
      )
      color_d = (235, 95, 75) if self.flash_dano > 0 else (155, 25, 25)
      pygame.draw.rect(
          pantalla, color_d, (cx - 14, cy - 6, 28, 33), border_radius=5
      )
      pygame.draw.circle(pantalla, (200, 38, 38), (cx, cy - 17), 14)
      pygame.draw.polygon(pantalla, (255, 210, 70), ((cx - 11, cy - 27), (cx - 5, cy - 27), (cx - 13, cy - 40)))
      pygame.draw.polygon(pantalla, (255, 210, 70), ((cx + 5, cy - 27), (cx + 11, cy - 27), (cx + 13, cy - 40)))
      pygame.draw.circle(pantalla, (255, 235, 80), (cx - 5, cy - 18), 3)
      pygame.draw.circle(pantalla, (255, 130, 35), (cx - 18, cy + 2), 6)
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    if self.tipo == "diablo":
      pygame.draw.ellipse(
          pantalla, (40, 15, 48), (cx - 17, int(self.y) + 22, 34, 11)
      )
      color_db = (210, 115, 240) if self.flash_dano > 0 else (105, 22, 135)
      pygame.draw.rect(
          pantalla, color_db, (cx - 13, cy - 6, 26, 32), border_radius=5
      )
      pygame.draw.circle(pantalla, (165, 38, 175), (cx, cy - 17), 14)
      pygame.draw.polygon(pantalla, (255, 110, 215), ((cx - 10, cy - 27), (cx - 4, cy - 27), (cx - 11, cy - 39)))
      pygame.draw.polygon(pantalla, (255, 110, 215), ((cx + 4, cy - 27), (cx + 10, cy - 27), (cx + 11, cy - 39)))
      pygame.draw.circle(pantalla, (120, 255, 245), (cx - 5, cy - 18), 3)
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    if self.tipo == "reydemonio":
      pygame.draw.ellipse(
          pantalla, (45, 10, 10), (cx - 34, int(self.y) + 24, 68, 16)
      )
      color_rd = (240, 95, 85) if self.flash_dano > 0 else (130, 16, 20)
      pygame.draw.rect(
          pantalla, color_rd, (cx - 28, cy - 22, 56, 52), border_radius=9
      )
      pygame.draw.rect(
          pantalla, (180, 26, 30), (cx - 24, cy - 34, 48, 22), border_radius=6
      )
      pygame.draw.circle(pantalla, (195, 32, 36), (cx - 4, cy - 42), 13)
      corona = ((cx - 16, cy - 52), (cx - 11, cy - 66), (cx - 4, cy - 55), (cx + 3, cy - 66), (cx + 8, cy - 52))
      pygame.draw.polygon(pantalla, (255, 215, 45), corona)
      pygame.draw.circle(pantalla, (255, 240, 90), (cx - 9, cy - 43), 3)
      pygame.draw.circle(pantalla, (255, 120, 25), (cx - 34, cy - 6), 10)
      ancho_rd = int((self.vida / self.vida_max) * 64)
      pygame.draw.rect(pantalla, (45, 10, 10), (cx - 32, cy - 74, 64, 7))
      pygame.draw.rect(pantalla, (255, 85, 35), (cx - 32, cy - 74, ancho_rd, 7))
      self._aplicar_tinte_congelado(cx, cy - 10, 38)
      return

    if self.tipo == "zombistein":
      pygame.draw.ellipse(
          pantalla, (22, 68, 22), (cx - 34, int(self.y) + 24, 68, 16)
      )
      color_piel = (220, 245, 210) if self.flash_dano > 0 else (112, 152, 98)
      pygame.draw.rect(
          pantalla, (85, 62, 42), (cx - 28, cy - 22, 56, 52), border_radius=9
      )
      pygame.draw.rect(
          pantalla, color_piel, (cx - 24, cy - 34, 48, 22), border_radius=6
      )
      pygame.draw.circle(pantalla, color_piel, (cx - 4, cy - 42), 13)
      pygame.draw.circle(pantalla, (255, 65, 65), (cx - 9, cy - 43), 3)
      pygame.draw.circle(pantalla, (125, 168, 110), (cx + 18, cy - 34), 8)
      pygame.draw.line(
          pantalla, (120, 82, 44), (cx - 26, cy - 28), (cx - 38, cy + 24), 9
      )
      pygame.draw.circle(pantalla, (95, 62, 32), (cx - 38, cy + 24), 8)
      ancho_z = int((self.vida / self.vida_max) * 64)
      pygame.draw.rect(pantalla, (45, 10, 10), (cx - 32, cy - 64, 64, 7))
      pygame.draw.rect(pantalla, (255, 60, 210), (cx - 32, cy - 64, ancho_z, 7))
      self._aplicar_tinte_congelado(cx, cy - 10, 38)
      return

    if self.tipo in ("tanque", "cubo_tanque"):
      pygame.draw.ellipse(
          pantalla, (28, 78, 28), (cx - 25, int(self.y) + 22, 50, 14)
      )
      color_armadura = (120, 135, 150) if self.flash_dano > 0 else (55, 65, 75)
      pygame.draw.rect(
          pantalla, color_armadura, (cx - 22, cy - 16, 44, 44), border_radius=6
      )
      pygame.draw.rect(
          pantalla,
          (100, 115, 130),
          (cx - 22, cy - 16, 44, 44),
          3,
          border_radius=6,
      )
      pygame.draw.circle(pantalla, (80, 90, 105), (cx - 21, cy - 10), 10)
      pygame.draw.circle(pantalla, (80, 90, 105), (cx + 21, cy - 10), 10)
      pygame.draw.circle(pantalla, (100, 145, 95), (cx, cy - 26), 15)
      if self.tipo == "cubo_tanque":
        pygame.draw.rect(pantalla, (165, 175, 190), (cx - 15, cy - 46, 30, 22))
        pygame.draw.rect(
            pantalla, (95, 105, 120), (cx - 15, cy - 46, 30, 22), 2
        )
      else:
        pygame.draw.arc(
            pantalla, (70, 80, 90), (cx - 16, cy - 42, 32, 26), 0, math.pi, 7
        )
      pygame.draw.circle(pantalla, (255, 60, 60), (cx - 5, cy - 26), 3)
      ancho_t = int((self.vida / self.vida_max) * 50)
      color_barra = (
          (255, 165, 35) if self.tipo == "cubo_tanque" else (240, 70, 70)
      )
      pygame.draw.rect(pantalla, (50, 15, 15), (cx - 25, cy - 54, 50, 6))
      pygame.draw.rect(pantalla, color_barra, (cx - 25, cy - 54, ancho_t, 6))
      self._aplicar_tinte_congelado(cx, cy - 8, 30)
      return

    if self.tipo == "ladron":
      pygame.draw.ellipse(
          pantalla, (32, 88, 32), (cx - 17, int(self.y) + 22, 34, 11)
      )
      color_traje = (75, 80, 95) if self.flash_dano > 0 else (34, 38, 46)
      pygame.draw.rect(
          pantalla, color_traje, (cx - 13, cy - 5, 26, 32), border_radius=5
      )
      pygame.draw.circle(pantalla, (145, 105, 60), (cx + 16, cy + 4), 11)
      pygame.draw.circle(pantalla, (95, 65, 35), (cx + 16, cy + 4), 11, 2)
      if self.planta_robada:
        dibujar_icono_planta(self.planta_robada, cx + 16, cy - 8, escala=0.55)
      pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 16), 14)
      pygame.draw.rect(
          pantalla, (18, 20, 26), (cx - 13, cy - 21, 26, 7), border_radius=2
      )
      pygame.draw.circle(pantalla, (255, 225, 80), (cx - 5, cy - 18), 2.5)
      pygame.draw.circle(pantalla, (255, 225, 80), (cx + 4, cy - 18), 2.5)
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    if self.tipo == "rugby":
      pygame.draw.ellipse(
          pantalla, (32, 88, 32), (cx - 18, int(self.y) + 22, 36, 11)
      )
      color_cam = (90, 145, 235) if self.flash_dano > 0 else (30, 85, 175)
      pygame.draw.rect(
          pantalla, color_cam, (cx - 15, cy - 6, 30, 33), border_radius=5
      )
      pygame.draw.line(
          pantalla, (240, 240, 240), (cx - 14, cy + 4), (cx + 14, cy + 4), 3
      )
      pygame.draw.line(
          pantalla, (240, 240, 240), (cx - 14, cy + 13), (cx + 14, cy + 13), 3
      )
      pygame.draw.circle(pantalla, (115, 160, 108), (cx, cy - 17), 14)
      pygame.draw.arc(
          pantalla, (195, 55, 45), (cx - 15, cy - 32, 30, 24), 0, math.pi, 6
      )
      pygame.draw.ellipse(pantalla, (145, 78, 35), (cx - 24, cy + 2, 16, 10))
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    if self.tipo in ("soldado", "asaltador"):
      es_asaltador = self.tipo == "asaltador"
      pygame.draw.ellipse(
          pantalla, (32, 88, 32), (cx - 17, int(self.y) + 22, 34, 10)
      )
      if es_asaltador:
        color_unif = (95, 125, 165) if self.flash_dano > 0 else (42, 58, 78)
        color_casco = (32, 46, 64)
      else:
        color_unif = (110, 145, 95) if self.flash_dano > 0 else (62, 92, 54)
        color_casco = (48, 74, 42)
      pygame.draw.rect(
          pantalla, color_unif, (cx - 14, cy - 6, 28, 33), border_radius=4
      )
      pygame.draw.rect(
          pantalla,
          (35, 38, 45),
          (cx - 32 if es_asaltador else cx - 28, cy - 6, 30 if es_asaltador else 26, 7),
          border_radius=2,
      )
      pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 17), 14)
      pygame.draw.arc(
          pantalla, color_casco, (cx - 15, cy - 33, 30, 24), 0, math.pi, 8
      )
      if es_asaltador:
        pygame.draw.rect(pantalla, (80, 210, 255), (cx - 11, cy - 20, 13, 5))
      else:
        pygame.draw.circle(pantalla, (255, 80, 60), (cx - 5, cy - 18), 3)
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    if self.tipo == "tumbarocas":
      pygame.draw.ellipse(
          pantalla, (32, 88, 32), (cx - 18, int(self.y) + 22, 36, 11)
      )
      color_abrigo = (120, 105, 95) if self.flash_dano > 0 else (72, 62, 56)
      pygame.draw.rect(
          pantalla, color_abrigo, (cx - 15, cy - 6, 30, 33), border_radius=5
      )
      pygame.draw.circle(pantalla, (118, 162, 108), (cx, cy - 17), 14)
      if self.tumbas_puestas < 2:
        pygame.draw.rect(
            pantalla,
            (135, 140, 148),
            (cx + 6, cy - 26, 16, 28),
            border_top_left_radius=7,
            border_top_right_radius=7,
        )
      pygame.draw.circle(pantalla, (255, 225, 85), (cx - 5, cy - 18), 3)
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    if self.tipo == "periodico":
      pygame.draw.ellipse(
          pantalla, (32, 88, 32), (cx - 16, int(self.y) + 22, 32, 10)
      )
      color_bata = (145, 115, 85) if self.flash_dano > 0 else (105, 78, 52)
      pygame.draw.rect(
          pantalla, color_bata, (cx - 13, cy - 5, 26, 32), border_radius=4
      )
      color_cabeza = (165, 130, 130) if self.enfadado else (122, 166, 112)
      pygame.draw.circle(pantalla, color_cabeza, (cx, cy - 16), 14)
      pygame.draw.arc(
          pantalla, (220, 220, 225), (cx - 13, cy - 30, 26, 14), 0, math.pi, 4
      )
      color_ojo = (255, 45, 45) if self.enfadado else (255, 240, 130)
      pygame.draw.circle(pantalla, color_ojo, (cx - 5, cy - 17), 3)
      if self.tiene_periodico:
        pygame.draw.rect(
            pantalla, (242, 240, 232), (cx - 24, cy - 10, 18, 24), border_radius=2
        )
        pygame.draw.rect(
            pantalla, (120, 120, 115), (cx - 24, cy - 10, 18, 24), 2
        )
        pygame.draw.line(
            pantalla, (80, 80, 80), (cx - 21, cy - 4), (cx - 9, cy - 4), 2
        )
        pygame.draw.line(
            pantalla, (80, 80, 80), (cx - 21, cy + 2), (cx - 9, cy + 2), 2
        )
        pygame.draw.line(
            pantalla, (80, 80, 80), (cx - 21, cy + 8), (cx - 12, cy + 8), 2
        )
      self._aplicar_tinte_congelado(cx, cy, 24)
      return

    pygame.draw.ellipse(
        pantalla, (35, 95, 35), (cx - 16, int(self.y) + 22, 32, 10)
    )
    color_traje = (185, 45, 45) if self.tipo == "atletico" else (65, 75, 105)
    if self.flash_dano > 0:
      color_traje = (160, 175, 200)
    pygame.draw.rect(
        pantalla, color_traje, (cx - 13, cy - 5, 26, 32), border_radius=4
    )
    pygame.draw.line(
        pantalla, (200, 40, 40), (cx - 3, cy - 2), (cx - 3, cy + 12), 4
    )
    pygame.draw.circle(pantalla, (120, 165, 110), (cx, cy - 16), 14)
    pygame.draw.circle(pantalla, (255, 235, 90), (cx - 5, cy - 18), 3)

    if self.tipo == "cono" and self.vida > 100:
      cono_pts = ((cx - 13, cy - 26), (cx + 13, cy - 26), (cx, cy - 52))
      pygame.draw.polygon(pantalla, (240, 120, 20), cono_pts)
    elif self.tipo == "cubo" and self.vida > 100:
      pygame.draw.rect(pantalla, (160, 170, 185), (cx - 13, cy - 44, 26, 22))
      pygame.draw.rect(pantalla, (100, 110, 125), (cx - 13, cy - 44, 26, 22), 2)
    elif self.tipo == "atletico":
      pygame.draw.rect(pantalla, (220, 40, 40), (cx - 14, cy - 23, 28, 5))
      if self.tiene_pertiga:
        pygame.draw.line(
            pantalla, (220, 200, 150), (cx - 25, cy + 15), (cx + 25, cy - 25), 4
        )
    self._dibujar_gorro_fiesta(cx, cy - 28)
    self._aplicar_tinte_congelado(cx, cy, 24)


ALMANAQUE_ZOMBIS = [
    ("normal", "Zombi Normal", "100 PS · 21 px/s", "Zombi común sin armadura."),
    ("cono", "Zombi Caracono", "240 PS · 21 px/s", "El cono absorbe daño extra."),
    ("cubo", "Zombi Caracubo", "460 PS · 19 px/s", "Cubo metálico muy resistente."),
    ("atletico", "Zombi Atlético", "165 PS · 45 px/s", "Salta la primera planta con pértiga."),
    ("rugby", "Zombi de Rugby", "340 PS · 36 px/s", "Corre rápido y muerde con fuerza."),
    ("tanque", "Zombi Tanque", "1100 PS · 12 px/s", "Armadura pesada muy difícil de frenar."),
    ("tanque_espada", "Tanque Espadachín", "1350 PS · 25 px/s", "Noche 14+: Tanque mucho más veloz y letal."),
    ("cubo_tanque", "Cubo + Tanque", "1550 PS · 11 px/s", "Blindaje doble de tanque y cubo."),
    ("zombistein", "Zombistein", "3200 PS · 10.5 px/s", "Aplasta plantas de un golpe."),
    ("soldado", "Zombi Soldado", "240 PS · 20 px/s", "Se detiene a 3 casillas y dispara balas."),
    ("asaltador", "Zombi Asaltador", "300 PS · 21 px/s", "Soldado con mayor alcance (5,2 casillas)."),
    ("tumbarocas", "Zombi Tumbarocas", "380 PS · 18 px/s", "Coloca hasta 2 tumbas que invocan zombis."),
    ("periodico", "Zombi Periódico", "210+140 PS · 19→46", "Si rompes su periódico se enfada y corre."),
    ("ladron", "Zombi Ladrón", "220 PS · 45 px/s", "Roba 1 planta, huye y vuelve más tarde."),
    ("cajamusica", "Zombi Caja Música", "260 PS · 32 px/s", "Noche 11+: Explota al morir destruyendo plantas."),
    ("bailarin", "Zombi Bailarín", "340 PS · 24 px/s", "Noche 14+: Invoca 4 zombis de apoyo a su alrededor."),
    ("yeti", "Zombi Yeti", "1100 PS · Tanque", "10% en niveles normales. Congela la planta que muerde."),
    ("demonio", "Zombi Demonio", "360 PS · Fuego", "Nivel 666: Lanza bolas de fuego para quemar plantas."),
    ("diablo", "Zombi Diablo", "290 PS · Teletransp.", "Nivel 666: Se teletransporta al primer impacto recibido."),
    ("reydemonio", "Rey Demonio", "3200 PS · Jefe 666", "Vida de Zombistein y ataques de fuego infernal."),
    ("angel_disparo", "Ángel Tirador", "480 PS · Rayo Luz", "Noche 999: Dispara rayos celestiales a tus plantas."),
    ("angel_cura", "Ángel Sanador", "450 PS · Curación", "Noche 999: Cura +140 PS a los zombis cercanos."),
    ("angel_volador", "Ángel Volador", "420 PS · 1 Esquive", "Noche 999: Esquiva 1 golpe avanzando 1 casilla."),
    ("arcangel", "Arcángel", "4200 PS · Jefe 999", "Jefe celestial: vuela 2 casillas al 70% de vida."),
]

ALMANAQUE_PLANTAS_FUSIONES = [
    ("manzano", "Manzano", "50 Manzanas · Producción", "Genera manzanas (+25) periódicamente."),
    ("lanzaguisantes", "Lanzaguisantes", "100 Manzanas · Ataque", "Dispara guisantes en su fila."),
    ("patata", "Patata Defensiva", "50 Manzanas · Defensa", "Bloquea zombis con alta resistencia (480 PS)."),
    ("cerezas", "Cerezas Explosivas", "125 Manzanas · Área", "Explotan al poco de plantarse dañando en 3x3."),
    ("ajo", "Ajo Desviador", "75 Manzanas · Desvío", "Hace que los zombis cambien de fila al morderlo."),
    ("pina", "Piña Cortadora", "150 Manzanas · Filas", "Dispara trozos a filas adyacentes."),
    ("coco", "Coco Cañón", "175 Manzanas · Pesado", "Lanza cocos con daño extra contra tanques."),
    ("zarzamora", "Zarza Mora", "200 Manzanas · Trampa", "Atrapa y tritura lentamente al zombi que se acerca."),
    ("seta", "Seta Espora", "25 Manzanas · Corto Alc.", "Barata; dispara esporas hasta ~3 casillas."),
    ("seta_congelada", "Seta Congelada", "350 Manzanas · Hielo", "Congela a todos los zombis durante 5 segundos."),
    ("seta_explosiva", "Seta Explosiva", "150 Manzanas · Detonación", "Explota al recibir daño (deja un cráter)."),
    ("fiestera", "Planta Fiestera", "75 Manzanas · Fiesta", "Daña a zombis SIN gorro con esporas rosas."),
    ("peral", "Fusión: Peral", "2 Manzanos · +50 Manzanas", "Evolución del manzano que produce manzanas de 50."),
    ("repetidora", "Fusión: Repetidora", "2 Guisantes · Doble Tiro", "Dispara 2 guisantes seguidos por ráfaga."),
    ("patata_blindada", "Fusión: Patata Blindada", "2 Patatas · 1150 PS", "Coraza reforzada con enorme aguante."),
    ("guisante_cereza", "Fusión: Guisante Cereza", "Cerezas + Guisante (Niv.9+)", "Dispara guisantes rojos con explosión en área."),
    ("guisante_blindado", "Fusión: Guisante Blindado", "Guisante + Patata (Niv.10+)", "Combina el aguante de la patata (1250 PS) con disparos."),
    ("seta_manzano", "Fusión: Seta Manzano", "Seta + Manzano (Niv.10+)", "Seta nocturna que genera manzanas (+50)."),
    ("guisante_catapulta", "Fusión: Guisante Catapulta", "Coco + Guisante (Niv.10+)", "Prioriza coco en su fila; ataca filas cercanas si no ve zombis ahí."),
    ("guisantralladora", "Fusión: Guisantralladora", "3 Guisantes + 1 Ajo (Niv.10+)", "Dispara ráfagas de 3 guisantes rápidos al detectar zombis."),
]


class JuegoPvZ:

  def __init__(self):
    self.pina_desbloqueada = False
    self.zarzamora_desbloqueada = False
    self.seta_desbloqueada = False
    self.seta_congelada_desbloqueada = False
    self.seta_explosiva_desbloqueada = False
    self.nivel = 1
    self.estado = "seleccion"
    self.estado_antes_pausa = "jugando"
    self.modo_pala = False
    self.sacudida = 0.0
    self.flash_hielo = 0.0
    self.tiempo_fondo = 0.0
    self.pagina_almanaque = 0
    self.pestana_almanaque = "zombis"
    self.seleccion_fision_3_1 = []
    self.mazo_elegido = [
        "manzano",
        "lanzaguisantes",
        "patata",
        "cerezas",
        "ajo",
        "coco",
        "pina",
    ]
    self.botones_nivel = (
        (1, pygame.Rect(42, 162, 192, 68), "NIVEL 1", "Día · Básico"),
        (2, pygame.Rect(248, 162, 192, 68), "NIVEL 2", "Día · Piña"),
        (3, pygame.Rect(454, 162, 192, 68), "NIVEL 3", "Día · Tanque"),
        (4, pygame.Rect(660, 162, 192, 68), "NIVEL 4", "Día · Horda"),
        (5, pygame.Rect(866, 162, 192, 68), "NIVEL 5", "Día · Mora"),
        (6, pygame.Rect(42, 240, 192, 68), "NIVEL 6", "Día · Soldado"),
        (7, pygame.Rect(248, 240, 192, 68), "NIVEL 7", "Día · Seta"),
        (8, pygame.Rect(454, 240, 192, 68), "NIVEL 8", "Noche · Periódico"),
        (9, pygame.Rect(660, 240, 192, 68), "NIVEL 9", "Noche · Fusión"),
        (10, pygame.Rect(866, 240, 192, 68), "NIVEL 10", "Noche · Fusiones+"),
        (11, pygame.Rect(42, 318, 192, 68), "NIVEL 11", "Noche · S. Explosiva"),
        (12, pygame.Rect(248, 318, 192, 68), "NIVEL 12", "Noche · 3 Oleadas"),
        (13, pygame.Rect(454, 318, 192, 68), "NIVEL 13", "Noche · 3 Oleadas"),
        (14, pygame.Rect(660, 318, 192, 68), "NIVEL 14", "Noche · Espada/Baile"),
        (15, pygame.Rect(866, 318, 192, 68), "NIVEL 15", "Noche Final · 3 Oleadas"),
        (801, pygame.Rect(195, 398, 335, 68), "EXTRA: EXPLOSIVO", "3 Oleadas · Todos explotan"),
        (802, pygame.Rect(570, 398, 335, 68), "EXTRA: ALEATORIO", "2 Oleadas · 5 Plantas+Manzano"),
    )
    audio.iniciar_musica_menu()

  def _es_nivel_noche(self, num_nivel=None):
    niv = self.nivel if num_nivel is None else num_nivel
    return (niv >= 8 and niv not in (777, 801, 802, 999)) or niv == 801

  def _es_nivel_extra(self, num_nivel=None):
    niv = self.nivel if num_nivel is None else num_nivel
    return niv in (666, 777, 801, 802, 999)

  def _fusiones_avanzadas_activas(self):
    return self.nivel >= 10 or self._es_nivel_extra()

  def _limite_plantas_mazo(self):
    if self.nivel in (666, 999):
      return 6
    return 7

  def _construir_cola_nivel(self, num_nivel):
    if num_nivel == 801:
      o1 = ["normal", "normal", "cono", "normal", "cono", "normal", "normal", "cono"]
      o2 = ["cono", "normal", "cono", "normal", "cono", "cono", "normal", "cono", "normal", "cono"]
      o3 = ["cono", "cono", "normal", "cono", "cono", "normal", "cono", "cono", "normal", "cono", "cono", "normal"]
      return o1 + o2 + o3
    if num_nivel == 802:
      pool_aleatorio = [
          "normal", "cono", "cubo", "atletico", "rugby",
          "soldado", "tumbarocas", "periodico", "ladron",
      ]
      o1 = [random.choice(pool_aleatorio) for _ in range(9)]
      o2 = [random.choice(pool_aleatorio + ["tanque", "cubo_tanque"]) for _ in range(11)]
      return o1 + o2
    if num_nivel == 999:
      o1 = ["angel_disparo", "angel_cura", "angel_volador", "cubo"]
      o2 = ["angel_volador", "angel_cura", "tanque_espada", "angel_disparo", "bailarin"]
      o3 = ["angel_disparo", "angel_volador", "angel_cura", "arcangel", "angel_disparo"]
      o4 = ["angel_cura", "angel_volador", "tanque_espada", "angel_disparo", "angel_volador"]
      o5 = ["arcangel", "angel_disparo", "angel_cura", "angel_volador", "tanque_espada"]
      o6 = ["arcangel", "angel_volador", "angel_cura", "angel_disparo", "arcangel"]
      return o1 + o2 + o3 + o4 + o5 + o6
    if num_nivel == 666:
      o1 = ["normal", "cono", "demonio", "diablo", "cono", "demonio"]
      o2 = ["diablo", "demonio", "cubo", "diablo", "demonio", "rugby"]
      o3 = ["demonio", "diablo", "tumbarocas", "demonio", "diablo", "tanque"]
      o4 = ["diablo", "demonio", "cubo_tanque", "demonio", "diablo", "reydemonio"]
      o5 = ["demonio", "diablo", "demonio", "diablo", "cubo_tanque", "demonio", "diablo"]
      o6 = ["reydemonio", "demonio", "diablo", "tanque", "demonio", "diablo", "cubo_tanque"]
      o7 = ["reydemonio", "demonio", "diablo", "reydemonio", "demonio", "diablo", "cubo_tanque", "reydemonio"]
      return o1 + o2 + o3 + o4 + o5 + o6 + o7
    if num_nivel == 777:
      return [
          "normal", "cono", "normal", "cubo", "normal", "cono",
          "normal", "cubo", "cono", "normal", "cubo", "cono",
          "normal", "cubo", "cono", "cubo"
      ]
    if num_nivel == 1:
      return ["normal", "normal", "cono", "normal", "cono", "normal", "cono", "cono"]
    if num_nivel == 2:
      return ["normal", "cono", "atletico", "cono", "cubo", "atletico", "cono", "cubo", "atletico", "cubo"]
    if num_nivel == 3:
      return ["cono", "rugby", "cubo", "tanque", "rugby", "atletico", "cubo", "tanque", "rugby"]
    if num_nivel == 4:
      return [
          "rugby", "cubo", "tanque", "rugby", "cubo_tanque", "atletico", "tanque",
          "rugby", "cubo_tanque", "cubo", "atletico", "tanque", "rugby", "cubo_tanque",
      ]
    if num_nivel == 5:
      o1 = ["normal", "cono", "rugby", "cubo", "atletico", "rugby", "cubo"]
      o2 = ["rugby", "cubo", "tanque", "cubo_tanque", "rugby", "cono", "tanque", "atletico"]
      o3 = [
          "cubo_tanque", "rugby", "tanque", "atletico", "zombistein",
          "cubo_tanque", "tanque", "rugby", "cubo_tanque", "zombistein", "tanque",
      ]
      return o1 + o2 + o3
    if num_nivel == 6:
      return [
          "cono", "soldado", "rugby", "soldado", "cubo", "soldado", "tanque", "soldado",
          "cubo_tanque", "soldado", "atletico", "soldado", "tanque", "soldado", "cubo_tanque",
      ]
    if num_nivel == 7:
      o1 = ["normal", "cono", "soldado", "rugby", "tumbarocas", "cubo"]
      o2 = ["soldado", "tumbarocas", "rugby", "cubo", "tanque", "soldado"]
      o3 = ["tumbarocas", "cubo_tanque", "soldado", "atletico", "tanque", "tumbarocas", "rugby"]
      o4 = ["soldado", "cubo_tanque", "tumbarocas", "tanque", "zombistein", "soldado", "cubo_tanque"]
      o5 = ["tumbarocas", "soldado", "zombistein", "cubo_tanque", "tanque", "soldado", "rugby", "zombistein", "cubo_tanque"]
      return o1 + o2 + o3 + o4 + o5
    if num_nivel == 8:
      return ["normal", "periodico", "cono", "periodico", "tumbarocas", "periodico", "soldado", "periodico", "cubo"]
    if num_nivel == 9:
      return [
          "normal", "periodico", "cono", "soldado", "periodico", "tumbarocas", "cubo", "periodico",
          "rugby", "soldado", "periodico", "tanque", "tumbarocas", "periodico", "cubo_tanque",
          "atletico", "periodico", "soldado", "cubo_tanque", "periodico", "tanque", "periodico",
      ]
    if num_nivel == 10:
      return [
          "normal", "ladron", "asaltador", "periodico", "cubo", "ladron", "asaltador", "tumbarocas",
          "rugby", "asaltador", "tanque", "ladron", "periodico", "cubo_tanque", "asaltador",
          "ladron", "tanque", "asaltador", "cubo_tanque",
      ]
    if num_nivel == 11:
      return [
          "cono", "cajamusica", "periodico", "cajamusica", "cubo", "asaltador",
          "cajamusica", "ladron", "tanque", "cajamusica", "cubo_tanque", "cajamusica",
      ]
    if num_nivel == 12:
      o1 = ["normal", "cono", "cajamusica", "periodico", "cubo"]
      o2 = ["cajamusica", "asaltador", "ladron", "tanque", "periodico"]
      o3 = ["cajamusica", "cubo_tanque", "asaltador", "tanque", "cajamusica", "cubo_tanque"]
      return o1 + o2 + o3
    if num_nivel == 13:
      o1 = ["cono", "cajamusica", "ladron", "asaltador", "cubo"]
      o2 = ["tumbarocas", "cajamusica", "tanque", "periodico", "asaltador", "cubo_tanque"]
      o3 = ["cajamusica", "cubo_tanque", "zombistein", "asaltador", "cajamusica", "tanque"]
      return o1 + o2 + o3
    if num_nivel == 14:
      o1 = ["cono", "bailarin", "cajamusica", "asaltador", "cubo"]
      o2 = ["tanque_espada", "bailarin", "cajamusica", "periodico", "ladron"]
      o3 = ["tanque_espada", "bailarin", "cajamusica", "tanque_espada", "cubo_tanque", "bailarin"]
      return o1 + o2 + o3
    o1 = ["bailarin", "cajamusica", "tanque_espada", "asaltador", "ladron"]
    o2 = ["tanque_espada", "bailarin", "zombistein", "cajamusica", "cubo_tanque", "asaltador"]
    o3 = ["tanque_espada", "bailarin", "zombistein", "tanque_espada", "cajamusica", "bailarin", "zombistein"]
    return o1 + o2 + o3

  def preparar_nivel(self, num_nivel):
    self.nivel = num_nivel
    if num_nivel >= 2 or num_nivel == 802:
      self.pina_desbloqueada = True
    if num_nivel >= 6 or num_nivel == 802:
      self.zarzamora_desbloqueada = True
    if num_nivel >= 8 or num_nivel == 802:
      self.seta_desbloqueada = True
    if num_nivel >= 10 or num_nivel == 802:
      self.seta_congelada_desbloqueada = True
    if num_nivel >= 11 or num_nivel == 802:
      self.seta_explosiva_desbloqueada = True

    if num_nivel == 802:
      pool_plantas = [
          "lanzaguisantes", "patata", "cerezas", "ajo",
          "pina", "coco", "zarzamora", "seta",
          "seta_congelada", "seta_explosiva",
      ]
      self.mazo_elegido = ["manzano"] + random.sample(pool_plantas, 4)
      self.iniciar_partida(num_nivel)
      return

    if num_nivel in (8, 9, 10, 11, 12, 13, 14, 15, 666, 777, 999):
      limite = self._limite_plantas_mazo()
      todas = self._obtener_catalogo_plantas()
      self.mazo_elegido = [p for p in self.mazo_elegido if p in todas][:limite]
      if num_nivel == 777 and "fiestera" not in self.mazo_elegido:
        if len(self.mazo_elegido) >= limite:
          self.mazo_elegido.pop()
        self.mazo_elegido.insert(0, "fiestera")
      while len(self.mazo_elegido) < limite:
        for cand in todas:
          if cand not in self.mazo_elegido:
            self.mazo_elegido.append(cand)
            break
      self.estado = "elegir_mazo"
      audio.iniciar_musica_elegir_plantas()
      if num_nivel == 666:
        nombre_niv = "NIVEL SECRETO 666 (NOCHE ROJA)"
      elif num_nivel == 999:
        nombre_niv = "NOCHE SECRETA 999 (REINO CELESTIAL)"
      elif num_nivel == 777:
        nombre_niv = "MODO FIESTA (SECRETO)"
      else:
        nombre_niv = f"NIVEL {num_nivel} (NOCHE)"
      self.mensaje = f"{nombre_niv}: Elige hasta {limite} plantas para llevarte."
    else:
      self.iniciar_partida(num_nivel)

  def iniciar_partida(self, num_nivel):
    es_noche = self._es_nivel_noche(num_nivel)
    es_nivel_extra = self._es_nivel_extra(num_nivel)
    audio.iniciar_musica(es_noche=es_noche, es_nivel_extra=es_nivel_extra)
    self.nivel = num_nivel
    self.seleccion_fision_3_1 = []
    self.manzanas_banco = (
        325
        if num_nivel in (999, 802)
        else 250
        if num_nivel in (14, 15, 801)
        else (
            225
            if num_nivel >= 10
            else (
                175
                if es_noche
                else (225 if num_nivel >= 6 else (200 if num_nivel >= 4 else 150))
            )
        )
    )
    cartas_activas = self._obtener_cartas_disponibles()
    self.carta_seleccionada = cartas_activas[0]
    self.modo_pala = False
    self.sacudida = 0.0
    self.flash_hielo = 0.0
    self.plantas = []
    self.zombis = []
    self.proyectiles = []
    self.manzanas_suelo = []
    self.explosiones = []
    self.particulas = []
    self.textos_flotantes = []
    self.tumbas = []
    self.crateres = []
    self.timer_manzana_cielo = 3.0 if es_noche else 2.2
    self.timer_oleada = 8.5 if num_nivel in (801, 802) else 10.5
    self.estado = "jugando"
    self.cola_zombis = self._construir_cola_nivel(num_nivel)
    if (1 <= num_nivel <= 15 or num_nivel == 801) and random.random() < 0.10:
      pos_yeti = random.randint(max(1, len(self.cola_zombis) // 3), len(self.cola_zombis))
      self.cola_zombis.insert(pos_yeti, "yeti")
    self.total_zombis = len(self.cola_zombis)
    self.zombis_eliminados = 0

    mensajes_inicio = {
        1: "Nivel 1: Pasa el ratón sobre manzanas. Fusiones: 2 Manzanos=Peral, 2 Guisantes=Repetidora, 2 Patatas=Blindada.",
        2: "Nivel 2: ¡Piña desbloqueada! Fusiona 2 Piñas para atacar también en el centro. Pala (X) retira plantas.",
        3: "Nivel 3: Llegan los Zombis de Rugby y el Zombi Tanque. ¡Prepara defensas!",
        4: "Nivel 4: ¡Oleada intensa con Cubo + Tanque! Fusiona 2 Ajos o 2 Cocos para mejorarlos.",
        5: "Nivel 5: ¡Supera este nivel con Zombistein para desbloquear la ZARZA MORA!",
        6: "Nivel 6: ¡Zarza Mora (200) desbloqueada! Cuidado con el ZOMBI SOLDADO: dispara a 3 casillas.",
        7: "Nivel 7 (5 Oleadas): ¡Llega el ZOMBI TUMBAROCAS! Supéralo para conseguir la SETA (25).",
        8: "Nivel 8 (NOCHE): -25% manzanas. ¡Cuidado con el ZOMBI PERIÓDICO! Si rompes su periódico se enfada.",
        9: "Nivel 9 (NOCHE): ¡Ya puedes fusionar CEREZAS + GUISANTES para crear Guisante Cereza con daño de área!",
        10: "Nivel 10 (NOCHE): ¡Fusiones avanzadas desbloqueadas! Prueba Guisante+Patata, Seta+Manzano, Coco+Guisante o 3 Guisantes+1 Ajo.",
        11: "Nivel 11 (NOCHE): ¡SETA EXPLOSIVA desbloqueada! Cuidado: al explotar deja un CRÁTER y destruye plantas cercanas.",
        12: "Nivel 12 (NOCHE · 3 OLEADAS): ¡A partir de aquí cada noche tiene 3 oleadas intensas!",
        13: "Nivel 13 (NOCHE · 3 OLEADAS): ¡Zombisteins, Cajas de Música y Tumbarocas en la oscuridad!",
        14: "Nivel 14 (NOCHE · 3 OLEADAS): ¡Llegan el TANQUE ESPADACHÍN (rápido y letal) y el ZOMBI BAILARÍN!",
        15: "Nivel 15 FINAL (NOCHE · 3 OLEADAS): ¡El desafío nocturno definitivo del huerto!",
        666: "NIVEL 666 (7 OLEADAS): Noche roja infernal. ¡Zombi Demonio, Zombi Diablo y Rey Demonio!",
        777: "MODO FIESTA: Planta Fiestera (75) lanza esporas rosas a zombis SIN gorro. ¡Usa otras plantas contra los que llevan gorro!",
        801: "EXTRA EXPLOSIVO (3 OLEADAS): ¡Todos los zombis explotan al morir! Lluvia de normales y caraconos.",
        802: "NIVEL ALEATORIO (2 OLEADAS): ¡5 plantas aleatorias + Manzano obligatorio y zombis aleatorios!",
        999: "NOCHE SECRETA 999 (6 OLEADAS): ¡4 tipos de ÁNGELES y el ARCÁNGEL celestial!",
    }
    self.mensaje = mensajes_inicio.get(num_nivel, "")

  def alternar_pausa(self):
    if self.estado == "jugando":
      self.estado_antes_pausa = "jugando"
      self.estado = "pausa"
    elif self.estado == "pausa":
      self.estado = self.estado_antes_pausa

  def desbloquear_pina_manual(self):
    if not self.pina_desbloqueada:
      self.pina_desbloqueada = True
      self.mensaje = "¡TRUCO ACTIVADO! Piña desbloqueada (150 manzanas)."

  def _crear_chispas_impacto(self, x, y, tipo_proj):
    colores = {
        "guisante": (110, 245, 110),
        "guisante_rojo": (255, 85, 70),
        "espora": (205, 120, 255),
        "mini_ajo": (245, 240, 210),
        "trozo_pina": (255, 215, 55),
        "coco": (185, 125, 65),
        "bala_zombi": (255, 95, 65),
        "bala_asaltador": (80, 215, 255),
        "rayo_angel": (255, 240, 145),
    }
    color = colores.get(tipo_proj, (255, 255, 200))
    cantidad = 14 if tipo_proj in ("coco", "guisante_rojo") else 6
    for _ in range(cantidad):
      ang = random.uniform(0, math.pi * 2)
      vel = random.uniform(40, 145)
      self.particulas.append(
          Particula(
              x,
              y,
              math.cos(ang) * vel,
              math.sin(ang) * vel - 20,
              color,
              radio=4 if tipo_proj in ("coco", "guisante_rojo") else 3,
              vida=0.32,
              gravedad=220.0,
          )
      )

  def detonar_cerezas(self, planta):
    audio.reproducir_explosion()
    self.sacudida = 0.28
    self.explosiones.append(
        Explosion(planta.x, planta.y, radio_max=115, color_ext=(255, 85, 25))
    )
    for _ in range(28):
      ang = random.uniform(0, math.pi * 2)
      vel = random.uniform(70, 240)
      color = random.choice([(255, 110, 30), (255, 220, 65), (235, 45, 45)])
      self.particulas.append(
          Particula(
              planta.x,
              planta.y,
              math.cos(ang) * vel,
              math.sin(ang) * vel,
              color,
              radio=5,
              vida=0.55,
              gravedad=140.0,
          )
      )
    for z in self.zombis:
      if abs(z.fila - planta.fila) <= 1 and abs(z.x - planta.x) <= 145:
        if z.recibir_dano(420, self.particulas, self.textos_flotantes):
          self.textos_flotantes.append(
              TextoFlotante(z.x - 12, z.y - 28, "-420", (255, 120, 70))
          )
    for t in list(self.tumbas):
      if abs(t.fila - planta.fila) <= 1 and abs(t.x - planta.x) <= 145:
        self.tumbas.remove(t)

  def detonar_seta_explosiva(self, planta):
    audio.reproducir_explosion()
    self.sacudida = 0.35
    self.explosiones.append(
        Explosion(planta.x, planta.y, radio_max=150, color_ext=(235, 55, 30))
    )
    for _ in range(36):
      ang = random.uniform(0, math.pi * 2)
      vel = random.uniform(80, 270)
      color = random.choice([(255, 95, 25), (255, 215, 55), (120, 40, 40)])
      self.particulas.append(
          Particula(
              planta.x,
              planta.y,
              math.cos(ang) * vel,
              math.sin(ang) * vel,
              color,
              radio=5,
              vida=0.60,
              gravedad=140.0,
          )
      )
    for z in self.zombis:
      if abs(z.fila - planta.fila) <= 1 and abs(z.x - planta.x) <= 165:
        if z.recibir_dano(650, self.particulas, self.textos_flotantes):
          self.textos_flotantes.append(
              TextoFlotante(z.x - 12, z.y - 28, "-650", (255, 95, 45))
          )
    for otra in list(self.plantas):
      if otra is not planta and abs(otra.fila - planta.fila) <= 1 and abs(otra.x - planta.x) <= 115:
        if otra.presa is not None:
          otra.presa.atrapado_por = None
        self.plantas.remove(otra)
    for t in list(self.tumbas):
      if abs(t.fila - planta.fila) <= 1 and abs(t.x - planta.x) <= 165:
        self.tumbas.remove(t)
    self.crateres.append(Crater(planta.fila, planta.col))
    self.mensaje = "¡SETA EXPLOSIVA! Detonó dejando un cráter donde no se puede plantar."

  def detonar_caja_musica(self, zombi):
    audio.reproducir_explosion()
    self.sacudida = 0.30
    self.explosiones.append(
        Explosion(zombi.x, zombi.y, radio_max=135, color_ext=(255, 70, 50))
    )
    for _ in range(30):
      ang = random.uniform(0, math.pi * 2)
      vel = random.uniform(75, 240)
      color = random.choice([(255, 80, 40), (255, 225, 75), (210, 45, 45)])
      self.particulas.append(
          Particula(
              zombi.x,
              zombi.y,
              math.cos(ang) * vel,
              math.sin(ang) * vel,
              color,
              radio=5,
              vida=0.55,
              gravedad=140.0,
          )
      )
    destruidas = 0
    for p in list(self.plantas):
      if abs(p.fila - zombi.fila) <= 1 and abs(p.x - zombi.x) <= 130:
        if p.presa is not None:
          p.presa.atrapado_por = None
        self.plantas.remove(p)
        destruidas += 1
    if destruidas > 0:
      self.mensaje = f"¡BOOM! El Zombi Caja de Música explotó al morir y destruyó {destruidas} planta(s)."

  def detonar_muerte_explosiva_nivel(self, zombi):
    audio.reproducir_explosion()
    self.sacudida = 0.16
    self.explosiones.append(
        Explosion(zombi.x, zombi.y, radio_max=82, color_ext=(255, 115, 35))
    )
    for _ in range(18):
      ang = random.uniform(0, math.pi * 2)
      vel = random.uniform(55, 195)
      color = random.choice([(255, 100, 30), (255, 215, 65)])
      self.particulas.append(
          Particula(
              zombi.x,
              zombi.y,
              math.cos(ang) * vel,
              math.sin(ang) * vel,
              color,
              radio=4,
              vida=0.45,
              gravedad=140.0,
          )
      )
    for p in list(self.plantas):
      if p.tipo not in ("cerezas", "seta_congelada") and abs(p.fila - zombi.fila) <= 1 and abs(p.x - zombi.x) <= 82:
        p.vida -= 55
        self.textos_flotantes.append(
            TextoFlotante(p.x - 10, p.y - 24, "-55", (255, 125, 65))
        )

  def detonar_seta_congelada(self, planta):
    audio.reproducir_congelar()
    self.sacudida = 0.22
    self.flash_hielo = 0.55
    self.explosiones.append(
        Explosion(planta.x, planta.y, radio_max=220, color_ext=(75, 195, 255))
    )
    for _ in range(36):
      ang = random.uniform(0, math.pi * 2)
      vel = random.uniform(80, 290)
      color = random.choice([(135, 225, 255), (225, 250, 255), (70, 175, 245)])
      self.particulas.append(
          Particula(
              planta.x,
              planta.y,
              math.cos(ang) * vel,
              math.sin(ang) * vel,
              color,
              radio=5,
              vida=0.65,
              gravedad=60.0,
          )
      )
    for z in self.zombis:
      z.congelado_timer = 5.0
      self.textos_flotantes.append(
          TextoFlotante(z.x - 18, z.y - 34, "¡CONGELADO 5s!", (155, 235, 255))
      )
    self.mensaje = "¡SETA CONGELADA! Todos los zombis quedan congelados durante 5 segundos."

  def _recoger_manzanas_bajo_cursor(self, mx, my):
    recogida = False
    for m in list(self.manzanas_suelo):
      if m.rect.collidepoint(mx, my):
        self.manzanas_banco += m.valor
        self.manzanas_suelo.remove(m)
        recogida = True
        self.textos_flotantes.append(
            TextoFlotante(m.x - 10, m.y - 16, f"+{m.valor}", (255, 245, 100))
        )
        for _ in range(10):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(35, 105)
          self.particulas.append(
              Particula(
                  m.x,
                  m.y,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 30,
                  (255, 235, 95),
                  radio=4,
                  vida=0.42,
                  gravedad=80.0,
              )
          )
    if recogida:
      audio.reproducir_manzana()

  def _obtener_catalogo_plantas(self):
    cartas = ["manzano", "lanzaguisantes", "patata", "cerezas", "ajo"]
    if self.pina_desbloqueada:
      cartas.append("pina")
    cartas.append("coco")
    if self.zarzamora_desbloqueada:
      cartas.append("zarzamora")
    if self.nivel > 7 and self.seta_desbloqueada:
      cartas.append("seta")
    if self.seta_congelada_desbloqueada:
      cartas.append("seta_congelada")
    if self.seta_explosiva_desbloqueada:
      cartas.append("seta_explosiva")
    if self.nivel == 777:
      cartas.append("fiestera")
    return cartas

  def _obtener_cartas_disponibles(self):
    if self.nivel >= 8 and self.nivel not in (801, 802):
      return list(self.mazo_elegido)
    if self.nivel == 802:
      return list(self.mazo_elegido)
    return self._obtener_catalogo_plantas()

  def _intentar_fusion_casilla(self, existente, fila, col, coste):
    if existente is None:
      return False

    if self.nivel >= 9 and (
        (existente.tipo == "lanzaguisantes" and self.carta_seleccionada == "cerezas")
        or (existente.tipo == "cerezas" and self.carta_seleccionada == "lanzaguisantes")
    ):
      self.plantas.remove(existente)
      nueva = Planta("guisante_cereza", fila, col)
      self.plantas.append(nueva)
      self.manzanas_banco -= coste
      self.mensaje = "¡FUSIÓN! Has creado GUISANTE CEREZA."
      return True

    if self._fusiones_avanzadas_activas():
      if (existente.tipo == "lanzaguisantes" and self.carta_seleccionada == "patata") or (
          existente.tipo == "patata" and self.carta_seleccionada == "lanzaguisantes"
      ):
        self.plantas.remove(existente)
        self.plantas.append(Planta("guisante_blindado", fila, col))
        self.manzanas_banco -= coste
        self.mensaje = "¡FUSIÓN! Has creado GUISANTE BLINDADO (alta defensa + disparos)."
        return True

      if (existente.tipo == "seta" and self.carta_seleccionada == "manzano") or (
          existente.tipo == "manzano" and self.carta_seleccionada == "seta"
      ):
        self.plantas.remove(existente)
        self.plantas.append(Planta("seta_manzano", fila, col))
        self.manzanas_banco -= coste
        self.mensaje = "¡FUSIÓN! Has creado SETA MANZANO (produce manzanas)."
        return True

      if (existente.tipo == "coco" and self.carta_seleccionada == "lanzaguisantes") or (
          existente.tipo == "lanzaguisantes" and self.carta_seleccionada == "coco"
      ):
        self.plantas.remove(existente)
        self.plantas.append(Planta("guisante_catapulta", fila, col))
        self.manzanas_banco -= coste
        self.mensaje = "¡FUSIÓN! Has creado GUISANTE CATAPULTA."
        return True

      if self.carta_seleccionada in ("lanzaguisantes", "ajo"):
        self.seleccion_fision_3_1.append((fila, col, self.carta_seleccionada))
        misma_casilla = [
            item for item in self.seleccion_fision_3_1
            if item[0] == fila and item[1] == col
        ]
        tipos_marcados = [item[2] for item in misma_casilla]
        if tipos_marcados.count("lanzaguisantes") >= 3 and tipos_marcados.count("ajo") >= 1:
          if self.manzanas_banco >= coste:
            self.seleccion_fision_3_1 = [
                item for item in self.seleccion_fision_3_1
                if not (item[0] == fila and item[1] == col)
            ]
            if existente.presa is not None:
              existente.presa.atrapado_por = None
            self.plantas.remove(existente)
            self.plantas.append(Planta("guisantralladora", fila, col))
            self.manzanas_banco -= coste
            self.mensaje = "¡FUSIÓN ESPECIAL! Has desbloqueado y creado la GUISANTRALLADORA (3 guisantes + 1 ajo)."
            return True

    if existente.tipo == self.carta_seleccionada:
      if existente.evolucionar():
        self.manzanas_banco -= coste
        for _ in range(14):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(40, 120)
          self.particulas.append(
              Particula(
                  existente.x,
                  existente.y,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 20,
                  (255, 240, 95),
                  radio=4,
                  vida=0.45,
                  gravedad=60.0,
              )
          )
        self.mensaje = (
            f"¡Fusión completada! Has creado: {existente.tipo.replace('_', ' ').upper()}."
        )
      else:
        self.mensaje = "Esta planta ya alcanzó su evolución máxima."
      return True

    return False

  def manejar_clic(self, mx, my):
    if self.estado == "pausa":
      rect_reanudar = pygame.Rect(ANCHO // 2 - 140, ALTO // 2 - 20, 280, 48)
      rect_salir = pygame.Rect(ANCHO // 2 - 140, ALTO // 2 + 44, 280, 48)
      if rect_reanudar.collidepoint(mx, my):
        self.alternar_pausa()
      elif rect_salir.collidepoint(mx, my):
        self.estado = "seleccion"
        audio.iniciar_musica_menu()
      return

    if self.estado == "seleccion":
      rect_almanaque = pygame.Rect(ANCHO // 2 - 265, ALTO - 102, 245, 42)
      if rect_almanaque.collidepoint(mx, my):
        self.estado = "almanaque"
        self.pagina_almanaque = 0
        return

      rect_secretos = pygame.Rect(ANCHO // 2 + 20, ALTO - 102, 245, 42)
      if rect_secretos.collidepoint(mx, my):
        self.estado = "secretos"
        return

      for num_niv, rect, _, _ in self.botones_nivel:
        if rect.collidepoint(mx, my):
          self.preparar_nivel(num_niv)
          return
      return

    if self.estado == "secretos":
      rect_volver = pygame.Rect(34, 24, 150, 38)
      if rect_volver.collidepoint(mx, my):
        self.estado = "seleccion"
        audio.iniciar_musica_menu()
        return
      rect_666 = pygame.Rect(45, 200, 320, 125)
      rect_777 = pygame.Rect(390, 200, 320, 125)
      rect_999 = pygame.Rect(735, 200, 320, 125)
      if rect_666.collidepoint(mx, my):
        self.preparar_nivel(666)
        return
      if rect_777.collidepoint(mx, my):
        self.preparar_nivel(777)
        return
      if rect_999.collidepoint(mx, my):
        self.preparar_nivel(999)
        return
      return

    if self.estado == "almanaque":
      rect_volver = pygame.Rect(34, 24, 150, 38)
      if rect_volver.collidepoint(mx, my):
        self.estado = "seleccion"
        audio.iniciar_musica_menu()
        return

      rect_tab_z = pygame.Rect(220, 24, 220, 38)
      rect_tab_p = pygame.Rect(455, 24, 265, 38)
      if rect_tab_z.collidepoint(mx, my):
        self.pestana_almanaque = "zombis"
        self.pagina_almanaque = 0
        return
      if rect_tab_p.collidepoint(mx, my):
        self.pestana_almanaque = "plantas"
        self.pagina_almanaque = 0
        return

      lista_actual = (
          ALMANAQUE_ZOMBIS
          if self.pestana_almanaque == "zombis"
          else ALMANAQUE_PLANTAS_FUSIONES
      )
      total_paginas = math.ceil(len(lista_actual) / 8)
      rect_prev = pygame.Rect(340, ALTO - 54, 160, 36)
      rect_next = pygame.Rect(600, ALTO - 54, 160, 36)
      if rect_prev.collidepoint(mx, my) and self.pagina_almanaque > 0:
        self.pagina_almanaque -= 1
      elif (
          rect_next.collidepoint(mx, my)
          and self.pagina_almanaque < total_paginas - 1
      ):
        self.pagina_almanaque += 1
      return

    if self.estado == "elegir_mazo":
      catalogo = self._obtener_catalogo_plantas()
      limite = self._limite_plantas_mazo()
      for i, clave in enumerate(catalogo):
        col = i % 5
        fila = i // 5
        rect = pygame.Rect(95 + col * 185, 165 + fila * 102, 168, 86)
        if rect.collidepoint(mx, my):
          if clave in self.mazo_elegido:
            if len(self.mazo_elegido) > 1:
              self.mazo_elegido.remove(clave)
          elif len(self.mazo_elegido) < limite:
            self.mazo_elegido.append(clave)
          return

      rect_jugar = pygame.Rect(ANCHO // 2 - 140, ALTO - 86, 280, 48)
      if rect_jugar.collidepoint(mx, my) and len(self.mazo_elegido) > 0:
        self.iniciar_partida(self.nivel)
      return

    if self.estado in ("victoria", "derrota"):
      if self.estado == "victoria":
        if self.nivel < 15:
          self.preparar_nivel(self.nivel + 1)
        else:
          self.estado = "seleccion"
          audio.iniciar_musica_menu()
      else:
        self.preparar_nivel(self.nivel)
      return

    rect_pausa = pygame.Rect(965, 58, 120, 26)
    if rect_pausa.collidepoint(mx, my):
      self.alternar_pausa()
      return

    rect_menu = pygame.Rect(965, 12, 120, 36)
    if rect_menu.collidepoint(mx, my):
      self.estado = "seleccion"
      audio.iniciar_musica_menu()
      return

    self._recoger_manzanas_bajo_cursor(mx, my)

    cartas_activas = self._obtener_cartas_disponibles()
    ancho_carta = 72
    sep_carta = 77
    for i, clave in enumerate(cartas_activas):
      rect_carta = pygame.Rect(150 + i * sep_carta, 10, ancho_carta, 72)
      if rect_carta.collidepoint(mx, my):
        self.carta_seleccionada = clave
        self.modo_pala = False
        return

    x_pala = 150 + len(cartas_activas) * sep_carta + 4
    rect_pala = pygame.Rect(x_pala, 10, 68, 72)
    if rect_pala.collidepoint(mx, my):
      self.modo_pala = not self.modo_pala
      self.mensaje = (
          "Modo Pala activado: haz clic sobre una planta para retirarla."
          if self.modo_pala
          else "Modo Pala desactivado."
      )
      return

    if (
        MARGEN_IZQ <= mx < MARGEN_IZQ + COLS * TAM_CELDA
        and MARGEN_SUP <= my < MARGEN_SUP + FILAS * TAM_CELDA
    ):
      col = (mx - MARGEN_IZQ) // TAM_CELDA
      fila = (my - MARGEN_SUP) // TAM_CELDA
      existente = next(
          (p for p in self.plantas if p.fila == fila and p.col == col), None
      )

      if self.modo_pala:
        if existente:
          if existente.presa is not None:
            existente.presa.atrapado_por = None
          self.plantas.remove(existente)
          self.modo_pala = False
          self.mensaje = "Planta retirada con la pala."
        else:
          self.mensaje = "No hay ninguna planta en esa casilla."
        return

      if any(t.fila == fila and t.col == col for t in self.tumbas):
        self.mensaje = "¡Hay una tumba en esa casilla! Destrúyela primero."
        return

      if any(c.fila == fila and c.col == col for c in self.crateres):
        self.mensaje = "¡Hay un cráter en esa casilla! Espera a que se cierre."
        return

      coste = COSTES[self.carta_seleccionada]
      if self.manzanas_banco < coste:
        self.mensaje = (
            f"Necesitas {coste} manzanas para plantar {self.carta_seleccionada}."
        )
        return

      if existente is None:
        nueva = Planta(self.carta_seleccionada, fila, col)
        self.plantas.append(nueva)
        self.manzanas_banco -= coste
        for _ in range(10):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(25, 80)
          self.particulas.append(
              Particula(
                  nueva.x,
                  nueva.y + 14,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 20,
                  (95, 65, 35),
                  radio=4,
                  vida=0.38,
                  gravedad=160.0,
              )
          )
        self.mensaje = f"Plantado: {self.carta_seleccionada.replace('_', ' ').capitalize()}."
      else:
        if not self._intentar_fusion_casilla(existente, fila, col, coste):
          self.mensaje = "Esa combinación no produce ninguna fusión."

  def actualizar(self, dt):
    self.tiempo_fondo += dt
    if self.estado == "pausa":
      return
    if self.estado != "jugando":
      return

    if self.sacudida > 0:
      self.sacudida = max(0.0, self.sacudida - dt)
    if self.flash_hielo > 0:
      self.flash_hielo = max(0.0, self.flash_hielo - dt)

    es_noche = self._es_nivel_noche(self.nivel)

    for p in self.particulas[:]:
      p.actualizar(dt)
      if p.vida <= 0:
        self.particulas.remove(p)

    for tf in self.textos_flotantes[:]:
      tf.actualizar(dt)
      if tf.vida <= 0:
        self.textos_flotantes.remove(tf)

    self.timer_manzana_cielo -= dt
    if self.timer_manzana_cielo <= 0:
      self.timer_manzana_cielo = random.uniform(7.2, 10.2) if es_noche else random.uniform(5.2, 7.8)
      dest_x = random.randint(MARGEN_IZQ + 40, MARGEN_IZQ + COLS * TAM_CELDA - 40)
      dest_y = random.randint(MARGEN_SUP + 40, MARGEN_SUP + FILAS * TAM_CELDA - 40)
      self.manzanas_suelo.append(Manzana(dest_x, 90, dest_y, 25))

    if self.cola_zombis:
      self.timer_oleada -= dt
      if self.timer_oleada <= 0:
        tipo_z = self.cola_zombis.pop(0)
        z_nuevo = Zombi(tipo_z, random.randint(0, FILAS - 1))
        if self.nivel == 777 and tipo_z in ("normal", "cono", "cubo"):
          z_nuevo.gorro_fiesta = random.random() < 0.45
        self.zombis.append(z_nuevo)
        if self.nivel == 801:
          self.timer_oleada = random.uniform(2.6, 4.4)
        elif self.nivel == 802:
          self.timer_oleada = random.uniform(3.2, 5.2)
        elif self.nivel in (12, 13, 14, 15, 666, 999):
          self.timer_oleada = random.uniform(3.4, 5.8)
        elif self.nivel >= 8:
          self.timer_oleada = random.uniform(4.2, 6.8)
        elif self.nivel >= 6:
          self.timer_oleada = random.uniform(4.5, 7.2)
        else:
          self.timer_oleada = random.uniform(5.0, 8.2)

    for t in self.tumbas[:]:
      t.actualizar(dt, self.zombis, self.particulas)
      if t.vida <= 0:
        self.tumbas.remove(t)

    for c in self.crateres[:]:
      c.actualizar(dt)
      if c.duracion <= 0:
        self.crateres.remove(c)

    for p in self.plantas[:]:
      p.actualizar(
          dt,
          self.zombis,
          self.proyectiles,
          self.manzanas_suelo,
          self.particulas,
          self.textos_flotantes,
      )
      if p.explotar_ahora:
        self.detonar_cerezas(p)
        if p in self.plantas:
          self.plantas.remove(p)
      elif p.congelar_ahora:
        self.detonar_seta_congelada(p)
        if p in self.plantas:
          self.plantas.remove(p)
      elif p.explotar_seta_ahora:
        self.detonar_seta_explosiva(p)
        if p in self.plantas:
          self.plantas.remove(p)
      elif p.vida <= 0:
        if p.presa is not None:
          p.presa.atrapado_por = None
        if p in self.plantas:
          self.plantas.remove(p)

    for exp in self.explosiones[:]:
      exp.actualizar(dt)
      if exp.tiempo <= 0:
        self.explosiones.remove(exp)

    for proj in self.proyectiles[:]:
      proj.actualizar(dt)
      if proj.fuera_de_rango() or proj.x > ANCHO + 30 or proj.x < MARGEN_IZQ - 30:
        self.proyectiles.remove(proj)
        continue

      if proj.tipo in ("bala_zombi", "bala_asaltador", "bola_fuego", "rayo_angel"):
        impacto_planta = False
        for p in self.plantas:
          if (
              p.tipo not in ("cerezas", "seta_congelada")
              and p.fila == proj.fila
              and abs(proj.x - p.x) < 26
          ):
            p.vida -= proj.dano
            self._crear_chispas_impacto(proj.x, proj.y, proj.tipo)
            audio.reproducir_golpe()
            self.textos_flotantes.append(
                TextoFlotante(p.x - 10, p.y - 24, f"-{proj.dano}", (255, 110, 90))
            )
            self.proyectiles.remove(proj)
            impacto_planta = True
            break
        if impacto_planta:
          continue
        for t in self.tumbas:
          if t.fila == proj.fila and abs(proj.x - t.x) < 24:
            self._crear_chispas_impacto(proj.x, proj.y, proj.tipo)
            self.proyectiles.remove(proj)
            break
        continue

      impacto_tumba = False
      for t in self.tumbas:
        if t.fila == proj.fila and abs(proj.x - t.x) < 26:
          t.vida -= proj.dano
          self._crear_chispas_impacto(proj.x, proj.y, proj.tipo)
          audio.reproducir_golpe()
          self.textos_flotantes.append(
              TextoFlotante(t.x - 10, t.y - 26, f"-{proj.dano}", (200, 210, 230))
          )
          self.proyectiles.remove(proj)
          impacto_tumba = True
          break
      if impacto_tumba:
        continue

      for z in self.zombis:
        if (
            z.fila == proj.fila
            and not (z.tipo == "ladron" and z.timer_regreso_ladron > 0)
            and abs(proj.x - z.x) < 28
        ):
          if proj.tipo == "espora_rosa" and z.gorro_fiesta:
            continue
          dano_real = proj.dano_contra(z)
          recibio = z.recibir_dano(dano_real, self.particulas, self.textos_flotantes)
          if proj.tipo == "guisante_rojo" and recibio:
            for z_area in self.zombis:
              if z_area is not z and abs(z_area.fila - z.fila) <= 1 and abs(z_area.x - z.x) <= 75:
                z_area.recibir_dano(18, self.particulas, self.textos_flotantes)
          if proj.tipo == "mini_ajo" and recibio and z.atrapado_por is None:
            z.cambiar_fila_aleatoria()
            self.textos_flotantes.append(
                TextoFlotante(z.x - 16, z.y - 34, "¡DESVIADO!", (245, 240, 190))
            )
          self._crear_chispas_impacto(proj.x, proj.y, proj.tipo)
          audio.reproducir_golpe()
          if recibio:
            color_dano = (
                (255, 215, 70)
                if proj.tipo == "coco"
                else (
                    (255, 130, 210)
                    if proj.tipo == "espora_rosa"
                    else (
                        (255, 95, 75)
                        if proj.tipo == "guisante_rojo"
                        else (215, 145, 255) if proj.tipo == "espora" else (255, 255, 255)
                    )
                )
            )
            self.textos_flotantes.append(
                TextoFlotante(z.x - 10, z.y - 28, f"-{dano_real}", color_dano)
            )
          self.proyectiles.remove(proj)
          break

    for z in self.zombis[:]:
      z.actualizar(
          dt,
          self.plantas,
          self.proyectiles,
          self.tumbas,
          self.zombis,
          self.particulas,
          self.textos_flotantes,
      )
      if z.vida <= 0:
        if z.atrapado_por is not None:
          z.atrapado_por.presa = None
        if z.tipo == "cajamusica":
          self.detonar_caja_musica(z)
        elif self.nivel == 801:
          self.detonar_muerte_explosiva_nivel(z)
        audio.reproducir_muerte_zombi()
        for _ in range(12):
          ang = random.uniform(0, math.pi * 2)
          vel = random.uniform(30, 110)
          self.particulas.append(
              Particula(
                  z.x,
                  z.y,
                  math.cos(ang) * vel,
                  math.sin(ang) * vel - 20,
                  (120, 175, 110),
                  radio=4,
                  vida=0.45,
                  gravedad=160.0,
              )
          )
        self.zombis.remove(z)
        self.zombis_eliminados += 1
      elif z.x < MARGEN_IZQ - 20:
        self.estado = "derrota"

    for m in self.manzanas_suelo[:]:
      m.actualizar(dt, self.particulas)
      if m.vida <= 0:
        self.manzanas_suelo.remove(m)

    if (
        not self.cola_zombis
        and not self.zombis
        and not self.tumbas
        and self.estado == "jugando"
    ):
      if self.nivel == 1:
        self.pina_desbloqueada = True
      if self.nivel == 5:
        self.zarzamora_desbloqueada = True
      if self.nivel == 7:
        self.seta_desbloqueada = True
      if self.nivel == 9:
        self.seta_congelada_desbloqueada = True
      if self.nivel == 10:
        self.seta_explosiva_desbloqueada = True
      self.estado = "victoria"

  def dibujar(self):
    if self.estado == "seleccion":
      self._dibujar_menu_seleccion()
      pygame.display.flip()
      return

    if self.estado == "secretos":
      self._dibujar_menu_secretos()
      pygame.display.flip()
      return

    if self.estado == "almanaque":
      self._dibujar_almanaque()
      pygame.display.flip()
      return

    if self.estado == "elegir_mazo":
      self._dibujar_selector_mazo()
      pygame.display.flip()
      return

    es_noche = self._es_nivel_noche(self.nivel)
    es_666 = self.nivel == 666
    es_999 = self.nivel == 999
    if es_999:
      pantalla.fill((42, 54, 78))
    elif es_666:
      pantalla.fill((48, 14, 18))
    elif es_noche:
      pantalla.fill((18, 24, 44))
    else:
      pantalla.fill((45, 110, 45))

    ox = random.randint(-5, 5) if self.sacudida > 0 else 0
    oy = random.randint(-5, 5) if self.sacudida > 0 else 0

    pygame.draw.rect(
        pantalla, (70, 52, 42) if es_999 else ((45, 18, 22) if es_666 else ((24, 30, 52) if es_noche else (95, 65, 40))),
        (0, 0, ANCHO, 92),
    )

    pygame.draw.rect(pantalla, (125, 85, 50), (14, 10, 124, 72), border_radius=8)
    pygame.draw.circle(pantalla, (225, 38, 38), (44, 46), 16)
    pygame.draw.ellipse(pantalla, (60, 195, 60), (43, 25, 11, 6))
    txt_manzanas = fuente.render(str(self.manzanas_banco), True, (255, 255, 255))
    pantalla.blit(txt_manzanas, (68, 36))

    mx, my = pygame.mouse.get_pos()

    cartas_activas = self._obtener_cartas_disponibles()
    ancho_carta = 72
    sep_carta = 77
    for i, clave in enumerate(cartas_activas):
      x_c = 150 + i * sep_carta
      rect_c = pygame.Rect(x_c, 10, ancho_carta, 72)
      coste = COSTES[clave]
      puede = self.manzanas_banco >= coste
      color_fondo = (225, 215, 185) if puede else (120, 115, 105)
      if self.carta_seleccionada == clave and not self.modo_pala:
        color_fondo = (255, 245, 145)
      elif rect_c.collidepoint(mx, my):
        color_fondo = (242, 232, 198)
      pygame.draw.rect(pantalla, color_fondo, rect_c, border_radius=6)
      pygame.draw.rect(pantalla, (50, 35, 20), rect_c, 2, border_radius=6)

      dibujar_icono_planta(clave, x_c + ancho_carta // 2, 34, escala=0.82)
      nombres_cortos = {
          "seta_congelada": "Hielo",
          "seta_explosiva": "S.Explo",
      }
      nombre_mostrar = nombres_cortos.get(clave, clave.capitalize()[:7])
      txt_nom = fuente_mini.render(nombre_mostrar, True, (25, 25, 25))
      txt_cos = fuente_peq.render(f"{coste}", True, (165, 35, 35))
      pantalla.blit(txt_nom, (x_c + 4, 52))
      pantalla.blit(txt_cos, (x_c + 4, 65 - 1))

    x_pala = 150 + len(cartas_activas) * sep_carta + 4
    rect_pala = pygame.Rect(x_pala, 10, 68, 72)
    color_pala = (255, 185, 95) if self.modo_pala else (195, 195, 205)
    pygame.draw.rect(pantalla, color_pala, rect_pala, border_radius=6)
    pygame.draw.rect(pantalla, (50, 35, 20), rect_pala, 2, border_radius=6)
    pygame.draw.line(
        pantalla, (125, 75, 35), (x_pala + 20, 56), (x_pala + 42, 26), 5
    )
    pygame.draw.polygon(
        pantalla,
        (150, 160, 175),
        (
            (x_pala + 36, 22),
            (x_pala + 50, 22),
            (x_pala + 52, 34),
            (x_pala + 40, 36),
        ),
    )
    pantalla.blit(
        fuente_mini.render("PALA (X)", True, (30, 30, 30)), (x_pala + 7, 56)
    )

    rect_menu = pygame.Rect(965, 12, 120, 36)
    pygame.draw.rect(pantalla, (180, 65, 55), rect_menu, border_radius=6)
    pygame.draw.rect(pantalla, (255, 220, 210), rect_menu, 2, border_radius=6)
    pantalla.blit(
        fuente_peq.render("NIVELES (ESC)", True, (255, 255, 255)), (974, 23)
    )

    rect_pausa = pygame.Rect(965, 58, 120, 26)
    pygame.draw.rect(pantalla, (75, 115, 165), rect_pausa, border_radius=6)
    pygame.draw.rect(pantalla, (215, 235, 255), rect_pausa, 2, border_radius=6)
    pantalla.blit(
        fuente_mini.render("PAUSA (P)", True, (255, 255, 255)), (992, 64)
    )

    nombre_hud = (
        "EXTRA: EXPLOSIVO"
        if self.nivel == 801
        else "EXTRA: ALEATORIO"
        if self.nivel == 802
        else "NOCHE 999"
        if es_999
        else "NIVEL 666"
        if es_666
        else ("MODO FIESTA" if self.nivel == 777 else f"NIVEL {self.nivel}")
    )
    txt_niv = fuente_peq.render(nombre_hud, True, (255, 230, 110))
    pantalla.blit(txt_niv, (845, 20))
    pygame.draw.rect(pantalla, (40, 25, 15), (845, 42, 108, 12), border_radius=4)
    progreso = self.zombis_eliminados / max(1, self.total_zombis)
    pygame.draw.rect(
        pantalla,
        (90, 220, 90),
        (845, 42, int(108 * progreso), 12),
        border_radius=4,
    )

    pygame.draw.rect(
        pantalla, (32, 32, 38), (0, 92, ANCHO, 30)
    )
    pantalla.blit(fuente_peq.render(self.mensaje, True, (255, 240, 140)), (16, 100))

    for f in range(FILAS):
      for c in range(COLS):
        if es_999:
          color_celda = (135, 155, 185) if (f + c) % 2 == 0 else (115, 135, 168)
        elif es_666:
          color_celda = (95, 24, 30) if (f + c) % 2 == 0 else (78, 18, 24)
        elif es_noche:
          color_celda = (34, 62, 68) if (f + c) % 2 == 0 else (26, 50, 56)
        else:
          color_celda = (88, 178, 72) if (f + c) % 2 == 0 else (72, 158, 60)
        rect_celda = pygame.Rect(
            MARGEN_IZQ + c * TAM_CELDA + ox,
            MARGEN_SUP + f * TAM_CELDA + oy,
            TAM_CELDA,
            TAM_CELDA,
        )
        pygame.draw.rect(pantalla, color_celda, rect_celda)
        pygame.draw.rect(
            pantalla,
            (185, 205, 230) if es_999 else ((125, 36, 44) if es_666 else ((45, 78, 84) if es_noche else (62, 138, 52))),
            rect_celda,
            1,
        )
        if rect_celda.collidepoint(mx, my) and self.estado == "jugando":
          resaltado = pygame.Surface((TAM_CELDA, TAM_CELDA), pygame.SRCALPHA)
          color_res = (255, 90, 90, 65) if self.modo_pala else (255, 255, 190, 55)
          resaltado.fill(color_res)
          pantalla.blit(resaltado, rect_celda.topleft)

    for c in self.crateres:
      c.dibujar()
    for t in self.tumbas:
      t.dibujar()
    for p in self.plantas:
      p.dibujar()
    for z in sorted(self.zombis, key=lambda item: item.y):
      z.dibujar()
    for p in self.plantas:
      p.dibujar_enredadera_frontal()
    for proj in self.proyectiles:
      proj.dibujar()
    for exp in self.explosiones:
      exp.dibujar()
    for part in self.particulas:
      part.dibujar()
    for m in self.manzanas_suelo:
      m.dibujar()
    for tf in self.textos_flotantes:
      tf.dibujar()

    if self.flash_hielo > 0:
      velo_hielo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
      alfa_h = min(140, int(self.flash_hielo * 240))
      velo_hielo.fill((120, 215, 255, alfa_h))
      pantalla.blit(velo_hielo, (0, 0))

    if self.estado == "pausa":
      overlay_p = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
      overlay_p.fill((10, 15, 25, 175))
      pantalla.blit(overlay_p, (0, 0))
      panel_p = pygame.Rect(ANCHO // 2 - 210, ALTO // 2 - 125, 420, 250)
      pygame.draw.rect(pantalla, (32, 46, 66), panel_p, border_radius=16)
      pygame.draw.rect(pantalla, (140, 210, 255), panel_p, 3, border_radius=16)
      t_pausa = fuente_grande.render("JUEGO EN PAUSA", True, (255, 240, 120))
      pantalla.blit(t_pausa, (ANCHO // 2 - t_pausa.get_width() // 2, ALTO // 2 - 96))

      rect_reanudar = pygame.Rect(ANCHO // 2 - 140, ALTO // 2 - 20, 280, 48)
      pygame.draw.rect(pantalla, (55, 165, 75), rect_reanudar, border_radius=10)
      pygame.draw.rect(pantalla, (220, 255, 220), rect_reanudar, 2, border_radius=10)
      t_rean = fuente.render("REANUDAR (P)", True, (255, 255, 255))
      pantalla.blit(t_rean, (rect_reanudar.centerx - t_rean.get_width() // 2, rect_reanudar.centery - 11))

      rect_salir = pygame.Rect(ANCHO // 2 - 140, ALTO // 2 + 44, 280, 48)
      pygame.draw.rect(pantalla, (180, 65, 55), rect_salir, border_radius=10)
      pygame.draw.rect(pantalla, (255, 220, 210), rect_salir, 2, border_radius=10)
      t_salir = fuente.render("VOLVER AL MENÚ", True, (255, 255, 255))
      pantalla.blit(t_salir, (rect_salir.centerx - t_salir.get_width() // 2, rect_salir.centery - 11))

    if self.estado in ("victoria", "derrota"):
      overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
      overlay.fill((0, 0, 0, 175))
      pantalla.blit(overlay, (0, 0))
      if self.estado == "victoria":
        texto_fin = (
            "¡VICTORIA EN EL NIVEL FINAL 15! Has defendido el huerto de día y de noche."
            if self.nivel == 15
            else f"¡NIVEL {self.nivel} SUPERADO! Haz clic para continuar."
        )
        color_fin = (110, 255, 110)
      else:
        texto_fin = "¡LOS ZOMBIS ENTRARON A LA CASA! Haz clic para reintentar."
        color_fin = (255, 95, 95)
      render_fin = fuente_grande.render(texto_fin, True, color_fin)
      pantalla.blit(
          render_fin,
          (ANCHO // 2 - render_fin.get_width() // 2, ALTO // 2 - 20),
      )

    pygame.display.flip()

  def _dibujar_menu_seleccion(self):
    pantalla.fill((24, 52, 34))
    for i in range(12):
      cx = int((i * 105 + self.tiempo_fondo * (16 + (i % 3) * 6)) % (ANCHO + 60)) - 30
      cy = int((i * 63 + math.sin(self.tiempo_fondo * 1.4 + i) * 28) % (ALTO - 80)) + 40
      pygame.draw.circle(pantalla, (34, 72, 46), (cx, cy), 14 + (i % 4) * 4)

    titulo = fuente_grande.render(
        "HUERTO VS. ZOMBIS - SELECCIONA UN NIVEL", True, (255, 235, 120)
    )
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 24))

    sub = fuente.render(
        "Niveles 1-7: Día | Niveles 8-15: Noche | 2 Extra jugables | 3 Secretos",
        True,
        (210, 245, 210),
    )
    pantalla.blit(sub, (ANCHO // 2 - sub.get_width() // 2, 68))

    info_fusiones = fuente_peq.render(
        "Fusiones: 2 Manzanos=Peral | 2 Guisantes=Repetidora | 2 Patatas=Blindada | 2 Piñas=Piña Real | 2 Ajos=Ajo Real | 2 Cocos=Coco Doble",
        True,
        (255, 215, 140),
    )
    pantalla.blit(
        info_fusiones, (ANCHO // 2 - info_fusiones.get_width() // 2, 102)
    )
    info_fusiones2 = fuente_peq.render(
        "Noche 9+: Cereza+Guisante=G.Cereza | Noche 10+: Guisante+Patata, Seta+Manzano, Coco+Guisante, 3 Guisantes+1 Ajo=Guisantralladora",
        True,
        (170, 235, 255),
    )
    pantalla.blit(
        info_fusiones2, (ANCHO // 2 - info_fusiones2.get_width() // 2, 124)
    )

    mx, my = pygame.mouse.get_pos()
    for num_niv, rect, nom, desc in self.botones_nivel:
      hover = rect.collidepoint(mx, my)
      es_extra = num_niv in (801, 802)
      es_noche = num_niv >= 8 and not es_extra
      if es_extra:
        color_btn = (145, 92, 34) if hover else (112, 68, 22)
        borde_btn = (255, 215, 110)
      elif es_noche:
        color_btn = (62, 85, 145) if hover else (40, 56, 102)
        borde_btn = (165, 200, 255)
      else:
        color_btn = (75, 155, 75) if hover else (52, 115, 52)
        borde_btn = (230, 240, 170)
      pygame.draw.rect(pantalla, color_btn, rect, border_radius=12)
      pygame.draw.rect(pantalla, borde_btn, rect, 3, border_radius=12)

      t_nom = fuente.render(nom, True, (255, 255, 255))
      t_desc = fuente_peq.render(desc, True, (220, 245, 220))
      pantalla.blit(t_nom, (rect.centerx - t_nom.get_width() // 2, rect.y + 12))
      pantalla.blit(
          t_desc, (rect.centerx - t_desc.get_width() // 2, rect.y + 40)
      )

    rect_almanaque = pygame.Rect(ANCHO // 2 - 265, ALTO - 102, 245, 42)
    hover_alm = rect_almanaque.collidepoint(mx, my)
    pygame.draw.rect(
        pantalla,
        (145, 102, 48) if hover_alm else (112, 76, 34),
        rect_almanaque,
        border_radius=10,
    )
    pygame.draw.rect(
        pantalla, (255, 220, 130), rect_almanaque, 3, border_radius=10
    )
    t_alm = fuente_peq.render("ALMANAQUE PLANTAS Y ZOMBIS", True, (255, 245, 205))
    pantalla.blit(
        t_alm,
        (rect_almanaque.centerx - t_alm.get_width() // 2, rect_almanaque.centery - 8),
    )

    rect_secretos = pygame.Rect(ANCHO // 2 + 20, ALTO - 102, 245, 42)
    hover_sec = rect_secretos.collidepoint(mx, my)
    pygame.draw.rect(
        pantalla,
        (135, 34, 48) if hover_sec else (98, 22, 34),
        rect_secretos,
        border_radius=10,
    )
    pygame.draw.rect(
        pantalla, (255, 145, 155), rect_secretos, 3, border_radius=10
    )
    t_sec = fuente_peq.render("NIVELES SECRETOS (666/777/999)", True, (255, 230, 235))
    pantalla.blit(
        t_sec,
        (rect_secretos.centerx - t_sec.get_width() // 2, rect_secretos.centery - 8),
    )

    pie = fuente_peq.render(
        "Atajos: Teclas 1-7 cartas | X Pala | P Pausa | U Desbloquea Piña | ESC Volver al menú",
        True,
        (185, 220, 185),
    )
    pantalla.blit(pie, (ANCHO // 2 - pie.get_width() // 2, ALTO - 42))

  def _dibujar_menu_secretos(self):
    pantalla.fill((28, 16, 26))
    mx, my = pygame.mouse.get_pos()

    rect_volver = pygame.Rect(34, 24, 150, 38)
    pygame.draw.rect(pantalla, (165, 65, 55), rect_volver, border_radius=8)
    pygame.draw.rect(pantalla, (255, 220, 210), rect_volver, 2, border_radius=8)
    t_vol = fuente_peq.render("← MENÚ NIVELES", True, (255, 255, 255))
    pantalla.blit(t_vol, (rect_volver.centerx - t_vol.get_width() // 2, rect_volver.centery - 8))

    titulo = fuente_grande.render(
        "CÁMARA DE NIVELES SECRETOS", True, (255, 195, 130)
    )
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 74))

    sub = fuente.render(
        "Desafíos especiales ocultos con mecánicas y enemigos únicos",
        True,
        (225, 210, 225),
    )
    pantalla.blit(sub, (ANCHO // 2 - sub.get_width() // 2, 122))

    rect_666 = pygame.Rect(45, 200, 320, 125)
    hover_666 = rect_666.collidepoint(mx, my)
    pygame.draw.rect(
        pantalla, (155, 24, 32) if hover_666 else (112, 16, 22), rect_666, border_radius=14
    )
    pygame.draw.rect(pantalla, (255, 125, 95), rect_666, 3, border_radius=14)
    t1 = fuente.render("NIVEL 666 · INFIERNO", True, (255, 230, 175))
    t1_d = fuente_peq.render("7 Oleadas · Noche Roja", True, (255, 200, 195))
    t1_d2 = fuente_mini.render("Demonio, Diablo y Rey Demonio", True, (255, 175, 165))
    pantalla.blit(t1, (rect_666.centerx - t1.get_width() // 2, rect_666.y + 22))
    pantalla.blit(t1_d, (rect_666.centerx - t1_d.get_width() // 2, rect_666.y + 56))
    pantalla.blit(t1_d2, (rect_666.centerx - t1_d2.get_width() // 2, rect_666.y + 82))

    rect_777 = pygame.Rect(390, 200, 320, 125)
    hover_777 = rect_777.collidepoint(mx, my)
    pygame.draw.rect(
        pantalla, (165, 58, 135) if hover_777 else (120, 38, 98), rect_777, border_radius=14
    )
    pygame.draw.rect(pantalla, (255, 215, 110), rect_777, 3, border_radius=14)
    t2 = fuente.render("MODO FIESTA (777)", True, (255, 245, 175))
    t2_d = fuente_peq.render("Planta Fiestera (75 Manzanas)", True, (255, 220, 245))
    t2_d2 = fuente_mini.render("Daña a zombis SIN gorro de fiesta", True, (240, 195, 230))
    pantalla.blit(t2, (rect_777.centerx - t2.get_width() // 2, rect_777.y + 22))
    pantalla.blit(t2_d, (rect_777.centerx - t2_d.get_width() // 2, rect_777.y + 56))
    pantalla.blit(t2_d2, (rect_777.centerx - t2_d2.get_width() // 2, rect_777.y + 82))

    rect_999 = pygame.Rect(735, 200, 320, 125)
    hover_999 = rect_999.collidepoint(mx, my)
    pygame.draw.rect(
        pantalla, (75, 115, 165) if hover_999 else (52, 82, 122), rect_999, border_radius=14
    )
    pygame.draw.rect(pantalla, (255, 235, 135), rect_999, 3, border_radius=14)
    t3 = fuente.render("NOCHE SECRETA 999", True, (255, 248, 190))
    t3_d = fuente_peq.render("6 Oleadas · Reino Celestial", True, (220, 240, 255))
    t3_d2 = fuente_mini.render("4 Ángeles + Jefe Arcángel", True, (200, 228, 255))
    pantalla.blit(t3, (rect_999.centerx - t3.get_width() // 2, rect_999.y + 22))
    pantalla.blit(t3_d, (rect_999.centerx - t3_d.get_width() // 2, rect_999.y + 56))
    pantalla.blit(t3_d2, (rect_999.centerx - t3_d2.get_width() // 2, rect_999.y + 82))

  def _dibujar_almanaque(self):
    pantalla.fill((36, 26, 18))
    mx, my = pygame.mouse.get_pos()

    rect_volver = pygame.Rect(34, 24, 150, 38)
    pygame.draw.rect(pantalla, (165, 65, 55), rect_volver, border_radius=8)
    pygame.draw.rect(pantalla, (255, 220, 210), rect_volver, 2, border_radius=8)
    t_vol = fuente_peq.render("← MENÚ NIVELES", True, (255, 255, 255))
    pantalla.blit(
        t_vol, (rect_volver.centerx - t_vol.get_width() // 2, rect_volver.centery - 8)
    )

    rect_tab_z = pygame.Rect(220, 24, 220, 38)
    rect_tab_p = pygame.Rect(455, 24, 265, 38)
    pygame.draw.rect(
        pantalla,
        (125, 85, 42) if self.pestana_almanaque == "zombis" else (65, 48, 34),
        rect_tab_z,
        border_radius=8,
    )
    pygame.draw.rect(pantalla, (255, 215, 130), rect_tab_z, 2, border_radius=8)
    tz = fuente_peq.render("ZOMBIS (24)", True, (255, 245, 210))
    pantalla.blit(tz, (rect_tab_z.centerx - tz.get_width() // 2, rect_tab_z.centery - 8))

    pygame.draw.rect(
        pantalla,
        (55, 125, 65) if self.pestana_almanaque == "plantas" else (42, 68, 46),
        rect_tab_p,
        border_radius=8,
    )
    pygame.draw.rect(pantalla, (175, 245, 175), rect_tab_p, 2, border_radius=8)
    tp = fuente_peq.render("PLANTAS Y FUSIONES (20)", True, (235, 255, 235))
    pantalla.blit(tp, (rect_tab_p.centerx - tp.get_width() // 2, rect_tab_p.centery - 8))

    lista_actual = (
        ALMANAQUE_ZOMBIS
        if self.pestana_almanaque == "zombis"
        else ALMANAQUE_PLANTAS_FUSIONES
    )
    total_paginas = math.ceil(len(lista_actual) / 8)
    titulo = fuente.render(
        f"ALMANAQUE - PÁGINA {self.pagina_almanaque + 1}/{total_paginas}",
        True,
        (255, 230, 125),
    )
    pantalla.blit(titulo, (750, 32))

    inicio = self.pagina_almanaque * 8
    pagina_items = lista_actual[inicio : inicio + 8]
    for idx, (clave, nombre, stats, desc) in enumerate(pagina_items):
      col = idx % 2
      fila = idx // 2
      card = pygame.Rect(42 + col * 515, 82 + fila * 116, 495, 104)
      pygame.draw.rect(pantalla, (58, 44, 32), card, border_radius=12)
      pygame.draw.rect(pantalla, (195, 155, 95), card, 2, border_radius=12)

      pygame.draw.rect(
          pantalla, (34, 52, 42), (card.x + 12, card.y + 12, 80, 80), border_radius=10
      )
      if self.pestana_almanaque == "zombis":
        dibujar_retrato_zombi_almanaque(clave, card.x + 52, card.y + 54)
      else:
        dibujar_icono_planta(clave, card.x + 52, card.y + 52, escala=1.35)

      t_nom = fuente.render(nombre, True, (255, 240, 155))
      t_stats = fuente_peq.render(stats, True, (145, 235, 165))
      t_desc = fuente_peq.render(desc, True, (235, 230, 220))
      pantalla.blit(t_nom, (card.x + 106, card.y + 12))
      pantalla.blit(t_stats, (card.x + 106, card.y + 40))
      pantalla.blit(t_desc, (card.x + 106, card.y + 66))

    rect_prev = pygame.Rect(340, ALTO - 54, 160, 36)
    rect_next = pygame.Rect(600, ALTO - 54, 160, 36)
    if self.pagina_almanaque > 0:
      pygame.draw.rect(
          pantalla,
          (95, 130, 75) if rect_prev.collidepoint(mx, my) else (65, 95, 52),
          rect_prev,
          border_radius=8,
      )
      t_prev = fuente_peq.render("← ANTERIOR", True, (255, 255, 255))
      pantalla.blit(
          t_prev,
          (rect_prev.centerx - t_prev.get_width() // 2, rect_prev.centery - 8),
      )

    if self.pagina_almanaque < total_paginas - 1:
      pygame.draw.rect(
          pantalla,
          (95, 130, 75) if rect_next.collidepoint(mx, my) else (65, 95, 52),
          rect_next,
          border_radius=8,
      )
      t_next = fuente_peq.render("SIGUIENTE →", True, (255, 255, 255))
      pantalla.blit(
          t_next,
          (rect_next.centerx - t_next.get_width() // 2, rect_next.centery - 8),
      )

  def _dibujar_selector_mazo(self):
    if self.nivel == 999:
      pantalla.fill((28, 38, 58))
    elif self.nivel == 666:
      pantalla.fill((36, 12, 16))
    else:
      pantalla.fill((18, 26, 46))
    mx, my = pygame.mouse.get_pos()
    limite = self._limite_plantas_mazo()

    if self.nivel == 999:
      titulo_str = "NOCHE SECRETA 999 - ELIGE TUS 6 PLANTAS"
    elif self.nivel == 666:
      titulo_str = "NIVEL SECRETO 666 - ELIGE TUS 6 PLANTAS"
    elif self.nivel == 777:
      titulo_str = "MODO FIESTA (777) - ELIGE TUS 7 PLANTAS"
    else:
      titulo_str = f"NIVEL {self.nivel} (NOCHE) - ELIGE TUS {limite} PLANTAS"

    titulo = fuente_grande.render(titulo_str, True, (255, 235, 120))
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 28))

    sub = fuente.render(
        f"Seleccionadas: {len(self.mazo_elegido)}/{limite}  |  Haz clic en las cartas para añadir o quitar",
        True,
        (195, 225, 255),
    )
    pantalla.blit(sub, (ANCHO // 2 - sub.get_width() // 2, 74))

    catalogo = self._obtener_catalogo_plantas()
    for i, clave in enumerate(catalogo):
      col = i % 5
      fila = i // 5
      rect = pygame.Rect(95 + col * 185, 165 + fila * 102, 168, 86)
      seleccionada = clave in self.mazo_elegido
      hover = rect.collidepoint(mx, my)

      if seleccionada:
        color_c = (245, 232, 145)
        borde_c = (255, 210, 55)
      elif hover:
        color_c = (95, 115, 155)
        borde_c = (180, 210, 255)
      else:
        color_c = (52, 66, 98)
        borde_c = (110, 135, 185)

      pygame.draw.rect(pantalla, color_c, rect, border_radius=12)
      pygame.draw.rect(pantalla, borde_c, rect, 3, border_radius=12)

      dibujar_icono_planta(clave, rect.x + 36, rect.centery, escala=1.05)
      color_txt = (25, 25, 25) if seleccionada else (240, 245, 255)
      nombres_mazo = {
          "seta_congelada": "S. Hielo",
          "seta_explosiva": "S. Explo",
      }
      t_nom = fuente_peq.render(
          nombres_mazo.get(clave, clave.capitalize()), True, color_txt
      )
      t_cos = fuente_peq.render(f"{COSTES[clave]} manz.", True, color_txt)
      pantalla.blit(t_nom, (rect.x + 68, rect.y + 18))
      pantalla.blit(t_cos, (rect.x + 68, rect.y + 44))

    rect_jugar = pygame.Rect(ANCHO // 2 - 140, ALTO - 86, 280, 48)
    hover_j = rect_jugar.collidepoint(mx, my)
    pygame.draw.rect(
        pantalla,
        (75, 185, 85) if hover_j else (52, 145, 62),
        rect_jugar,
        border_radius=12,
    )
    pygame.draw.rect(
        pantalla, (220, 255, 220), rect_jugar, 3, border_radius=12
    )
    t_jugar = fuente.render("¡COMENZAR PARTIDA!", True, (255, 255, 255))
    pantalla.blit(
        t_jugar,
        (rect_jugar.centerx - t_jugar.get_width() // 2, rect_jugar.centery - 11),
    )


def main():
  reloj = pygame.time.Clock()
  juego = JuegoPvZ()
  teclas_carta = (
      pygame.K_1,
      pygame.K_2,
      pygame.K_3,
      pygame.K_4,
      pygame.K_5,
      pygame.K_6,
      pygame.K_7,
      pygame.K_8,
      pygame.K_9,
  )

  while True:
    dt = min(0.05, reloj.tick(FPS) / 1000.0)

    for evento in pygame.event.get():
      if evento.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      elif evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_ESCAPE:
          juego.estado = "seleccion"
          audio.iniciar_musica_menu()
        elif evento.key == pygame.K_p:
          juego.alternar_pausa()
        elif evento.key == pygame.K_u:
          juego.desbloquear_pina_manual()
        elif evento.key == pygame.K_x and juego.estado == "jugando":
          juego.modo_pala = not juego.modo_pala
        elif evento.key in teclas_carta and juego.estado == "jugando":
          idx = teclas_carta.index(evento.key)
          cartas_activas = juego._obtener_cartas_disponibles()
          if idx < len(cartas_activas):
            juego.carta_seleccionada = cartas_activas[idx]
            juego.modo_pala = False
      elif evento.type == pygame.MOUSEMOTION and juego.estado == "jugando":
        juego._recoger_manzanas_bajo_cursor(*evento.pos)
      elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        juego.manejar_clic(*evento.pos)

    juego.actualizar(dt)
    juego.dibujar()


if __name__ == "__main__":
  main()
