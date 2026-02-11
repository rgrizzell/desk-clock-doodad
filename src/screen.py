# screen.py contains functionality related to the display on the device.
# The UI is cobbled
import os
import time
import asyncio
from displayio import Group
from terminalio import FONT

from adafruit_display_shapes.rect import Rect
from adafruit_display_text.label import Label

try:
    from time import struct_time
    from fontio import FontProtocol
except ImportError:
    pass

# TODO: Flash the background for notifications.
# TODO: Change the background color during "events".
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
    RESET = 0
    SET   = 1
    RTC   = 2
    NTP   = 3

    def __init__(self, width: int, height: int) -> None:
        super().__init__()
        self._state = self.RESET
        self._label = Label(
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

        self.append(self._label)

    @property
    def state(self) -> int:
        return self._state

    @state.setter
    def state(self, new_state: int):
        if 0 > new_state > 3:
            raise ValueError("Not a valid state", new_state)
        self._state = new_state

    async def loop(self):
        t = time.localtime()
        while True:
            if self._state == self.RESET:
                await self.blink(1)
            a = time.localtime()
            if a > t:
                self.set_time(a)
                self.state = 2
            await asyncio.sleep(0.1)

    def set_time(self, new_time: struct_time) -> None:
        fmt = lambda s: s if len(s) > 1 else "0" + s
        hr = fmt(str(new_time.tm_hour))
        mn = fmt(str(new_time.tm_min))
        sc = fmt(str(new_time.tm_sec))
        self._label.text = "{}:{}:{}".format(hr, mn, sc)

    async def blink(self, interval: int) -> None:
        oc = self._label.color
        self._label.color = self._label.background_color
        await asyncio.sleep(interval / 2)
        self._label.color = oc
        await asyncio.sleep(interval / 2)



def load_font(font_name: str | None) -> FontProtocol:
    font = FONT
    if font_name:
        try:
            font_lib = __import__(font_name)
            font = font_lib.FONT
        except ImportError:
            print(f"[ERR] Could not find font: {font_name}")
    return font
