from unittest.mock import MagicMock, patch

import pytest

from src.pages.base_page import BasePage
from src.pages.login_page import LoginPage
from src.pages.profile_page import ProfilePage


@pytest.fixture
def mock_driver():
    return MagicMock()


@pytest.fixture
def base_page(mock_driver):
    return BasePage(mock_driver)


@pytest.fixture
def profile_page(mock_driver):
    return ProfilePage(mock_driver)


@pytest.fixture
def login_page(mock_driver):
    return LoginPage(mock_driver)


class TestBasePage:
    def test_find_element_by_id(self, base_page: BasePage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        result = base_page.find_element_by_id("test:id", timeout=5)

        mock_driver.assert_called_once_with(resourceId="test:id")
        ui_object.wait.assert_called_once_with(timeout=5)
        assert result == ui_object

    def test_find_element_by_id_timeout(self, base_page: BasePage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = False
        mock_driver.return_value = ui_object

        with pytest.raises(TimeoutError):
            base_page.find_element_by_id("test:id", timeout=1)

    def test_find_element_by_text(self, base_page: BasePage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        result = base_page.find_element_by_text("你好", timeout=3)

        mock_driver.assert_called_once_with(text="你好")
        ui_object.wait.assert_called_once_with(timeout=3)
        assert result == ui_object

    def test_click_by_id(self, base_page: BasePage, mock_driver):
        ui_object = MagicMock()
        mock_driver.return_value = ui_object

        base_page.click_by_id("test:id")

        mock_driver.assert_called_once_with(resourceId="test:id")
        ui_object.click.assert_called_once_with(timeout=10)

    def test_click_by_text(self, base_page: BasePage, mock_driver):
        ui_object = MagicMock()
        mock_driver.return_value = ui_object

        base_page.click_by_text("click me")

        mock_driver.assert_called_once_with(text="click me")
        ui_object.click.assert_called_once_with(timeout=10)

    def test_input_by_id(self, base_page: BasePage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        base_page.input_by_id("test:id", "hello")

        mock_driver.assert_called_once_with(resourceId="test:id")
        ui_object.wait.assert_called_once_with(timeout=10)
        ui_object.set_text.assert_called_once_with("hello")

    def test_input_by_id_timeout(self, base_page: BasePage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = False
        mock_driver.return_value = ui_object

        with pytest.raises(TimeoutError):
            base_page.input_by_id("test:id", "hello", timeout=1)

    def test_wait_until_immediate(self, base_page: BasePage):
        result = base_page.wait_until(lambda: True, timeout=5, interval=0.1)
        assert result is True

    def test_wait_until_timeout(self, base_page: BasePage):
        result = base_page.wait_until(lambda: False, timeout=1, interval=0.1)
        assert result is False


class TestProfilePage:
    def test_is_logged_in_when_user_info_present(self, profile_page: ProfilePage, mock_driver):
        # "立即登录" text NOT present → user is logged in
        ui_object = MagicMock()
        ui_object.wait.return_value = False
        mock_driver.return_value = ui_object

        assert profile_page.is_logged_in() is True

    def test_is_logged_in_when_not_logged_in(self, profile_page: ProfilePage, mock_driver):
        # "立即登录" text IS present → user is not logged in
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        assert profile_page.is_logged_in() is False

    def test_enter_profile_tab(self, profile_page: ProfilePage, mock_driver):
        ui_object = MagicMock()
        mock_driver.return_value = ui_object

        profile_page.enter_profile_tab()

        mock_driver.assert_called_once_with(text="我的")
        ui_object.click.assert_called_once_with(timeout=10)

    def test_click_login_button(self, profile_page: ProfilePage, mock_driver):
        ui_object = MagicMock()
        mock_driver.return_value = ui_object

        profile_page.click_login_button()

        mock_driver.assert_called_once_with(text="立即登录")
        ui_object.click.assert_called_once_with(timeout=10)

    def test_get_user_name(self, profile_page: ProfilePage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        ui_object.text = "测试用户"
        mock_driver.return_value = ui_object

        name = profile_page.get_user_name()

        assert name == "测试用户"

    def test_get_user_name_when_not_logged_in(self, profile_page: ProfilePage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = False
        mock_driver.return_value = ui_object

        name = profile_page.get_user_name()

        assert name == ""


class TestLoginPage:
    def test_fill_account(self, login_page: LoginPage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        login_page.fill_account("18812345678")

        mock_driver.assert_called_once_with(resourceId="cn.damai:id/aliuser_login_account_tv")
        ui_object.wait.assert_called_once_with(timeout=5)
        ui_object.click.assert_called_once()
        ui_object.clear_text.assert_called_once()
        ui_object.set_text.assert_called_once_with("18812345678")

    def test_fill_password(self, login_page: LoginPage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        login_page.fill_password("mypass")

        mock_driver.assert_called_once_with(resourceId="cn.damai:id/aliuser_login_password_et")
        ui_object.set_text.assert_called_once_with("mypass")

    def test_submit_login(self, login_page: LoginPage, mock_driver):
        ui_object = MagicMock()
        mock_driver.return_value = ui_object

        login_page.submit_login()

        mock_driver.assert_called_once_with(resourceId="cn.damai:id/aliuser_login_login_btn")
        ui_object.click.assert_called_once_with(timeout=5)

    def test_find_and_click_phone_icon(self, login_page: LoginPage, mock_driver):
        ui_object = MagicMock()
        mock_driver.return_value = ui_object

        login_page.find_and_click_phone_icon()

        mock_driver.assert_called_once_with(resourceId="cn.damai:id/login_third_account_btn")
        ui_object.click.assert_called_once_with(timeout=5)

    def test_accept_privacy_agreement_when_present(self, login_page: LoginPage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        login_page.accept_privacy_agreement()

        mock_driver.assert_called_once_with(resourceId="cn.damai:id/damai_dialog_confirm_btn")
        ui_object.wait.assert_called_once_with(timeout=3)
        ui_object.click.assert_called_once()

    def test_accept_privacy_agreement_when_absent(self, login_page: LoginPage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = False
        mock_driver.return_value = ui_object

        login_page.accept_privacy_agreement()  # Should not raise

    def test_login_with_credentials(self, login_page: LoginPage, mock_driver):
        ui_object = MagicMock()
        ui_object.wait.return_value = True
        mock_driver.return_value = ui_object

        login_page.login_with_credentials("user", "pass")

        # Steps: click account icon, check privacy dialog, fill account, fill password, click submit
        assert mock_driver.call_count >= 5
