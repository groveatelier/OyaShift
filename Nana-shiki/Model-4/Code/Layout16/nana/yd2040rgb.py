# YD-RP2040 ボード搭載 LED 制御 2026/12/31

from adafruit_pixelbuf import PixelBuf
import board
import digitalio
import microcontroller
import time

#from kmk.utils import Debug
#debug = Debug(__name__)

class RGB():
    def __init__(
        self,
        keyboard,
    ):
        self.keyb = keyboard
        self.pixel_pin = board.GP23
        self.num_pixels = 1
        self.rgb_order = (1, 0, 2)  # GRB WS2812
        self.pixels = None
        self.value = [0,0,0]
        self.next_value = [0,0,0]
        self.blue_mode = 0
        self.blue_step = 0
        self.blue_timer = None
        self.interval_mode = None
        # --- GP25 青色LEDの設定 (デジタル出力) ---
        self.blue = digitalio.DigitalInOut(microcontroller.pin.GPIO25)
        self.blue.direction = digitalio.Direction.OUTPUT
        self.blue.value = False  # 初期状態は消灯

    def _bootup(self):
        if self.pixels is None:
            import neopixel

            self.pixels = neopixel.NeoPixel(
                self.pixel_pin,
                self.num_pixels,
                pixel_order=self.rgb_order,
            )

        # PixelBuffer are already iterable, can't do the usual `try: iter(...)`
        if issubclass(self.pixels.__class__, PixelBuf):
            self.pixels = (self.pixels,)

        self.off()

    def rgb_value(self, value):
        self.value = value
        for pixels in self.pixels:
            pixels[0] = tuple(self.value)
            pixels.show()
            break

    def set_rgb(self):
        if self.value != self.next_value:
            self.rgb_value(self.next_value)

    def off(self):
        self.rgb_value([0,0,0])

    def color_led(self, cur_layer):
        # Layer及びOS情報をもとにLEDを設定
        if cur_layer == 0:
            winled = 0
            if self.keyb.os:
                self.next_value = [0,8,0]
            else:
                self.next_value = [16,0,0]
                if self.keyb.lock_status.get_caps_lock():
                    winled = 1
                if self.keyb.lock_status.get_scroll_lock():
                    winled += 2
            self.set_blue_mode(winled)
        elif cur_layer in (4,5):
            if self.keyb.kanaon:
                self.next_value = [0,24,32]
            else:
                self.next_value = [0,0,0]
        elif cur_layer == 1:
            self.next_value = [32,24,32]
        elif cur_layer == 3:
            self.next_value = [32,24,0]
        elif cur_layer == 6:
            self.next_value = [32,0,32]
        else:
            self.next_value = [0,0,32]
        if not self.keyb.stick_md:
            self.next_value[2] += 48
        self.set_rgb()
    
    def set_blue_timer(self, timervalue = 0):
        if self.blue_timer is not None:
            self.keyb.cancel_timeout(self.blue_timer)
            self.blue_timer = None
        if timervalue > 0:
            self.blue_timer = self.keyb.set_timeout(timervalue, lambda: self.blue_sequence())

    def set_blue_mode(self, mode):
        self.blue_mode = mode
        self.set_blue_timer()   # Timer off
        if mode == 0 and self.keyb.kanaon:
            self.blue.value = False
        else:
            self.blue_sequence()

    def blue_sequence(self):
        self.blue_timer = None
        timer = 240
        self.blue_step += 1
        end_step = self.blue_mode * 2 + 2 
        if self.blue_step < 3 and not self.keyb.kanaon:
            timer = 960
        elif self.blue_step < 3:
            self.blue_step = 3
        self.blue.value = True if self.blue_step & 1 else False
        if self.blue_step >= end_step:
            timer =  960
            self.blue_step = 0
        self.set_blue_timer(timer)

    def set_interval(self, task_queue):
        if self not in task_queue:
            self.interval_mode = task_queue
            task_queue.append(self)
    
    def remove_interval(self):
        if self.interval_mode is not None:
            self.interval_mode.remove(self)
            self.interval_mode = None

    def after_hid_send(self, keyb):
        self.off()
        time.sleep(0.4)
        self.set_rgb()