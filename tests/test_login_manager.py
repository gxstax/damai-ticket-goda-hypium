import asyncio
from unittest.mock import MagicMock, patch

import pytest

from src.core.login_manager import LoginManager
from src.utils.config import RuntimeConfig, LoginConfig, AppSettings, DeviceConfig, TargetConfig


@pytest.fixture
def mock_driver():
    return MagicMock()


@pytest.fixture
def config():
    return RuntimeConfig(
        login=LoginConfig(account="test_user", password="test_pass"),
        app=AppSettings(),
        device=DeviceConfig(),
        target=TargetConfig(),
    )


@pytest.fixture
def empty_config():
    return RuntimeConfig(
        login=LoginConfig(account="", password=""),
        app=AppSettings(),
        device=DeviceConfig(),
        target=TargetConfig(),
    )


class TestLoginManager:
    @patch("src.core.login_manager.ProfilePage")
    @patch("src.core.login_manager.LoginPage")
    def test_already_logged_in(self, mock_login_page_cls, mock_profile_cls, mock_driver, config):
        mock_profile = MagicMock()
        mock_profile.is_logged_in.return_value = True
        mock_profile.get_user_name.return_value = "测试用户"
        mock_profile_cls.return_value = mock_profile

        manager = LoginManager(mock_driver, config)

        result = asyncio.run(manager.ensure_logged_in())

        assert result is True
        mock_profile.enter_profile_tab.assert_called_once()
        mock_profile.is_logged_in.assert_called()
        mock_profile.click_login_button.assert_not_called()

    @patch("src.core.login_manager.ProfilePage")
    @patch("src.core.login_manager.LoginPage")
    def test_auto_login_success(self, mock_login_cls, mock_profile_cls, mock_driver, config):
        mock_profile = MagicMock()
        mock_profile.is_logged_in.side_effect = [False, True]
        mock_profile.get_user_name.return_value = "测试用户"
        mock_profile_cls.return_value = mock_profile

        mock_login = MagicMock()
        mock_login_cls.return_value = mock_login

        manager = LoginManager(mock_driver, config)

        result = asyncio.run(manager.ensure_logged_in())

        assert result is True
        mock_profile.click_login_button.assert_called_once()
        mock_login.login_with_credentials.assert_called_once_with(
            account="test_user", password="test_pass"
        )

    @patch("src.core.login_manager.ProfilePage")
    @patch("src.core.login_manager.LoginPage")
    def test_auto_login_fails_then_manual(self, mock_login_cls, mock_profile_cls, mock_driver, config):
        mock_profile = MagicMock()
        mock_profile.is_logged_in.side_effect = [False, False, False, True]
        mock_profile.get_user_name.return_value = "测试用户"
        mock_profile_cls.return_value = mock_profile

        mock_login = MagicMock()
        mock_login.is_login_successful.return_value = False
        mock_login_cls.return_value = mock_login

        manager = LoginManager(mock_driver, config)

        result = asyncio.run(manager.ensure_logged_in())

        assert result is True
        mock_login.login_with_credentials.assert_called_once()
        assert mock_profile.enter_profile_tab.call_count >= 2

    @patch("src.core.login_manager.ProfilePage")
    @patch("src.core.login_manager.LoginPage")
    def test_no_credentials_goes_directly_to_manual(self, mock_login_cls, mock_profile_cls, mock_driver, empty_config):
        mock_profile = MagicMock()
        mock_profile.is_logged_in.side_effect = [False, True]
        mock_profile.get_user_name.return_value = "测试用户"
        mock_profile_cls.return_value = mock_profile

        mock_login = MagicMock()
        mock_login_cls.return_value = mock_login

        manager = LoginManager(mock_driver, empty_config)

        result = asyncio.run(manager.ensure_logged_in())

        assert result is True
        mock_login.login_with_credentials.assert_not_called()
        mock_profile.click_login_button.assert_called_once()

    @patch("src.core.login_manager.ProfilePage")
    @patch("src.core.login_manager.LoginPage")
    def test_manual_login_timeout(self, mock_login_cls, mock_profile_cls, mock_driver, empty_config):
        mock_profile = MagicMock()
        mock_profile.is_logged_in.return_value = False
        mock_profile_cls.return_value = mock_profile

        mock_login = MagicMock()
        mock_login_cls.return_value = mock_login

        manager = LoginManager(mock_driver, empty_config)

        result = asyncio.run(manager._wait_for_manual_login(timeout=3))

        assert result is False
