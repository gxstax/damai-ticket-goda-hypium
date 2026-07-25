import asyncio
import logging
from typing import Optional

import uiautomator2 as u2

from src.pages.login_page import LoginPage
from src.pages.profile_page import ProfilePage
from src.utils.config import RuntimeConfig, validate_login_config

logger = logging.getLogger("damai.login")


class LoginManager:
    """Orchestrate the complete login flow for Damai app."""

    def __init__(self, driver: u2.Device, config: RuntimeConfig) -> None:
        self._driver = driver
        self._config = config
        self._profile = ProfilePage(driver)
        self._login_page = LoginPage(driver)

    async def ensure_logged_in(self) -> bool:
        """
        Main entry point: ensure the user is logged in.
        Returns True if login is successful, False otherwise.
        """
        logger.info("=== Starting login check ===")

        # Step 1: Check if already logged in
        self._profile.enter_profile_tab()
        await asyncio.sleep(1)

        if self._profile.is_logged_in():
            user = self._profile.get_user_name()
            logger.info("Already logged in as: %s", user or "unknown")
            return True

        logger.info("Not logged in, starting login flow")

        # Step 2: Try auto-login with configured credentials
        if validate_login_config(self._config):
            success = await self._try_auto_login()
            if success:
                logger.info("Auto-login successful")
                return True
            logger.warning("Auto-login failed, falling back to manual login")
        else:
            logger.info("No credentials configured, prompting manual login")

        # Step 3: Fallback to manual login
        return await self._wait_for_manual_login()

    async def _try_auto_login(self) -> bool:
        """Attempt automatic login using configured credentials."""
        try:
            self._profile.click_login_button()
            await asyncio.sleep(2)

            self._login_page.login_with_credentials(
                account=self._config.login.account,
                password=self._config.login.password,
            )

            # Wait briefly for login to complete
            await asyncio.sleep(3)
            return self._login_page.is_login_successful(timeout=8)

        except Exception as e:
            logger.error("Auto-login attempt failed: %s", e)
            return False

    async def _wait_for_manual_login(self, timeout: int = 120) -> bool:
        """
        Wait for user to manually complete login.
        Polls login status at regular intervals.
        """
        logger.info("Please complete login manually in the app...")

        # Navigate to login page for the user
        try:
            self._profile.click_login_button()
        except Exception:
            logger.debug("Could not click login button, may already be on login page")

        # Poll for login completion
        poll_interval = 2
        elapsed = 0

        while elapsed < timeout:
            await asyncio.sleep(poll_interval)
            elapsed += poll_interval

            try:
                self._profile.enter_profile_tab()
                await asyncio.sleep(0.5)

                if self._profile.is_logged_in():
                    user = self._profile.get_user_name()
                    logger.info("Manual login detected! User: %s", user or "unknown")
                    return True
            except Exception as e:
                logger.debug("Polling login status: %s", e)

            if elapsed % 10 == 0:
                logger.info("Waiting for manual login... (%ds elapsed)", elapsed)

        logger.error("Manual login timeout after %ds", timeout)
        return False
