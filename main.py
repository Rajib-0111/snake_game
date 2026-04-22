from ursina import *
from random import randint
app = Ursina()
camera.position = (0, 20, 0)
camera.rotation_x = 90
direction = (0,0,0)
timer = 0
mydelay = 0.5
size = 15
half = size / 2
thickness = 0.5
gameover  = False
score = 0
body = []
oldpos = []

window.title = "Snake"
window.size = (900,900)
window.color = color.black
window.fps_counter.enabled = False
window.entity_counter.enabled = False
window.collider_counter.enabled = False
window.exit_button.enabled = False
window.borderless = True
world = Entity()

bgm = Audio(('arcade_bgm.wav'), volume = 0.3, loop=True)
eat_sound = Audio(('arcade_eat.wav'), autoplay=False)
die_sound = Audio(('arcade_die.wav'), volume=0.5, autoplay=False)

score_text = Text(
  text= f'Score - {score}', 
  position = (0.6,0.5)
)

game_over_text = Text(
  color = color.red,
  position = (0,0),
  origin = (0,0),
)

start_btn = Button(
  text = 'Start',
  scale = (0.075,0.04),
  texture= ("wall.jpg"),
  color=color.white
)

quit_btn = Button(
  text = 'Quit',
  scale = (0.075,0.04),
  texture= ("wall.jpg"),
  color=color.white,
  position = (0,-0.05)
)

replay_btn = Button(
  text = 'Replay',
  scale = (0.075,0.04),
  texture= ("wall.jpg"),
  color=color.white,
  position = (0,-0.06)
)

snake = Entity(
  parent = world,
  model = 'quad',
  scale = (0.4),
  position = (0,0,0),
  texture=('snakehead.jpg'),
  rotation_x=90
)

food = Entity(
  parent = world,
  model='sphere',
  scale = 0.4,
  position = (randint(1,int(half-2)), 0, randint(1,int(half-2))),
  texture=('food.jpg'),
)

top = Entity(
  parent = world,
  model='quad',
  scale=(size, 1, thickness),
  position=(0,0,half),
  texture=('wall.jpg'),
  rotation_x=90
)

bottom = Entity(
  parent = world,
  model='quad',
  scale=(size, 1, thickness),
  position=(0,0,-half),
  texture= ("wall.jpg"),
  rotation_x=90
)

left = Entity(
  parent = world,
  model='cube',
  scale=(thickness,1,size),
  position=(-half,0,0),
  texture= ("wall.jpg")
)

right = Entity(
  parent = world,
  model='cube',
  scale=(thickness,1,size),
  position=(half,0,0),
  texture= ("wall.jpg")
)

logo = Entity(
  parent=camera.ui,
  model='quad',
  texture=('heading.png'),
  scale=(0.7,0.25),
  y=0.25
)

watermark = Text(
  text='Created by Rajib',
  origin=(0,0),
  position=(0.55, -0.45),
  scale=0.75,
  color=color.rgba(255,255,255,120)  
)

controls = Text(
  text='W - UP\nA - LEFT\nS - DOWN\nD - RIGHT',
  origin=(0,0),
  position=(-0.55, -0.45),
  scale=0.75,
  color=color.rgba(255,255,255,120)  
)

score_text.enabled = False
replay_btn.enabled = False
snake.enabled = False
top.enabled = False
bottom.enabled = False
left.enabled = False
right.enabled = False
food.enabled = False
game_over_text.enabled = False

def delete():
  global world, game_over_text, replay_btn, gameover, quit_btn
  world.enabled = False
  score_text.enabled = False
  game_over_text.enabled = True
  replay_btn.enabled = True
  quit_btn.enabled = True
  quit_btn.position = (0,-0.15)
  game_over_text.text = f'Game Over\nYour Score - {score}'
  return

def start_game():
  global food, left, right, top, bottom, snake, food, score_text, quit_btn, logo, controls
  controls.enabled = False
  score_text.enabled = True
  start_btn.enabled = False
  snake.enabled = True
  top.enabled = True
  bottom.enabled = True
  left.enabled = True
  right.enabled = True
  food.enabled = True
  quit_btn.enabled = False
  logo.enabled = False
  watermark.enabled = False
def reset_game():
  global score, gameover, mydelay, direction, timer, body, score_text, bgm, logo, quit_btn
  score = 0
  timer = 0
  mydelay = 0.5
  gameover = False
  direction = (0,0,0)
  snake.position = (0,0,0)
  for part in body:
    destroy(part)
  body.clear()
  food.position = (
    randint(1,int(half-2)),
    0,
    randint(1,int(half-2))
  )
  score_text.enabled = True
  score_text.text = f"Score - {score}"
  world.enabled = True
  game_over_text.enabled = False
  replay_btn.enabled = False
  quit_btn.enabled = False
  bgm.stop()
  bgm = Audio(('arcade_bgm.wav'), volume=0.3, loop=True)
def quit_game():
  application.quit()


start_btn.on_click = start_game
quit_btn.on_click = quit_game
replay_btn.on_click = reset_game

def generate_food_loc(oldpos, oldfoodpos):
  while(True):
    gen = (randint(1,int(half-2)), 0, randint(1,int(half-2)))
    if gen == oldfoodpos:
      continue
    isfound = False
    for locs in oldpos:
      if gen == locs:
        isfound = True
        break
    if not isfound:
      return gen
def update():
  global timer, gameover, food, body, oldpos, score, mydelay, score_text, snake, game_over_text, top, bottom, left, right, replay_btn
  if gameover:
    delete()
    return
  timer += time.dt
  if timer >= mydelay:
    #storing old positions
    oldpos = [snake.position]
    for part in body:
      oldpos.append(part.position)
    
    #giving bodyparts follow pos
    for i in range(len(body)):
      body[i].position = oldpos[i]

    #move the head
    snake.position += direction

    #food eat
    if snake.position == food.position:
      food.position = generate_food_loc(oldpos, food.position)
      newpart = Entity(
        parent = world,
        model = 'quad',
        scale = 0.3,
        position = oldpos[-1],
        texture=('snakebody.jpg'),
        rotation_x=90
      )
      body.append(newpart)
      score += 1
      score_text.text = f'Score - {score}'
      if score % 5 == 0 and mydelay > 0.15:
        mydelay -=0.05
      eat_sound.play()

    #die scenes
    if abs(snake.position.x) >= int(half) or abs(snake.position.z) >= int(half):
      gameover = True
      die_sound.play()
      bgm.pause()
    for i in range(1,len(oldpos)):
      if snake.position == oldpos[i]:
        gameover = True
        die_sound.play()
        bgm.pause()
    timer = 0

def input(key):
  global direction
  if key == 'w' and direction != (0,0,-1):
    direction = (0,0,1)
  if key == 'a' and direction != (1,0,0):
    direction = (-1,0,0)
  if key == 's' and direction != (0,0,1):
    direction = (0,0,-1)
  if key == 'd' and direction != (-1,0,0):
    direction = (1,0,0)
app.run()