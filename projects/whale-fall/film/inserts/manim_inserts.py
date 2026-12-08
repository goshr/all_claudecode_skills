"""Manim (3b1b/manim, manimgl) inserts for the whale-fall film. Timings are locked to the narrator's words.
Render: xvfb-run -a manimgl manim_inserts.py TwoThousandYears -w --uhd --fps 30"""
from manimlib import *

NAVY = "#05101A"; AMBER = "#FFC24A"; ICE = "#BFE3EE"; WHITE = "#FFFFFF"; RED = "#FF4A3A"

class TwoThousandYears(Scene):
    """Shot 27 (8.1 s). Words: 'patch of mud' 1.98, 'two thousand years' 4.06, 'worth of food' 5.36, 'the day it lands' 6.30."""
    def construct(self):
        self.camera.background_rgba = list(color_to_rgba(NAVY))
        title = Text("FOOD REACHING ONE PATCH OF SEAFLOOR", font="DejaVu Sans", weight=BOLD).scale(.7).set_color(ICE).to_edge(UP, buff=.6)
        self.play(FadeIn(title, shift=DOWN * .2), run_time=.8)
        # one year: a single square
        one = Square(.32).set_fill(AMBER, 1).set_stroke(width=0).move_to(LEFT * 5.2 + DOWN * .3)
        one_lbl = Text("1 NORMAL YEAR", font="DejaVu Sans", weight=BOLD).scale(.42).set_color(WHITE).next_to(one, DOWN, buff=.35)
        self.play(GrowFromCenter(one), FadeIn(one_lbl), run_time=.8)
        self.wait(1.98 - 1.6)
        patch = SurroundingRectangle(one, buff=.12).set_stroke(ICE, 3)
        self.play(ShowCreation(patch), run_time=.5)
        self.wait(4.06 - 2.48)
        # 2,000 squares (40 x 50) fill as the narrator says 'two thousand years'
        grid = VGroup(*[Square(.105).set_fill(AMBER, 1).set_stroke(width=0) for _ in range(2000)])
        grid.arrange_in_grid(40, 50, buff=.03).move_to(RIGHT * 1.9 + DOWN * .45)
        counter = Integer(1).scale(1.4).set_color(AMBER).next_to(grid, UP, buff=.25).shift(LEFT * 1.2)
        yrs = Text("YEARS", font="DejaVu Sans", weight=BOLD).scale(.6).set_color(WHITE).next_to(counter, RIGHT, buff=.25)
        self.add(counter, yrs)
        self.play(LaggedStart(*[FadeIn(s, scale=.3) for s in grid], lag_ratio=.0018), ChangeDecimalToValue(counter, 2000),
                  UpdateFromFunc(yrs, lambda m: m.next_to(counter, RIGHT, buff=.25)), run_time=2.2)
        lbl = Text("THE DAY IT LANDS", font="DejaVu Sans", weight=BOLD).scale(.55).set_color(RED).next_to(yrs, RIGHT, buff=.45).align_to(yrs, DOWN)
        self.wait(6.30 - 6.26 if 6.30 > 6.26 else 0)
        self.play(FadeIn(lbl, shift=UP * .2), run_time=.5)
        self.wait(1.3)

class WhalingCut(Scene):
    """Shot 125 (7.3 s). Words: 'two thirds' 2.84, 'ninety percent' 5.38."""
    def construct(self):
        self.camera.background_rgba = list(color_to_rgba(NAVY))
        title = Text("GREAT WHALES LEFT AFTER COMMERCIAL WHALING", font="DejaVu Sans", weight=BOLD).scale(.6).set_color(ICE).to_edge(UP, buff=.6)
        def whale():
            # whale icon: blunt head, tail stock curving UP into a wide horizontal crescent fluke
            c = "#6C8EA4"
            P = lambda x, y: RIGHT * x + UP * y
            body = Polygon(P(.82, 0), P(.78, .12), P(.6, .2), P(.2, .24), P(-.25, .17), P(-.6, .14), P(-.74, .3), P(-.82, .3),
                           P(-.74, .08), P(-.4, -.05), P(0, -.16), P(.5, -.15), P(.76, -.08)).set_fill(c, 1).set_stroke(WHITE, 1.5)
            fluke = Polygon(P(-.78, .28), P(-.6, .36), P(-.46, .48), P(-.68, .44), P(-.78, .38), P(-.88, .44), P(-1.1, .48),
                            P(-.96, .36)).set_fill(c, 1).set_stroke(WHITE, 1.5)
            fin = Polygon(P(.3, -.14), P(.08, -.34), P(.16, -.13)).set_fill(c, 1).set_stroke(WHITE, 1.2)
            dorsal = Polygon(P(-.3, .16), P(-.4, .24), P(-.44, .15)).set_fill(c, 1).set_stroke(WHITE, 1.2)
            grooves = VGroup(*[Line(P(.7 - k * .03, -.07 - k * .028), P(.25 - k * .03, -.14 - k * .025), stroke_width=1, color=WHITE) for k in range(3)])
            eye = Dot(P(.56, .04), radius=.025, fill_color=NAVY)
            return VGroup(fluke, dorsal, body, fin, grooves, eye)
        pod = VGroup(*[whale() for _ in range(10)]).arrange_in_grid(2, 5, h_buff=.55, v_buff=.7).shift(DOWN * .2)
        pct = Text("100%", font="DejaVu Sans", weight=BOLD).scale(1.1).set_color(WHITE).next_to(pod, DOWN, buff=.6)
        self.play(FadeIn(title), LaggedStart(*[FadeIn(w, shift=RIGHT * .3) for w in pod], lag_ratio=.08), FadeIn(pct), run_time=1.6)
        self.wait(2.84 - 1.6)
        lost = pod[3:]
        lbl1 = Text("AT LEAST 2/3 GONE", font="DejaVu Sans", weight=BOLD).scale(1.0).set_color(RED).move_to(pct)
        self.play(*[w.animate.set_opacity(.12) for w in lost], Transform(pct, lbl1), run_time=1.0)
        self.wait(5.38 - 3.84)
        lbl2 = Text("SOME ESTIMATES: UP TO 90%", font="DejaVu Sans", weight=BOLD).scale(.9).set_color(AMBER).move_to(pct)
        self.play(*[w.animate.set_opacity(.12) for w in pod[1:3]], Transform(pct, lbl2), run_time=1.0)
        self.wait(1.0)
