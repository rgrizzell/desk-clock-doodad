import board
import time
import rtc
import socketpool
import supervisor
import os
import wifi
import asyncio
import adafruit_ntp

from screen import Screen

def setup_wifi():
    wifi_ssid = os.getenv("CIRCUITPY_WIFI_SSID")
    wifi_password = os.getenv("CIRCUITPY_WIFI_PASSWORD")
    if wifi_ssid is None:
        print("WiFi secrets are kept in settings.toml, please add them there!")
        raise ValueError("SSID not found in environment variables")

    # TODO: Allow for retries
    try:
        wifi.radio.connect(wifi_ssid, wifi_password)
    except ConnectionError:
        print("Failed to connect to WiFi with provided credentials")
        raise

    return socketpool.SocketPool(wifi.radio)

async def update_clock():
    t = time.localtime()
    while True:
        a = time.localtime()
        if a > t:
            screen.clock.update(a)
        await asyncio.sleep(0.1)

async def update_rtc(r: rtc.RTC, n: adafruit_ntp.NTP):
    while True:
        try:
            r.datetime = n.datetime
        except (OSError, ValueError):
            # no problem, try again next time.
            pass
        await asyncio.sleep(300)

async def main(r: rtc.RTC, n: adafruit_ntp.NTP):
    ntp_task = asyncio.create_task(update_rtc(r, n))
    clock_task = asyncio.create_task(update_clock())
    await asyncio.gather(ntp_task, clock_task)


if __name__ == "__main__":
    auto_reload = (os.getenv("AUTO_RELOAD", "true").lower() in ["yes", "true", "t", "1"])
    supervisor.runtime.autoreload = auto_reload
    print(f"Auto-reload: {auto_reload}")

    # Setup networking, use terminal output for debug.
    # TODO: Print some initialization logs
    pool = setup_wifi()
    rtc = rtc.RTC()
    ntp = adafruit_ntp.NTP(
        socketpool=pool,
        server=os.getenv("CLOCK_NTP_SERVER"),
        port=os.getenv("CLOCK_NTP_PORT", 123),
        tz_offset=os.getenv("CLOCK_TZ_OFFSET", 0),
        socket_timeout=os.getenv("CLOCK_NTP_TIMEOUT_SEC", 10),
        cache_seconds=os.getenv("CLOCK_NTP_CACHE_SEC", 3600),
    )

    # Setup display elements
    screen = Screen()
    board.DISPLAY.root_group = screen

    # Enter background loop and update clock.
    asyncio.run(main(rtc, ntp))
