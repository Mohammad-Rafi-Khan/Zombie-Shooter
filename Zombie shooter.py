from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math, time, random

WINDOW_WIDTH, WINDOW_HEIGHT = 1000, 800
ASPECT_RATIO = WINDOW_WIDTH / float(WINDOW_HEIGHT)
FIELD_OF_VIEW = 70.0
NEAR_CLIP, FAR_CLIP = 1.0, 4000.0

ROAD_LENGTH = 2000.0
ROAD_WIDTH = 400.0

HEAD_SIZE = 24.0
TORSO_WIDTH, TORSO_DEPTH, TORSO_HEIGHT = 26.0, 14.0, 42.0
ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT = 8.0, 8.0, 36.0
LEG_WIDTH, LEG_DEPTH, LEG_HEIGHT = 10.0, 10.0, 36.0
SWORD_WIDTH, SWORD_DEPTH, SWORD_HEIGHT = 3.0, 2.0, 46.0

HIP_Z = LEG_HEIGHT
SHOULDER_Z = HIP_Z + TORSO_HEIGHT - 4.0
HEAD_Z = HIP_Z + TORSO_HEIGHT + HEAD_SIZE * 0.5 + 2.0

SKIN_COLOR = (0.95, 0.8, 0.65)
TORSO_COLOR = (0.95, 0.3, 0.25)
LEG1_COLOR = (0.25, 0.25, 0.35)
LEG2_COLOR = (0.22, 0.22, 0.32)
ARM_COLOR = (0.95, 0.8, 0.65)

ZOMBIE_SKIN_COLOR = (0.7, 0.9, 0.7)
ZOMBIE_TORSO_COLOR = (0.25, 0.5, 0.25)
ZOMBIE_LEG1_COLOR = (0.18, 0.35, 0.2)
ZOMBIE_LEG2_COLOR = (0.16, 0.32, 0.18)
ZOMBIE_ARM_COLOR = (0.7, 0.9, 0.7)

BOSS_COLOR = (0.8, 0.1, 0.1)

PICKUP_GUN_COLOR = (0.15, 0.15, 0.2)
PICKUP_AMMO_COLOR = (0.2, 0.2, 0.6)
PICKUP_HEALTH_COLOR = (0.9, 0.1, 0.1)

VIEW_THIRD_PERSON = 0
VIEW_FIRST_PERSON = 1
view_mode = VIEW_THIRD_PERSON

player_x = -ROAD_LENGTH * 0.45
player_y = 0.0
player_angle = 0.0
player_speed = 180.0
speed_boost = False

player_health_max = 100
player_health = player_health_max

keys_pressed = {'w': False,'s': False,'a': False,'d': False}

camera_distance = 200.0
camera_height = 120.0

walk_phase = 0.0
walk_speed = 4.0
walk_amplitude = 25.0

attack_time = -1.0
attack_duration = 0.35
swing_registered_ids = set()

has_gun = False
gun_selected = False
ammo = 0
bullet_speed = 520.0
fire_cooldown = 0.18
fire_cooldown_time = 0.0

zombies = []
ZOMBIE_HEALTH_POINTS = 3
BULLET_DAMAGE = 2

zombie_speed = 60.0
zombie_walk_speed = 2.6
zombie_leg_amplitude = 18.0
zombie_arm_base = 58.0
zombie_arm_sway = 16.0
zombie_head_bob = 8.0
zombie_torso_sway = 6.0

zombie_touch_damage_per_second = 18.0
zombie_touch_range = 22.0

boss = None
BOSS_HEALTH_POINTS = 50
fireballs = []
fireball_speed = 220.0

next_zombie_spawn = 3.0
zombie_spawn_interval = (4.0, 6.0)
max_zombies_alive = 6

bullets = []

gun_pickup = {'exists': True, 'x': 0.0, 'y': 0.0}
ammo_pickups = []
health_pickups = []

next_drop_time = 4.0
drop_interval = (6.0, 9.0)

score = 0
game_over = False

last_time = time.time()

########################################  this part is done by Mohammad Rafi Khan  #####################################
def random_position_on_road():
    x = random.uniform(-ROAD_LENGTH*0.4, ROAD_LENGTH*0.4)
    y = random.uniform(-ROAD_WIDTH*0.5+32.0, ROAD_WIDTH*0.5-32.0)
    return x, y



########################################  this part is done by Mohammad Rafi Khan  #####################################
def random_position_on_road_end():
    x = ROAD_LENGTH*0.5 - 100
    y = random.uniform(-ROAD_WIDTH*0.4, ROAD_WIDTH*0.4)
    return x, y


########################################  this part is done by Mohammad Rafi Khan  #####################################
def road_boundaries(x, y):
    road_half_width = ROAD_WIDTH*0.5 - 20.0
    y = max(-road_half_width, min(road_half_width, y))
    x = max(-ROAD_LENGTH*0.5 + 20.0, min(ROAD_LENGTH*0.5 - 20.0, x))
    return x, y



########################################  this part is done by Mohammad Rafi Khan  #####################################
def distance_squared(x1,y1,x2,y2):
    dx, dy = x2-x1, y2-y1
    return dx*dx + dy*dy


########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_box(width, depth, height):
    x = width * 0.5; y = depth * 0.5; z = height * 0.5
    glBegin(GL_QUADS)
    glVertex3f(-x, -y,  z); glVertex3f( x, -y,  z); glVertex3f( x,  y,  z); glVertex3f(-x,  y,  z)
    glVertex3f(-x, -y, -z); glVertex3f(-x,  y, -z); glVertex3f( x,  y, -z); glVertex3f( x, -y, -z)
    glVertex3f( x, -y, -z); glVertex3f( x,  y, -z); glVertex3f( x,  y,  z); glVertex3f( x, -y,  z)
    glVertex3f(-x, -y, -z); glVertex3f(-x, -y,  z); glVertex3f(-x,  y,  z); glVertex3f(-x,  y, -z)
    glVertex3f(-x,  y, -z); glVertex3f(-x,  y,  z); glVertex3f( x,  y,  z); glVertex3f( x,  y, -z)
    glVertex3f(-x, -y, -z); glVertex3f( x, -y, -z); glVertex3f( x, -y,  z); glVertex3f(-x, -y,  z)
    glEnd()


########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_sphere(radius, slices=12, stacks=6):
    for i in range(stacks):
        lat0 = math.pi * (-0.5 + float(i) / stacks)
        z0 = radius * math.sin(lat0)
        zr0 = radius * math.cos(lat0)
        
        lat1 = math.pi * (-0.5 + float(i + 1) / stacks)
        z1 = radius * math.sin(lat1)
        zr1 = radius * math.cos(lat1)
        
        glBegin(GL_QUAD_STRIP)
        for j in range(slices + 1):
            lng = 2 * math.pi * float(j) / slices
            x = math.cos(lng)
            y = math.sin(lng)
            
            glVertex3f(x * zr0, y * zr0, z0)
            glVertex3f(x * zr1, y * zr1, z1)
        glEnd()



########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_road():
    glColor3f(0.18, 0.18, 0.18)
    glBegin(GL_QUADS)
    glVertex3f(-ROAD_LENGTH*0.5, -ROAD_WIDTH*0.5, 0.0)
    glVertex3f( ROAD_LENGTH*0.5, -ROAD_WIDTH*0.5, 0.0)
    glVertex3f( ROAD_LENGTH*0.5,  ROAD_WIDTH*0.5, 0.0)
    glVertex3f(-ROAD_LENGTH*0.5,  ROAD_WIDTH*0.5, 0.0)
    glEnd()

    glColor3f(0.95, 0.95, 0.95)
    edge_width = 8.0
    for side in (-1, 1):
        y = side * (ROAD_WIDTH*0.5 - edge_width*0.5)
        glBegin(GL_QUADS)
        glVertex3f(-ROAD_LENGTH*0.5, y - edge_width*0.5, 0.01)
        glVertex3f( ROAD_LENGTH*0.5, y - edge_width*0.5, 0.01)
        glVertex3f( ROAD_LENGTH*0.5, y + edge_width*0.5, 0.01)
        glVertex3f(-ROAD_LENGTH*0.5, y + edge_width*0.5, 0.01)
        glEnd()

    glColor3f(0.9, 0.8, 0.2)
    dash_length = 60.0; gap = 40.0; dash_width = 8.0
    x = -ROAD_LENGTH*0.5
    while x < ROAD_LENGTH*0.5:
        x2 = min(x + dash_length, ROAD_LENGTH*0.5)
        glBegin(GL_QUADS)
        glVertex3f(x,  -dash_width*0.5, 0.02)
        glVertex3f(x2, -dash_width*0.5, 0.02)
        glVertex3f(x2,  dash_width*0.5, 0.02)
        glVertex3f(x,   dash_width*0.5, 0.02)
        glEnd()
        x += dash_length + gap
########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_sword():
    glColor3f(0.38, 0.22, 0.08)
    draw_box(SWORD_WIDTH*2.5, SWORD_DEPTH*2, 4.0)
    glPushMatrix()
    glTranslatef(0, 0, SWORD_HEIGHT*0.5 + 2.0)
    glColor3f(0.85, 0.85, 0.92)
    draw_box(SWORD_WIDTH, SWORD_DEPTH, SWORD_HEIGHT)
    glPopMatrix()


########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_gun_model():
    glPushMatrix()
    glColor3f(0.3, 0.3, 0.3)
    glTranslatef(0.7, 0.0, 0.0)   
    draw_box(3.0, 0.4, 0.25)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.4, 0.2, 0.1)
    glTranslatef(-0.5, -0.5, 0.0)
    draw_box(0.5, 0.8, 0.25)
    glPopMatrix()


########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_gun_model_first_person():
    glPushMatrix()
    glRotatef(-5, 1, 0, 0)
    glRotatef(90, 0, 1, 0)
    glRotatef(90, 1, 0, 0)
    
    glPushMatrix()
    glColor3f(0.3, 0.3, 0.3)
    glTranslatef(0.7, 0.0, 0.0)   
    draw_box(3.0, 0.4, 0.25)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.4, 0.2, 0.1)
    glTranslatef(-0.5, -0.5, 0.0)
    draw_box(0.5, 0.8, 0.25)
    glPopMatrix()
    
    glPopMatrix()



########################################  this part is done by Lotifur Shabbir  #####################################
def draw_fireball(fireball_data):
    glColor3f(1.0, 0.5, 0.1)
    glPushMatrix()
    glTranslatef(fireball_data['x'], fireball_data['y'], 50)
    draw_box(12, 12, 12)
    glPopMatrix()

########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_player(moving_factor=0.0, hide_head=False):
    global walk_phase, attack_time, gun_selected, has_gun

    leg_angle = math.sin(walk_phase) * walk_amplitude * moving_factor
    arm_angle = -leg_angle * 0.6

    attack_addition = 0.0
    if attack_time >= 0.0 and not gun_selected:
        attack_progress = min(1.0, attack_time)
        attack_addition = -85.0 * math.sin(math.pi * attack_progress)

    hip_y_offset = TORSO_DEPTH * 0.3
    shoulder_y_position = TORSO_DEPTH * 0.5 + ARM_DEPTH * 0.5 + 2.0

    glPushMatrix()
    glTranslatef(0, hip_y_offset, HIP_Z)
    glRotatef(-leg_angle, 0, 1, 0)
    glTranslatef(0, 0, -LEG_HEIGHT * 0.5)
    glColor3f(*LEG2_COLOR)
    draw_box(LEG_WIDTH, LEG_DEPTH, LEG_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, +shoulder_y_position, SHOULDER_Z)
    glRotatef(arm_angle, 0, 1, 0)
    glTranslatef(0, 0, -ARM_HEIGHT * 0.5)
    glColor3f(*ARM_COLOR)
    draw_box(ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glColor3f(*TORSO_COLOR)
    glTranslatef(0, 0, HIP_Z + TORSO_HEIGHT * 0.5)
    draw_box(TORSO_WIDTH, TORSO_DEPTH, TORSO_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -hip_y_offset, HIP_Z)
    glRotatef(leg_angle, 0, 1, 0)
    glTranslatef(0, 0, -LEG_HEIGHT * 0.5)
    glColor3f(*LEG1_COLOR)
    draw_box(LEG_WIDTH, LEG_DEPTH, LEG_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -shoulder_y_position, SHOULDER_Z)
    if gun_selected and has_gun:
        glRotatef(135.0, 0.0, 1.0, 0.0)
        glRotatef(10.0, 1.0, 0.0, 0.0)
        glTranslatef(0.0, 0.0, -ARM_HEIGHT * 0.5)
        glColor3f(*ARM_COLOR)
        draw_box(ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT)

        glPushMatrix()
        glTranslatef(-ARM_WIDTH * 0.5 - 1.0, 0.0, -ARM_HEIGHT * 0.5)
        glScalef(6.0, 6.0, 6.0)
        draw_gun_model()
        glPopMatrix()

    else:
        glRotatef(arm_angle + attack_addition, 0.0, 1.0, 0.0)
        glTranslatef(0, 0, -ARM_HEIGHT * 0.5)
        glColor3f(*ARM_COLOR)
        draw_box(ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT)
        glPushMatrix()
        glTranslatef(0, 0, -ARM_HEIGHT * 0.5 - 2.0)
        glRotatef(90.0, 0.0, 1.0, 0.0)
        draw_sword()
        glPopMatrix()
    glPopMatrix()

    if not hide_head:
        glPushMatrix()
        glColor3f(*SKIN_COLOR)
        glTranslatef(0, 0, HEAD_Z)
        draw_box(HEAD_SIZE, HEAD_SIZE, HEAD_SIZE)
        glPopMatrix()




########################################  this part is done by Mohammad Rafi Khan  #####################################
def draw_first_person_weapon(moving_factor=0.0):
    global walk_phase, attack_time, gun_selected, has_gun
    leg_angle = math.sin(walk_phase) * walk_amplitude * moving_factor
    arm_angle = -leg_angle * 0.6
    shoulder_y_position = -(TORSO_DEPTH * 0.5 + ARM_DEPTH * 0.5 + 2.0)

    if gun_selected and has_gun:
        glPushMatrix()
        glTranslatef(player_x, player_y, 5.0)
        glTranslatef(0.0, shoulder_y_position, SHOULDER_Z)
        glRotatef(-90, 0.0, 1.0, 0.0)
        glRotatef(10.0, 1.0, 0.0, 0.0)
        glTranslatef(0.0, 0.0, -ARM_HEIGHT * 0.5)
        glColor3f(*ARM_COLOR)
        draw_box(ARM_WIDTH * 0.8, ARM_DEPTH * 0.8, ARM_HEIGHT)

        glPushMatrix()
        glTranslatef(-ARM_WIDTH * 0.5 + 8.0, 0, -ARM_HEIGHT * 0.5 - 7) 
        glScalef(15.0, 15.0, 15.0)
        draw_gun_model_first_person()
        glPopMatrix()
        glPopMatrix()

    else:
        attack_addition = 0.0
        if attack_time >= 0.0:
            attack_progress = min(1.0, attack_time)
            attack_addition = -85.0 * math.sin(math.pi * attack_progress)
        glPushMatrix()
        glTranslatef(player_x, player_y, 5.0)
        glTranslatef(0.0, shoulder_y_position, SHOULDER_Z)
        glRotatef(arm_angle + attack_addition, 0.0, 1.0, 0.0)
        glTranslatef(0.0, 0.0, -ARM_HEIGHT * 0.5)
        glColor3f(*ARM_COLOR)
        draw_box(ARM_WIDTH * 0.8, ARM_DEPTH * 0.8, ARM_HEIGHT)
        glPushMatrix()
        glTranslatef(0.0, 0.0, -ARM_HEIGHT * 0.5 - 2.0)
        glRotatef(90.0, 0.0, 1.0, 0.0)
        draw_sword()
        glPopMatrix()
        glPopMatrix()


########################################  this part is done by Lotifur Shabbir  #####################################
def draw_zombie(zombie_data, moving_factor=1.0):
    leg_angle = math.sin(zombie_data['phase']) * zombie_leg_amplitude * moving_factor
    arm_angle = zombie_arm_base + math.sin(zombie_data['phase']) * zombie_arm_sway
    head_pitch = math.sin(zombie_data['phase']) * zombie_head_bob
    torso_roll = math.sin(zombie_data['phase'] * 0.5) * zombie_torso_sway

    hip_y_offset = TORSO_DEPTH*0.3
    shoulder_y_position = TORSO_DEPTH*0.5 + ARM_DEPTH*0.5 + 2.0

    glPushMatrix()
    glTranslatef(0, hip_y_offset, HIP_Z)
    glRotatef(-leg_angle*0.6, 0, 1, 0)
    glTranslatef(0, 0, -LEG_HEIGHT*0.5)
    glColor3f(*ZOMBIE_LEG2_COLOR); draw_box(LEG_WIDTH, LEG_DEPTH, LEG_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -shoulder_y_position, SHOULDER_Z)
    glRotatef(arm_angle*0.85, 0, 1, 0)
    glTranslatef(0, 0, -ARM_HEIGHT*0.5)
    glColor3f(*ZOMBIE_ARM_COLOR); draw_box(ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 0, HIP_Z + TORSO_HEIGHT*0.5)
    glRotatef(torso_roll, 1, 0, 0)
    glColor3f(*ZOMBIE_TORSO_COLOR); draw_box(TORSO_WIDTH, TORSO_DEPTH, TORSO_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -hip_y_offset, HIP_Z)
    glRotatef(leg_angle*0.6, 0, 1, 0)
    glTranslatef(0, 0, -LEG_HEIGHT*0.5)
    glColor3f(*ZOMBIE_LEG1_COLOR); draw_box(LEG_WIDTH, LEG_DEPTH, LEG_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, shoulder_y_position, SHOULDER_Z)
    glRotatef(arm_angle, 0, 1, 0)
    glTranslatef(0, 0, -ARM_HEIGHT*0.5)
    glColor3f(*ZOMBIE_ARM_COLOR); draw_box(ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glColor3f(*ZOMBIE_SKIN_COLOR)
    glTranslatef(0, 0, HEAD_Z)
    glRotatef(head_pitch, 1, 0, 0)
    draw_box(HEAD_SIZE, HEAD_SIZE, HEAD_SIZE)
    glPopMatrix()


########################################  this part is done by Lotifur Shabbir  #####################################
def draw_boss(boss_data):
    leg_angle = math.sin(boss_data['phase']) * zombie_leg_amplitude
    arm_angle = zombie_arm_base + math.sin(boss_data['phase']) * zombie_arm_sway
    head_pitch = math.sin(boss_data['phase']) * zombie_head_bob
    torso_roll = math.sin(boss_data['phase'] * 0.5) * zombie_torso_sway

    hip_y_offset = TORSO_DEPTH*0.3
    shoulder_y_position = TORSO_DEPTH*0.5 + ARM_DEPTH*0.5 + 2.0

    glPushMatrix()
    glTranslatef(0, hip_y_offset, HIP_Z)
    glRotatef(-leg_angle*0.6, 0, 1, 0)
    glTranslatef(0, 0, -LEG_HEIGHT*0.5)
    glColor3f(*BOSS_COLOR); draw_box(LEG_WIDTH, LEG_DEPTH, LEG_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -shoulder_y_position, SHOULDER_Z)
    glRotatef(arm_angle*0.85, 0, 1, 0)
    glTranslatef(0, 0, -ARM_HEIGHT*0.5)
    glColor3f(*BOSS_COLOR); draw_box(ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 0, HIP_Z + TORSO_HEIGHT*0.5)
    glRotatef(torso_roll, 1, 0, 0)
    glColor3f(*BOSS_COLOR); draw_box(TORSO_WIDTH, TORSO_DEPTH, TORSO_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -hip_y_offset, HIP_Z)
    glRotatef(leg_angle*0.6, 0, 1, 0)
    glTranslatef(0, 0, -LEG_HEIGHT*0.5)
    glColor3f(*BOSS_COLOR); draw_box(LEG_WIDTH, LEG_DEPTH, LEG_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, shoulder_y_position, SHOULDER_Z)
    glRotatef(arm_angle, 0, 1, 0)
    glTranslatef(0, 0, -ARM_HEIGHT*0.5)
    glColor3f(*BOSS_COLOR); draw_box(ARM_WIDTH, ARM_DEPTH, ARM_HEIGHT)
    glPopMatrix()

    glPushMatrix()
    glColor3f(*BOSS_COLOR)
    glTranslatef(0, 0, HEAD_Z)
    glRotatef(head_pitch, 1, 0, 0)
    draw_box(HEAD_SIZE, HEAD_SIZE, HEAD_SIZE)
    glPopMatrix()


########################################  this part is done by Ittesum Joy  #####################################
def setup_camera():
    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    gluPerspective(FIELD_OF_VIEW, ASPECT_RATIO, NEAR_CLIP, FAR_CLIP)
    glMatrixMode(GL_MODELVIEW); glLoadIdentity()

    if view_mode == VIEW_THIRD_PERSON:
        camera_angle = player_angle + 180
        camera_offset_x = math.cos(math.radians(camera_angle)) * camera_distance
        camera_offset_y = math.sin(math.radians(camera_angle)) * camera_distance
        
        eye_x = player_x + camera_offset_x
        eye_y = player_y + camera_offset_y
        eye_z = HEAD_Z + camera_height - 50
        
        look_x = player_x + math.cos(math.radians(player_angle)) * 100.0
        look_y = player_y + math.sin(math.radians(player_angle)) * 100.0
        look_z = HEAD_Z
        
        gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, look_z, 0, 0, 1)
    else:
        eye_x, eye_y, eye_z = player_x, player_y, HEAD_Z
        look_x = player_x + math.cos(math.radians(player_angle)) * 100.0
        look_y = player_y + math.sin(math.radians(player_angle)) * 100.0
        gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, HEAD_Z, 0, 0, 1)



########################################  this part is done by Lotifur Shabbir  #####################################
def draw_text_2d(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glMatrixMode(GL_MODELVIEW); glPopMatrix()
    glMatrixMode(GL_PROJECTION); glPopMatrix()
    glMatrixMode(GL_MODELVIEW)





########################################  this part is done by Lotifur Shabbir  #####################################
def draw_hud():
    global player_health, player_health_max, ammo, has_gun, gun_selected, score, speed_boost
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()

    bar_width, bar_height = 280, 20
    x0, y0 = 30, WINDOW_HEIGHT - 40
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_QUADS)
    glVertex2f(x0, y0); glVertex2f(x0+bar_width, y0); glVertex2f(x0+bar_width, y0+bar_height); glVertex2f(x0, y0+bar_height)
    glEnd()
    health_ratio = max(0.0, min(1.0, player_health / float(player_health_max)))
    glColor3f(0.15, 0.8, 0.25)
    glBegin(GL_QUADS)
    glVertex2f(x0, y0)
    glVertex2f(x0+bar_width*health_ratio, y0)
    glVertex2f(x0+bar_width*health_ratio, y0+bar_height)
    glVertex2f(x0, y0+bar_height)
    glEnd()

    ammo_bar_width, ammo_bar_height = 120, 20
    ammo_x, ammo_y = 30, WINDOW_HEIGHT - 70
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_QUADS); glVertex2f(ammo_x, ammo_y); glVertex2f(ammo_x+ammo_bar_width, ammo_y); glVertex2f(ammo_x+ammo_bar_width, ammo_y+ammo_bar_height); glVertex2f(ammo_x, ammo_y+ammo_bar_height); glEnd()
    ammo_capacity = 20
    ammo_fill_ratio = min(1.0, (ammo if has_gun else 0)/float(ammo_capacity))
    glColor3f(0.6, 0.6, 0.95)
    glBegin(GL_QUADS) 
    glVertex2f(ammo_x, ammo_y) 
    glVertex2f(ammo_x+ammo_bar_width*ammo_fill_ratio, ammo_y) 
    glVertex2f(ammo_x+ammo_bar_width*ammo_fill_ratio, ammo_y+ammo_bar_height) 
    glVertex2f(ammo_x, ammo_y+ammo_bar_height); glEnd()
    glColor3f(1,1,1)
    draw_text_2d(WINDOW_WIDTH - 200, WINDOW_HEIGHT - 34, f"Score: {int(score)}")
    
    if speed_boost:
        draw_text_2d(WINDOW_WIDTH - 200, WINDOW_HEIGHT - 60, "SPEED BOOST!", GLUT_BITMAP_HELVETICA_12)

    if boss is not None:
        boss_bar_width, boss_bar_height = 300, 25
        boss_x, boss_y = WINDOW_WIDTH//2 - boss_bar_width//2, WINDOW_HEIGHT - 120
        glColor3f(0.3, 0.0, 0.0)
        glBegin(GL_QUADS)
        glVertex2f(boss_x, boss_y); glVertex2f(boss_x+boss_bar_width, boss_y); glVertex2f(boss_x+boss_bar_width, boss_y+boss_bar_height); glVertex2f(boss_x, boss_y+boss_bar_height)
        glEnd()
        boss_health_ratio = max(0.0, min(1.0, boss['hp'] / float(BOSS_HEALTH_POINTS)))
        glColor3f(0.8, 0.1, 0.1)
        glBegin(GL_QUADS)
        glVertex2f(boss_x, boss_y)
        glVertex2f(boss_x+boss_bar_width*boss_health_ratio, boss_y)
        glVertex2f(boss_x+boss_bar_width*boss_health_ratio, boss_y+boss_bar_height)
        glVertex2f(boss_x, boss_y+boss_bar_height)
        glEnd()
        glColor3f(1,1,1)
        draw_text_2d(boss_x + boss_bar_width//2 - 40, boss_y + boss_bar_height + 10, "BOSS")

    glMatrixMode(GL_MODELVIEW); glPopMatrix()
    glMatrixMode(GL_PROJECTION); glPopMatrix()
    glMatrixMode(GL_MODELVIEW)




########################################  this part is done by Lotifur Shabbir  #####################################
def draw_game_over():
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.6)
    glBegin(GL_QUADS)
    glVertex2f(0,0); glVertex2f(WINDOW_WIDTH,0); glVertex2f(WINDOW_WIDTH,WINDOW_HEIGHT); glVertex2f(0,WINDOW_HEIGHT)
    glEnd()
    glDisable(GL_BLEND)

    glColor3f(1, 1, 1)
    draw_text_2d(WINDOW_WIDTH/2 - 110, WINDOW_HEIGHT/2 + 40, "GAME OVER", GLUT_BITMAP_HELVETICA_18)
    draw_text_2d(WINDOW_WIDTH/2 - 140, WINDOW_HEIGHT/2,      "Press R to Restart", GLUT_BITMAP_HELVETICA_18)
    draw_text_2d(WINDOW_WIDTH/2 - 85,  WINDOW_HEIGHT/2 - 36, f"Score: {int(score)}", GLUT_BITMAP_HELVETICA_18)

    glMatrixMode(GL_MODELVIEW); glPopMatrix()
    glMatrixMode(GL_PROJECTION); glPopMatrix()
    glMatrixMode(GL_MODELVIEW)



########################################  this part is done by Ittesum Joy  #####################################
def keyboardListener(key, x, y):
    global view_mode, keys_pressed, gun_selected, has_gun, ammo, game_over, player_angle, speed_boost
    key_char = key.decode('utf-8').lower()
    if key_char == 'c':
        view_mode = VIEW_FIRST_PERSON if view_mode == VIEW_THIRD_PERSON else VIEW_THIRD_PERSON
    elif key_char in keys_pressed:
        keys_pressed[key_char] = True
    elif key_char == 'x':
        if has_gun:
            if ammo <= 0:
                gun_selected = False
            else:
                gun_selected = not gun_selected
    elif key_char == 'q':
        rotate_player(45)
    elif key_char == 'e':
        rotate_player(-45)
    elif key_char == 'r':
        reset_game()
    elif key_char == ' ':
        speed_boost = not speed_boost
    elif key_char == '\x1b':
        exit(0)



########################################  this part is done by Ittesum Joy  #####################################
def keyboardUpListener(key, x, y):
    key_char = key.decode('utf-8').lower()
    if key_char in keys_pressed: 
        keys_pressed[key_char] = False


########################################  this part is done by Ittesum Joy  #####################################
def specialKeyListener(key, x, y):
    global camera_distance
    if view_mode == VIEW_THIRD_PERSON:
        if key == GLUT_KEY_UP:   camera_distance = max(120.0, camera_distance - 30.0)
        elif key == GLUT_KEY_DOWN: camera_distance = min(400.0, camera_distance + 30.0)


########################################  this part is done by Ittesum Joy  #####################################
def specialKeyUpListener(key, x, y):
    pass


########################################  this part is done by Ittesum Joy  #####################################
def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        try_fire_or_swing()



########################################  this part is done by Ittesum Joy  #####################################
def rotate_player(degrees):
    global player_angle
    player_angle = (player_angle + degrees) % 360



########################################  this part is done by Ittesum Joy  #####################################
def try_fire_or_swing():
    global has_gun, gun_selected, ammo, fire_cooldown_time, attack_time, game_over
    if game_over: return
    if has_gun and gun_selected and ammo > 0:
        if fire_cooldown_time <= 0.0:
            spawn_bullet()
            ammo -= 1
            if ammo <= 0:
                gun_selected = False
            fire_cooldown_time = fire_cooldown
    else:
        if attack_time < 0.0:
            attack_time = 0.0
            swing_registered_ids.clear()


########################################  this part is done by Lotifur Shabbir  #####################################
def spawn_zombie():
    if len(zombies) >= max_zombies_alive: return
    x, y = random_position_on_road_end()
    zombies.append({'x': x, 'y': y, 'hp': ZOMBIE_HEALTH_POINTS, 'phase': random.uniform(0, 2*math.pi), 'counted': False})




########################################  this part is done by Lotifur Shabbir  #####################################
def spawn_boss():
    global boss
    if boss is not None: return
    x, y = random_position_on_road_end()
    boss = {
        'x': x, 'y': y, 'hp': BOSS_HEALTH_POINTS, 'phase': 0.0,
        'fire_timer': 1.0, 'moving': False
    }




########################################  this part is done by Ittesum Joy  #####################################
def spawn_initial_pickups():
    if gun_pickup['exists']:
        gun_pickup['x'], gun_pickup['y'] = random_position_on_road()



########################################  this part is done by Ittesum Joy  #####################################
def spawn_random_drop():
    drop_kind = random.choice(['ammo','health','health'])
    x, y = random_position_on_road()
    if drop_kind == 'ammo':
        ammo_pickups.append({'x': x, 'y': y, 'amount': random.randint(6, 10)})
    else:
        health_pickups.append({'x': x, 'y': y, 'amount': random.randint(20, 40)})




########################################  this part is done by Ittesum Joy  #####################################
def spawn_bullet():
    direction_x = math.cos(math.radians(player_angle))
    direction_y = math.sin(math.radians(player_angle))
    bullet_z = HEAD_Z - 10
    bullets.append({'x': player_x, 'y': player_y, 'z': bullet_z, 'dx': direction_x, 'dy': direction_y})




########################################  this part is done by Ittesum Joy, Lotifur Shabbir, Mohammad Rafi Khan  #####################################
def idle():
    global player_x, player_y, walk_phase, attack_time, last_time
    global fire_cooldown_time, next_zombie_spawn, next_drop_time, player_health, game_over

    current_time = time.time()
    delta_time = current_time - last_time
    last_time = current_time
    if delta_time > 0.1: delta_time = 0.1

    if game_over:
        glutPostRedisplay()
        return

    base_speed = player_speed * (1.5 if speed_boost else 1.0)
    movement = base_speed * delta_time
    
    direction_x = math.cos(math.radians(player_angle))
    direction_y = math.sin(math.radians(player_angle))
    side_x = -direction_y
    side_y = direction_x

    moving = False
    if keys_pressed['w']:
        player_x += direction_x * movement
        player_y += direction_y * movement
        moving = True
    if keys_pressed['s']:
        player_x -= direction_x * movement
        player_y -= direction_y * movement
        moving = True
    if keys_pressed['a']:
        player_x += side_x * movement
        player_y += side_y * movement
        moving = True
    if keys_pressed['d']:
        player_x -= side_x * movement
        player_y -= side_y * movement
        moving = True
        
    player_x, player_y = road_boundaries(player_x, player_y)

    if moving:
        walk_phase += walk_speed * delta_time * 2.0 * math.pi
        if walk_phase > 2.0 * math.pi: walk_phase -= 2.0 * math.pi

    if attack_time >= 0.0:
        attack_time += delta_time / attack_duration
        if attack_time >= 1.0:
            attack_time = -1.0
            swing_registered_ids.clear()
    if fire_cooldown_time > 0.0: fire_cooldown_time -= delta_time

    next_zombie_spawn -= delta_time
    if next_zombie_spawn <= 0.0:
        spawn_zombie()
        next_zombie_spawn = random.uniform(*zombie_spawn_interval)

    if boss is None and score >= 50:
        spawn_boss()

    next_drop_time -= delta_time
    if next_drop_time <= 0.0:
        spawn_random_drop()
        next_drop_time = random.uniform(*drop_interval)

    if gun_pickup['exists'] and ('x' not in gun_pickup or gun_pickup['x'] is None):
        spawn_initial_pickups()

    update_zombies(delta_time)
    update_bullets(delta_time)
    update_boss(delta_time)
    check_pickups()

    if player_health <= 0:
        player_health = 0
        set_game_over()

    glutPostRedisplay()



########################################  this part is done by Lotifur Shabbir  #####################################
def update_zombies(delta_time):
    global player_health
    for zombie_data in zombies:
        dx, dy = player_x - zombie_data['x'], player_y - zombie_data['y']
        distance = math.hypot(dx, dy)
        step = zombie_speed * delta_time
        if distance > 4.0:
            if distance < step: step = distance
            if distance > 0.0001:
                zombie_data['x'] += (dx/distance)*step
                zombie_data['y'] += (dy/distance)*step
        zombie_data['x'], zombie_data['y'] = road_boundaries(zombie_data['x'], zombie_data['y'])

        zombie_data['phase'] += (zombie_walk_speed * delta_time * 2.0 * math.pi)
        if zombie_data['phase'] > 2.0 * math.pi: zombie_data['phase'] -= 2.0 * math.pi

        if distance_squared(player_x, player_y, zombie_data['x'], zombie_data['y']) <= zombie_touch_range*zombie_touch_range:
            player_health -= zombie_touch_damage_per_second * delta_time
            if player_health < 0: player_health = 0

        try_sword_hit(zombie_data)

    zombies[:] = [zombie_data for zombie_data in zombies if zombie_data['hp'] > 0]



########################################  this part is done by Lotifur Shabbir  #####################################
def update_boss(delta_time):
    global boss, player_health, score
    if boss is None:
        return
    
    boss['phase'] += delta_time * 2.0
    
    if boss['hp'] <= 0:
        score += 50
        boss = None
        return
    
    if boss['hp'] <= 0.2 * BOSS_HEALTH_POINTS:
        boss['moving'] = True
    
    if not boss['moving']:
        boss['fire_timer'] -= delta_time
        if boss['fire_timer'] <= 0.0:
            dx = player_x - boss['x']
            dy = player_y - boss['y']
            distance = math.hypot(dx, dy)
            if distance > 0:
                fireballs.append({
                    'x': boss['x'], 'y': boss['y'],
                    'dx': dx/distance, 'dy': dy/distance
                })
            boss['fire_timer'] = 1.0
    else:
        dx = player_x - boss['x']
        dy = player_y - boss['y']
        distance = math.hypot(dx, dy)
        step = 40 * delta_time
        if distance > 4.0:
            boss['x'] += (dx/distance) * step
            boss['y'] += (dy/distance) * step
    
    to_remove = []
    for fireball_data in fireballs:
        fireball_data['x'] += fireball_data['dx'] * fireball_speed * delta_time
        fireball_data['y'] += fireball_data['dy'] * fireball_speed * delta_time
        
        if distance_squared(fireball_data['x'], fireball_data['y'], player_x, player_y) <= 20*20:
            player_health -= 20
            to_remove.append(fireball_data)
        
        if (fireball_data['x'] < -ROAD_LENGTH*0.6 or fireball_data['x'] > ROAD_LENGTH*0.6 or
            fireball_data['y'] < -ROAD_WIDTH*0.6 or fireball_data['y'] > ROAD_WIDTH*0.6):
            to_remove.append(fireball_data)
    
    for fireball_data in to_remove:
        if fireball_data in fireballs:
            fireballs.remove(fireball_data)



########################################  this part is done by Mohammad Rafi Khan  #####################################
def try_sword_hit(zombie_data):
    if attack_time < 0.0: return
    if not (0.15 <= attack_time <= 0.65): return
    zombie_id = id(zombie_data)
    if zombie_id in swing_registered_ids: return

    dx = zombie_data['x'] - player_x
    dy = abs(zombie_data['y'] - player_y)
    if dx >= -8.0 and dx <= 70.0 and dy <= 26.0:
        apply_damage_to_zombie(zombie_data, 1)
        swing_registered_ids.add(zombie_id)


########################################  this part is done by Ittesum Joy  #####################################
def update_bullets(delta_time):
    global score
    to_remove = []
    for bullet_data in bullets:
        bullet_data['x'] += bullet_data['dx'] * bullet_speed * delta_time
        bullet_data['y'] += bullet_data['dy'] * bullet_speed * delta_time
        
        if (bullet_data['x'] > ROAD_LENGTH*0.5 + 20.0 or bullet_data['x'] < -ROAD_LENGTH*0.5 - 20.0 or
            bullet_data['y'] > ROAD_WIDTH*0.5 + 20.0 or bullet_data['y'] < -ROAD_WIDTH*0.5 - 20.0):
            to_remove.append(bullet_data)
            continue
            
        hit = False
        for zombie_data in zombies:
            if distance_squared(bullet_data['x'], bullet_data['y'], zombie_data['x'], zombie_data['y']) <= (18.0*18.0):
                apply_damage_to_zombie(zombie_data, BULLET_DAMAGE)
                hit = True
                break
        
        if boss and distance_squared(bullet_data['x'], bullet_data['y'], boss['x'], boss['y']) <= (40.0*40.0):
            boss['hp'] -= BULLET_DAMAGE
            hit = True
            
        if hit: to_remove.append(bullet_data)
        
    for bullet_data in to_remove:
        if bullet_data in bullets: bullets.remove(bullet_data)

########################################  this part is done by Ittesum Joy  #####################################
def apply_damage_to_zombie(zombie_data, damage):
    global score
    if zombie_data['hp'] <= 0: return
    zombie_data['hp'] -= damage
    if zombie_data['hp'] <= 0 and not zombie_data['counted']:
        score += 10
        zombie_data['counted'] = True




########################################  this part is done by Ittesum Joy  #####################################
def check_pickups():
    global has_gun, gun_selected, ammo, player_health
    if gun_pickup['exists']:
        if distance_squared(player_x, player_y, gun_pickup['x'], gun_pickup['y']) <= (20.0*20.0):
            has_gun = True
            gun_selected = True
            ammo += random.randint(8,12)
            gun_pickup['exists'] = False

    keep = []
    for pickup_data in ammo_pickups:
        if distance_squared(player_x, player_y, pickup_data['x'], pickup_data['y']) <= (20.0*20.0):
            ammo += pickup_data['amount']
        else:
            keep.append(pickup_data)
    ammo_pickups[:] = keep

    keep = []
    for pickup_data in health_pickups:
        if distance_squared(player_x, player_y, pickup_data['x'], pickup_data['y']) <= (20.0*20.0):
            player_health = min(player_health_max, player_health + pickup_data['amount'])
        else:
            keep.append(pickup_data)
    health_pickups[:] = keep


########################################  this part is done by Ittesum Joy  #####################################
def draw_pickup(x, y, pickup_kind='ammo'):
    glPushMatrix()
    glTranslatef(x, y, 10.0)
    if pickup_kind == 'gun':
        glScalef(6.0, 6.0, 6.0)
        draw_gun_model()
    elif pickup_kind == 'ammo':
        glColor3f(*PICKUP_AMMO_COLOR)
        draw_box(12, 12, 8)
    else:
        glColor3f(*PICKUP_HEALTH_COLOR)
        draw_sphere(8)
    glPopMatrix()



########################################  this part is done by Ittesum Joy, Lotifur Shabbir, Mohammad Rafi Khan  #####################################
def showScreen():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glClearColor(0.6, 0.8, 1.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    setup_camera()

    moving_factor = 1.0 if any(keys_pressed.values()) else 0.0

    draw_road()
    if gun_pickup['exists']:
        draw_pickup(gun_pickup['x'], gun_pickup['y'], pickup_kind='gun')
    for pickup_data in ammo_pickups:
        draw_pickup(pickup_data['x'], pickup_data['y'], pickup_kind='ammo')
    for pickup_data in health_pickups:
        draw_pickup(pickup_data['x'], pickup_data['y'], pickup_kind='health')

    actors = []
    for zombie_data in zombies:
        actors.append(('zombie', zombie_data['x'], zombie_data['y'], zombie_data))
    actors.append(('player', player_x, player_y, None))
    if boss:
        actors.append(('boss', boss['x'], boss['y'], boss))
    
    if view_mode == VIEW_THIRD_PERSON:
        camera_angle = player_angle + 180
        camera_x = player_x + math.cos(math.radians(camera_angle)) * camera_distance
        camera_y = player_y + math.sin(math.radians(camera_angle)) * camera_distance
        actors.sort(key=lambda t: distance_squared(t[1], t[2], camera_x, camera_y), reverse=True)
    else:
        actors.sort(key=lambda t: distance_squared(t[1], t[2], player_x, player_y), reverse=True)

    for actor_type, x, y, object_data in actors:
        glPushMatrix()
        glTranslatef(x, y, 0.0)
        
        if actor_type == 'zombie':
            draw_zombie(object_data, moving_factor=1.0)
        elif actor_type == 'boss':
            glScalef(3, 3, 3)
            draw_boss(object_data)
        elif actor_type == 'player':
            if view_mode == VIEW_THIRD_PERSON:
                glRotatef(player_angle, 0, 0, 1)
                draw_player(moving_factor=moving_factor, hide_head=False)
        glPopMatrix()

    for bullet_data in bullets:
        glPushMatrix()
        glTranslatef(bullet_data['x'], bullet_data['y'], bullet_data.get('z', 60))
        glColor3f(0.95, 0.95, 0.95)
        draw_box(8, 3, 2)
        glPopMatrix()

    for fireball_data in fireballs:
        draw_fireball(fireball_data)

    if view_mode == VIEW_FIRST_PERSON:
        draw_first_person_weapon(moving_factor=moving_factor)

    draw_hud()

    if game_over:
        draw_game_over()

    glutSwapBuffers()



########################################  this part is done by Ittesum Joy  #####################################
def set_game_over():
    global game_over
    game_over = True


########################################  this part is done by Ittesum Joy  #####################################
def reset_game():
    global player_x, player_y, player_angle, player_health, walk_phase, attack_time, swing_registered_ids
    global has_gun, gun_selected, ammo, fire_cooldown_time, speed_boost
    global zombies, next_zombie_spawn, bullets, gun_pickup, ammo_pickups, health_pickups
    global next_drop_time, score, game_over, view_mode, camera_distance
    global boss, fireballs

    player_x = -ROAD_LENGTH * 0.45
    player_y = 0.0
    player_angle = 0.0
    player_health = player_health_max
    walk_phase = 0.0
    attack_time = -1.0
    swing_registered_ids.clear()
    speed_boost = False

    has_gun = False
    gun_selected = False
    ammo = 0
    fire_cooldown_time = 0.0

    zombies = []
    next_zombie_spawn = 3.0
    bullets = []
    gun_pickup = {'exists': True, 'x': 0.0, 'y': 0.0}
    ammo_pickups = []
    health_pickups = []
    spawn_initial_pickups()

    boss = None
    fireballs = []

    next_drop_time = 4.0

    score = 0
    game_over = False

    view_mode = VIEW_THIRD_PERSON
    camera_distance = 200.0



def main():
    global last_time
    last_time = time.time()
    random.seed(int(last_time*1000) & 0xffffffff)

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Zombie Shooter - You won't servive long")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutKeyboardUpFunc(keyboardUpListener)
    glutSpecialFunc(specialKeyListener)
    glutSpecialUpFunc(specialKeyUpListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    spawn_initial_pickups()

    glutMainLoop()

if __name__ == "__main__":
    main()