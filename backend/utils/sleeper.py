import asyncio


class Sleeper:
    async def sleep(self, seconds: float) -> None:
        await asyncio.sleep(seconds)


class NoopSleeper(Sleeper):
    """Ignores sleep calls and returns immediately, so a test does not wait in real time."""

    sleep_counter = 0
    seconds_slept = 0.0

    async def sleep(self, seconds: float) -> None:
        self.sleep_counter += 1
        self.seconds_slept += seconds
