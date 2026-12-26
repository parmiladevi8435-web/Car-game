from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, Ellipse, Triangle
from kivy.clock import Clock
import math, random

L = 300
ROWS = 70

class Game(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.steer = 0
        self.steer_target = 0
        self.brake = False
        self.hit_timer = 0
        self.frame = 0
        self.fly_timer = 0
        self.fly_used = 0
        self.reset()
        Clock.schedule_interval(self.update, 1 / 40)

    def reset(self):
        self.zpos = 0
        self.speed = 0
        self.px = 0
        self.score = 0
        self.enemies = []
        for i in range(7):
            self.enemies.append([
                40 + i * 40,
                random.choice([-0.55, 0, 0.55]),
                (random.random(), random.random(), random.random())])

    def charges(self):
        return int(self.score // 100) - self.fly_used

    def use_fly(self, btn):
        if self.charges() > 0 and self.fly_timer <= 0:
            self.fly_used += 1
            self.fly_timer = 2.6

    def on_touch_down(self, t):
        self.touch(t)

    def on_touch_move(self, t):
        self.touch(t)

    def on_touch_up(self, t):
        self.steer_target = 0
        self.brake = False

    def touch(self, t):
        if t.y < self.height * 0.18:
            if self.width * 0.35 < t.x < self.width * 0.65:
                self.brake = True
                self.steer_target = 0
                return
        self.brake = False
        rel = (t.x - self.width / 2) / (self.width / 2)
        if abs(rel) < 0.12:
            self.steer_target = 0
        else:
            self.steer_target = max(-1, min(1, rel * 1.4))

    def curve_at(self, p):
        return math.sin(p * 0.015) * 0.45

    def fly_height(self):
        if self.fly_timer <= 0:
            return 0
        p = 1 - self.fly_timer / 2.6
        return math.sin(p * math.pi)

    def update(self, dt):
        self.steer += (self.steer_target - self.steer) * min(1, 6 * dt)
        self.fly_timer = max(0, self.fly_timer - dt)

        if self.fly_timer > 0:
            target = 52
        elif self.brake:
            target = 8
        elif abs(self.px) > 1.05:
            target = 15
        else:
            target = 38
        rate = 0.35 if target > self.speed else 1.2
        self.speed += (target - self.speed) * min(1, rate * dt)

        self.zpos = (self.zpos + self.speed * dt) % L
        grip = 0.25 + self.speed / 90
        self.px += self.steer * dt * grip
        self.px -= self.curve_at(self.zpos) * self.speed * dt * 0.008
        self.px = max(-1.5, min(1.5, self.px))
        self.score += self.speed * dt * 0.1
        self.hit_timer = max(0, self.hit_timer - dt)

        for e in self.enemies:
            e[0] = (e[0] + 11 * dt) % L
            d = 1 + ((e[0] - self.zpos) % L) * 0.1
            if d < 1.25 and abs(e[1] - self.px) < 0.32:
                if self.fly_height() > 0.35:
                    pass
                elif self.hit_timer <= 0:
                    self.speed = self.speed * 0.35
                    self.hit_timer = 1.5
                    e[0] = (self.zpos + random.uniform(120, 260)) % L
                    e[1] = random.choice([-0.55, 0, 0.55])
        self.draw()

        self.frame += 1
        if self.frame % 10 == 0:
            if hasattr(self, "label"):
                self.label.text = ("Speed %d    Score %d"
                                   % (int(self.speed * 3),
                                      int(self.score)))
            if hasattr(self, "fly_btn"):
                n = self.charges()
                self.fly_btn.text = "UDAN x%d" % n
                if n > 0 and self.fly_timer <= 0:
                    self.fly_btn.background_color = (0.1, 0.7, 1, 1)
                else:
                    self.fly_btn.background_color = (0.4, 0.4, 0.4, 1)

    def road_cx(self, w, t, d):
        return (w / 2
                + self.curve_at(self.zpos + d * 10)
                * (1 - t) ** 2 * w * 0.45
                - self.px * w * 0.45 * t)

    def draw_car(self, x, y, cw, col):
        ch = cw * 0.62
        Color(0, 0, 0)
        Rectangle(pos=(x - cw * 0.52, y), size=(cw * 0.16, ch * 0.4))
        Rectangle(pos=(x + cw * 0.36, y), size=(cw * 0.16, ch * 0.4))
        Color(*col)
        Rectangle(pos=(x - cw / 2, y + ch * 0.15), size=(cw, ch * 0.75))
        Rectangle(pos=(x - cw * 0.36, y + ch * 0.85),
                  size=(cw * 0.72, ch * 0.4))
        Color(0.65, 0.85, 1)
        Rectangle(pos=(x - cw * 0.28, y + ch * 0.92),
                  size=(cw * 0.56, ch * 0.26))
        Color(1, 0.2, 0.2)
        Rectangle(pos=(x - cw * 0.46, y + ch * 0.35),
                  size=(cw * 0.18, ch * 0.14))
        Rectangle(pos=(x + cw * 0.28, y + ch * 0.35),
                  size=(cw * 0.18, ch * 0.14))

    def draw(self):
        w, h = self.size
        hor = h * 0.52
        self.canvas.clear()
        with self.canvas:
            Color(0.45, 0.75, 0.95)
            Rectangle(pos=(0, hor), size=(w, h - hor))
            Color(1, 0.92, 0.45)
            Ellipse(pos=(w * 0.78, h * 0.82), size=(w * 0.13, w * 0.13))
            Color(0.55, 0.6, 0.72)
            Rectangle(pos=(0, hor), size=(w * 0.3, h * 0.07))
            Rectangle(pos=(w * 0.62, hor), size=(w * 0.38, h * 0.1))

            rh = hor / ROWS + 1
            for i in range(ROWS):
                t = (i + 1) / ROWS
                y = hor * (1 - t)
                d = 1 / (t + 0.05)
                stripe = int(d * 1.5 + self.zpos * 0.4) % 2
                half = w * 0.45 * t
                cx = self.road_cx(w, t, d)
                if stripe:
                    Color(0.12, 0.58, 0.16)
                else:
                    Color(0.1, 0.5, 0.14)
                Rectangle(pos=(0, y), size=(w, rh))
                if stripe:
                    Color(0.9, 0.12, 0.12)
                else:
                    Color(0.95, 0.95, 0.95)
                Rectangle(pos=(cx - half * 1.07, y),
                          size=(half * 2.14, rh))
                if stripe:
                    Color(0.32, 0.32, 0.34)
                else:
                    Color(0.36, 0.36, 0.38)
                Rectangle(pos=(cx - half, y), size=(half * 2, rh))
                if stripe:
                    Color(1, 1, 1)
                    for lx in (-0.34, 0.34):
                        Rectangle(
                            pos=(cx + lx * half - half * 0.015, y),
                            size=(half * 0.03, rh))
                if i % 9 == 0 and t > 0.15:
                    ts = half * 0.28
                    Color(0.05, 0.4, 0.1)
                    Ellipse(pos=(cx - half * 1.45 - ts / 2, y),
                            size=(ts, ts * 1.3))
                    Ellipse(pos=(cx + half * 1.45 - ts / 2, y),
                            size=(ts, ts * 1.3))

            vis = []
            for ez, ex, col in self.enemies:
                d = 1 + ((ez - self.zpos) % L) * 0.1
                t = 1 / d - 0.05
                if 0.03 < t < 1:
                    vis.append((t, ex, col))
            for t, ex, col in sorted(vis):
                half = w * 0.45 * t
                cx = self.road_cx(w, t, 1 / (t + 0.05))
                self.draw_car(cx + ex * half, hor * (1 - t),
                              half * 0.42, col)

            cw = w * 0.17
            x = w / 2 + self.steer * 10
            lift = self.fly_height() * h * 0.22
            base_y = h * 0.05
            car_y = base_y + lift

            # Neeche parchhaai, car upar jayegi to chhoti hogi
            sw = cw * (1 - self.fly_height() * 0.45)
            Color(0, 0, 0, 0.35)
            Ellipse(pos=(x - sw / 2, base_y - 6), size=(sw, 14))

            # Thruster ki aag
            if self.fly_timer > 0:
                for dx in (-cw * 0.32, cw * 0.32):
                    flame = h * (0.07 + random.random() * 0.06)
                    Color(1, 0.45, 0)
                    Triangle(points=[
                        x + dx - cw * 0.11, car_y + 4,
                        x + dx + cw * 0.11, car_y + 4,
                        x + dx, car_y - flame])
                    Color(1, 0.85, 0.2)
                    Triangle(points=[
                        x + dx - cw * 0.06, car_y + 4,
                        x + dx + cw * 0.06, car_y + 4,
                        x + dx, car_y - flame * 0.6])

            if self.hit_timer > 1.2:
                self.draw_car(x, car_y, cw, (1, 0.6, 0))
            else:
                self.draw_car(x, car_y, cw, (0.9, 0.05, 0.05))

            if self.brake:
                Color(1, 0, 0, 0.55)
            else:
                Color(0, 0, 0, 0.25)
            Rectangle(pos=(w * 0.35, 0), size=(w * 0.3, h * 0.07))

class CarApp(App):
    def build(self):
        root = FloatLayout()
        game = Game(size_hint=(1, 1))
        label = Label(text="Speed 0    Score 0",
                      size_hint=(1, 0.08),
                      pos_hint={"x": 0, "top": 1},
                      font_size="22sp", color=(0, 0, 0, 1))
        brake = Label(text="BRAKE",
                      size_hint=(0.3, 0.07),
                      pos_hint={"x": 0.35, "y": 0},
                      font_size="16sp", color=(1, 1, 1, 1))
        fly_btn = Button(text="UDAN x0",
                         size_hint=(0.26, 0.09),
                         pos_hint={"right": 0.98, "y": 0.02},
                         font_size="18sp",
                         background_color=(0.4, 0.4, 0.4, 1))
        fly_btn.bind(on_press=game.use_fly)
        game.label = label
        game.fly_btn = fly_btn
        root.add_widget(game)
        root.add_widget(label)
        root.add_widget(brake)
        root.add_widget(fly_btn)
        return root

CarApp().run()