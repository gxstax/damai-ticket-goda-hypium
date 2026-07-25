import logging
import time
from typing import Callable, Optional

import uiautomator2 as u2

logger = logging.getLogger("damai.page")


class BasePage:
    """Base class for all page objects with common UI operations."""

    def __init__(self, driver: u2.Device) -> None:
        self._driver = driver

    def find_element_by_id(self, resource_id: str, timeout: int = 10):
        """Find element by resource-id with explicit wait."""
        logger.debug("Finding element by id: %s", resource_id)
        el = self._driver(resourceId=resource_id)
        if el.wait(timeout=timeout):
            return el
        raise TimeoutError(f"Element {resource_id} not found within {timeout}s")

    def find_element_by_text(self, text: str, timeout: int = 10):
        """Find element by text with explicit wait."""
        logger.debug("Finding element by text: %s", text)
        el = self._driver(text=text)
        if el.wait(timeout=timeout):
            return el
        raise TimeoutError(f"Element with text '{text}' not found within {timeout}s")

    def click_by_id(self, resource_id: str, timeout: int = 10) -> None:
        """Find element by resource-id and click."""
        logger.debug("Clicking element by id: %s", resource_id)
        self._driver(resourceId=resource_id).click(timeout=timeout)

    def click_by_text(self, text: str, timeout: int = 10) -> None:
        """Find element by text and click."""
        logger.debug("Clicking element by text: %s", text)
        self._driver(text=text).click(timeout=timeout)

    def input_by_id(self, resource_id: str, text: str, timeout: int = 10) -> None:
        """Find element by resource-id and input text."""
        logger.debug("Inputting text to element: %s", resource_id)
        el = self._driver(resourceId=resource_id)
        if el.wait(timeout=timeout):
            el.set_text(text)
        else:
            raise TimeoutError(f"Element {resource_id} not found within {timeout}s")

    def is_element_present(self, by: str, value: str, timeout: int = 5) -> bool:
        """Check if an element is present within the given timeout."""
        if by == "id":
            return self._driver(resourceId=value).wait(timeout=timeout)
        elif by == "text":
            return self._driver(text=value).wait(timeout=timeout)
        else:
            raise ValueError(f"Unsupported locator: {by}")

    def wait_until(
        self,
        condition: Callable[[], bool],
        timeout: int = 15,
        interval: float = 0.5,
    ) -> bool:
        """Wait until a condition is true, polling at interval."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            if condition():
                return True
            time.sleep(interval)
        return False
