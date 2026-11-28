"""Runs the LLM assistant for the API handlers."""

import asyncio
import logging
import threading
from collections.abc import AsyncIterator, Callable, Iterator
from concurrent.futures import Executor
from functools import partial

from definitions.utility import TextFilteringVariation, UserChoice
from utils.llm_assistant import LLMAssistant

SINGLE_FIELD_TIMEOUT_SECONDS = 10
SUMMARY_TIMEOUT_SECONDS = 20

logger = logging.getLogger(__name__)


class LLMAssistantTimeoutError(Exception):
    """The LLM assistant did not answer within its timeout."""


class LLMAssistantService:
    """Runs the LLM assistant one call at a time on a worker thread.

    The assistant keeps the state of one generation in instance variables, so two calls must not
    run at once. An executor with one worker thread queues them, and the event loop stays free
    for other requests meanwhile. A call that outlives its timeout stops at the next chunk the LLM
    sends, and frees the worker for the queued calls.
    """

    def __init__(
        self,
        llm_assistant: LLMAssistant,
        executor: Executor,
        single_field_timeout_seconds: float = SINGLE_FIELD_TIMEOUT_SECONDS,
        summary_timeout_seconds: float = SUMMARY_TIMEOUT_SECONDS,
    ) -> None:
        self._llm_assistant = llm_assistant
        self._executor = executor
        self._single_field_timeout_seconds = single_field_timeout_seconds
        self._summary_timeout_seconds = summary_timeout_seconds

    async def suggest_items(
        self,
        user_choice: UserChoice,
        domain_description: str,
        text_filtering_variation: TextFilteringVariation,
        conceptual_model: dict[str, object],
        source_class: str,
        target_class: str,
    ) -> AsyncIterator[str]:
        """Yield the suggested items as JSON lines, one item per line, as the LLM produces them."""
        items: Iterator[str] = await self._run(
            partial(
                self._llm_assistant.suggest_items,
                source_class=source_class,
                target_class=target_class,
                user_choice=user_choice.value,
                domain_description=domain_description,
                conceptual_model=conceptual_model,
                text_filtering_variation=text_filtering_variation.value,
            )
        )
        while True:
            item = await self._run(partial(next, items, None))
            if item is None:
                return
            yield item

    async def suggest_single_field(
        self,
        user_choice: UserChoice,
        name: str,
        description: str,
        original_text: str,
        source_class: str,
        target_class: str,
        domain_description: str,
        field_name: str,
        text_filtering_variation: TextFilteringVariation,
    ) -> str:
        """Return the suggested field as a JSON object, or an empty string when the LLM produced none."""
        return await self._run(
            partial(
                self._llm_assistant.suggest_single_field,
                user_choice=user_choice.value,
                name=name,
                description=description,
                original_text=original_text,
                source_class=source_class,
                target_class=target_class,
                domain_description=domain_description,
                field_name=field_name,
                text_filtering_variation=text_filtering_variation.value,
            ),
            timeout_seconds=self._single_field_timeout_seconds,
        )

    async def suggest_summary_plain_text(
        self, conceptual_model: dict[str, object], domain_description: str, style: str
    ) -> str:
        """Return the summary as a JSON object, or an empty string when the LLM produced none."""
        return await self._run(
            partial(self._llm_assistant.suggest_summary_plain_text, conceptual_model, domain_description, style),
            timeout_seconds=self._summary_timeout_seconds,
        )

    async def suggest_summary_descriptions(self, conceptual_model: dict[str, object], domain_description: str) -> str:
        """Return the descriptions as a JSON object, or an empty string when the LLM produced none."""
        return await self._run(
            partial(self._llm_assistant.suggest_summary_descriptions, conceptual_model, domain_description),
            timeout_seconds=self._summary_timeout_seconds,
        )

    async def get_relevant_texts(
        self, source_class: str, domain_description: str, text_filtering_variation: TextFilteringVariation
    ) -> str:
        """Return the part of the domain description that the text filtering keeps for the class."""
        return await self._run(
            partial(
                self._llm_assistant.get_relevant_texts,
                source_class=source_class,
                domain_description=domain_description,
                filtering_variation=text_filtering_variation.value,
            )
        )

    async def _run[T](self, call: Callable[[], T], timeout_seconds: float | None = None) -> T:
        loop = asyncio.get_running_loop()
        cancel_event = threading.Event()
        future = loop.run_in_executor(self._executor, self._run_on_worker, call, cancel_event)
        try:
            async with asyncio.timeout(timeout_seconds):
                return await future
        except TimeoutError as error:
            cancel_event.set()
            logger.warning(f"LLM assistant call timed out: {timeout_seconds=}")
            raise LLMAssistantTimeoutError(
                f"The LLM assistant did not answer within {timeout_seconds} seconds"
            ) from error

    def _run_on_worker[T](self, call: Callable[[], T], cancel_event: threading.Event) -> T:
        # The event is handed over on the worker, so a late cancel never reaches the next call.
        self._llm_assistant.set_cancel_event(cancel_event)
        return call()
