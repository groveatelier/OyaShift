from adafruit_pixelbuf import PixelBuf

class RGB():
    def __init__(
        self,
        pixel_pin,
        num_pixels=0,
        rgb_order=(1, 0, 2),  # GRB WS2812
        pixels=None,
    ):
        self.pixel_pin = pixel_pin
        self.num_pixels = num_pixels
        self.rgb_order = rgb_order
        self.pixels = pixels
        self.value = [0,0,0]
        self.next_value = [0,0,0]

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
