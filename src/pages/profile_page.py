import logging

from src.pages.base_page import BasePage

logger = logging.getLogger("damai.page.profile")

# Bottom tab bar - all tabs share the same resource-id, differentiated by text
_PROFILE_TAB_TEXT = "我的"
# User info area (visible when logged in)
_USER_INFO_AREA_ID = "cn.damai:id/root_pioneer_mine_user_info_layout"
_LOGIN_PROMPT_TEXT = "立即登录"
_USER_NAME_ID = "cn.damai:id/user_name"


class ProfilePage(BasePage):
    """Page Object for the '我的' (My Profile) tab."""

    def enter_profile_tab(self) -> None:
        """Navigate to the profile tab by tapping '我的' in bottom bar."""
        logger.info("Navigating to profile tab")
        self.click_by_text(_PROFILE_TAB_TEXT)

    def is_logged_in(self) -> bool:
        """Check if user is already logged in.

        The profile page shows '立即登录' when not logged in.
        If that button is absent, the user is logged in.
        """
        return not self.is_element_present("text", _LOGIN_PROMPT_TEXT, timeout=3)

    def get_user_name(self) -> str:
        """Get the logged-in user's display name."""
        try:
            el = self.find_element_by_id(_USER_NAME_ID, timeout=3)
            return el.text
        except Exception:
            return ""

    def click_login_button(self) -> None:
        """Click the '立即登录' button to enter login page."""
        logger.info("Clicking login button")
        self.click_by_text(_LOGIN_PROMPT_TEXT)
