import logging

import uiautomator2 as u2

from src.pages.base_page import BasePage

logger = logging.getLogger("damai.page.login")

# Real resource IDs from Damai app (cn.damai package)
_ACCOUNT_LOGIN_BTN_ID = "cn.damai:id/login_third_account_btn"
_PRIVACY_AGREE_BTN_ID = "cn.damai:id/damai_dialog_confirm_btn"
_ACCOUNT_DISPLAY_ID = "cn.damai:id/aliuser_login_account_tv"
_PASSWORD_INPUT_ID = "cn.damai:id/aliuser_login_password_et"
_LOGIN_SUBMIT_ID = "cn.damai:id/aliuser_login_login_btn"


class LoginPage(BasePage):
    """Page Object for the Damai login page."""

    def __init__(self, driver: u2.Device) -> None:
        super().__init__(driver)
        self._at_account_form = False

    def find_and_click_phone_icon(self) -> None:
        """Click the account/password login icon in the '更多登录方式' section."""
        logger.info("Clicking account login icon")
        self.click_by_id(_ACCOUNT_LOGIN_BTN_ID, timeout=5)
        self._at_account_form = True

    def accept_privacy_agreement(self) -> None:
        """Accept the privacy agreement dialog if it appears."""
        try:
            btn = self._driver(resourceId=_PRIVACY_AGREE_BTN_ID)
            if btn.wait(timeout=3):
                btn.click()
                logger.info("Privacy agreement accepted")
                import time
                time.sleep(1)
        except Exception:
            logger.debug("No privacy agreement dialog")

    def fill_account(self, account: str) -> None:
        """Fill in the account (phone/email) field.

        The account field on Damai is a pre-filled TextView.
        Click it first to make it editable, then set text.
        """
        logger.info("Filling account field")
        el = self._driver(resourceId=_ACCOUNT_DISPLAY_ID)
        if el.wait(timeout=5):
            el.click()
            el.clear_text()
            el.set_text(account)

    def fill_password(self, password: str) -> None:
        """Fill in the password field."""
        logger.info("Filling password field")
        self.input_by_id(_PASSWORD_INPUT_ID, password, timeout=5)

    def submit_login(self) -> None:
        """Click the login submit button."""
        logger.info("Submitting login")
        self.click_by_id(_LOGIN_SUBMIT_ID, timeout=5)

    def login_with_credentials(self, account: str, password: str) -> None:
        """Complete the full credential-based login flow."""
        self.find_and_click_phone_icon()
        self.accept_privacy_agreement()
        self.fill_account(account)
        self.fill_password(password)
        self.submit_login()
        logger.info("Login credentials submitted")

    def is_login_successful(self, timeout: int = 10) -> bool:
        """Check if login was successful by looking for profile redirect."""
        from src.pages.profile_page import ProfilePage
        profile = ProfilePage(self._driver)
        return profile.is_logged_in()
