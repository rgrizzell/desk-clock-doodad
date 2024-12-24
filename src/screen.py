# screen.py contains functionality related to the display on the device.
# The UI is cobbled
import os

from displayio import Group
from terminalio import FONT

import adafruit_imageload
from adafruit_display_shapes.rect import Rect
from adafruit_display_text.label import Label

try:
    from time import struct_time
    from fontio import FontProtocol
except ImportError:
    pass

# TODO: Flash the background for notifications.
# TODO: Change the background color during "events".
# TODO: Make the font a settings.toml configurable.
# TODO: Display a little icon when connected to WiFi
# TODO: Display a little icon when synced with NTP.

class Screen(Group):
    def __init__(self) -> None:
        super().__init__()
        width = os.getenv("SCREEN_WIDTH", 320)
        height = os.getenv("SCREEN_HEIGHT", 170)

        self.background = Rect(0, 0, width=width, height=height, fill=0x000000)
        self.clock = Clock(width, height)
        self.append(self.clock)

class Clock(Group):
    def __init__(self, width: int, height: int) -> None:
        super().__init__()
        self.clock = Label(
            anchor_point=(0.5, 0.5),
            anchored_position=(width // 2, height // 2),
            padding_left=8,
            padding_right=8,
            color=0x000000,
            background_color=0xFFFFFF,
            font=load_font(os.getenv("CLOCK_FONT")),
            scale=os.getenv("CLOCK_FONT_SCALE", 1),
            text="00:00:00"
        )

        self.append(self.clock)

    def update(self, new_time: struct_time) -> None:
        fmt = lambda s: s if len(s) > 1 else "0" + s
        hr = fmt(str(new_time.tm_hour))
        mn = fmt(str(new_time.tm_min))
        sc = fmt(str(new_time.tm_sec))
        self.clock.text = "{}:{}:{}".format(hr, mn, sc)


def load_font(font_name: str | None) -> FontProtocol:
    font = FONT
    if font_name:
        try:
            font_lib = __import__(font_name)
            font = font_lib.FONT
        except ImportError:
            print(f"[ERR] Could not find font: {font_name}")
    return font
