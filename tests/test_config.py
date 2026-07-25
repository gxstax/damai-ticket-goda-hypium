import json
import tempfile
import os
from pathlib import Path

import pytest

from src.utils.config import (
    load_config,
    validate_login_config,
    RuntimeConfig,
    LoginConfig,
    AppSettings,
    DeviceConfig,
    TargetConfig,
)


def _write_temp_config(data: dict) -> str:
    f = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
    json.dump(data, f)
    f.close()
    return f.name


class TestLoadConfig:
    def test_load_full_config(self):
        path = _write_temp_config({
            "login": {"account": "user", "password": "pass"},
            "app": {"package_name": "com.test", "activity_name": ".Test", "stop_timeout": 10},
            "device": {"sn": "ABC123", "platform_version": "3.0"},
            "target": {"keyword": "演唱会", "session": "A区", "seat": "1排", "ticket_holders": ["张三"]},
        })
        try:
            cfg = load_config(Path(path))
            assert cfg.login.account == "user"
            assert cfg.login.password == "pass"
            assert cfg.app.package_name == "com.test"
            assert cfg.app.activity_name == ".Test"
            assert cfg.app.stop_timeout == 10
            assert cfg.device.sn == "ABC123"
            assert cfg.device.platform_version == "3.0"
            assert cfg.target.keyword == "演唱会"
            assert cfg.target.session == "A区"
            assert cfg.target.seat == "1排"
            assert cfg.target.ticket_holders == ["张三"]
        finally:
            os.unlink(path)

    def test_load_empty_config(self):
        path = _write_temp_config({})
        try:
            cfg = load_config(Path(path))
            assert cfg.login.account == ""
            assert cfg.login.password == ""
            assert cfg.app.package_name == "com.damai"
            assert cfg.device.sn == ""
            assert cfg.target.keyword == ""
        finally:
            os.unlink(path)

    def test_load_string_path(self):
        path = _write_temp_config({"login": {"account": "a"}})
        try:
            cfg = load_config(path)
            assert cfg.login.account == "a"
        finally:
            os.unlink(path)

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_config(Path("/nonexistent/config.json"))


class TestValidateLoginConfig:
    def test_valid_credentials(self):
        cfg = RuntimeConfig(login=LoginConfig(account="user", password="pass"))
        assert validate_login_config(cfg) is True

    def test_empty_account(self):
        cfg = RuntimeConfig(login=LoginConfig(account="", password="pass"))
        assert validate_login_config(cfg) is False

    def test_empty_password(self):
        cfg = RuntimeConfig(login=LoginConfig(account="user", password=""))
        assert validate_login_config(cfg) is False

    def test_both_empty(self):
        cfg = RuntimeConfig(login=LoginConfig(account="", password=""))
        assert validate_login_config(cfg) is False
