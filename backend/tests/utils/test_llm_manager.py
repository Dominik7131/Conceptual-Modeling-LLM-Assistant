import threading
from collections.abc import Iterator
from types import SimpleNamespace

import pytest

from definitions.utility import UserChoice
from utils.llm_manager import LLMManager


class _FakeStream:
    """Streams the chunks and sets the cancel event right before the chunk at `cancel_at_index`."""

    def __init__(self, contents: list[str], cancel_event: threading.Event, cancel_at_index: int) -> None:
        self.contents = contents
        self.cancel_event = cancel_event
        self.cancel_at_index = cancel_at_index
        self.sent_count = 0
        self.is_closed = False

    def __iter__(self) -> Iterator[SimpleNamespace]:
        for index, content in enumerate(self.contents):
            if index == self.cancel_at_index:
                self.cancel_event.set()
            self.sent_count += 1
            yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=content))])

    def close(self) -> None:
        self.is_closed = True


def _generate(llm_manager: LLMManager) -> list[object]:
    messages = [{"role": "user", "content": "Suggest classes."}]
    return list(llm_manager.generate_stream(messages=messages, user_choice=UserChoice.CLASSES, source_class=""))


def test_generate_stream_stops_at_the_chunk_after_the_cancel(monkeypatch: pytest.MonkeyPatch) -> None:
    llm_manager = LLMManager()
    stream = _FakeStream(['{"name": ', '"student"', "}", "\n"], llm_manager.cancel_event, cancel_at_index=1)
    monkeypatch.setattr(llm_manager.client.chat.completions, "create", lambda **_: stream)

    assert _generate(llm_manager) == []
    assert stream.sent_count == 2
    assert stream.is_closed


def test_generate_stream_skips_the_llm_when_canceled_before_the_start(monkeypatch: pytest.MonkeyPatch) -> None:
    llm_manager = LLMManager()
    llm_manager.cancel_event.set()

    def create(**_: object) -> None:
        raise AssertionError("the LLM must not be called")

    monkeypatch.setattr(llm_manager.client.chat.completions, "create", create)

    assert _generate(llm_manager) == []
