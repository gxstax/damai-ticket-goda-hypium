import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Union

_CONFIG_PATH = Path("config.json")


@dataclass
class LoginConfig:
    account: str = ""
    password: str = ""


@dataclass
class AppSettings:
    package_name: str = "com.damai"
    activity_name: str = ".MainActivity"
    stop_timeout: int = 30


@dataclass
class DeviceConfig:
    sn: str = ""
    platform_version: str = ""


@dataclass
class TargetConfig:
    keyword: str = ""
    session: str = ""
    seat: str = ""
    ticket_holders: list[str] = field(default_factory=list)


@dataclass
class RuntimeConfig:
    login: LoginConfig = field(default_factory=LoginConfig)
    app: AppSettings = field(default_factory=AppSettings)
    device: DeviceConfig = field(default_factory=DeviceConfig)
    target: TargetConfig = field(default_factory=TargetConfig)


def load_config(path: Optional[Union[str, Path]] = None) -> RuntimeConfig:
    path_obj = Path(path) if path else _CONFIG_PATH

    if not path_obj.exists():
        raise FileNotFoundError(f"Config file not found: {path_obj}")

    with open(path_obj, "r", encoding="utf-8") as f:
        raw = json.load(f)

    login_raw = raw.get("login", {})
    app_raw = raw.get("app", {})
    device_raw = raw.get("device", {})
    target_raw = raw.get("target", {})

    login = LoginConfig(
        account=login_raw.get("account", ""),
        password=login_raw.get("password", ""),
    )
    app = AppSettings(
        package_name=app_raw.get("package_name", "com.damai"),
        activity_name=app_raw.get("activity_name", ".MainActivity"),
        stop_timeout=app_raw.get("stop_timeout", 30),
    )
    device = DeviceConfig(
        sn=device_raw.get("sn", ""),
        platform_version=device_raw.get("platform_version", ""),
    )
    target = TargetConfig(
        keyword=target_raw.get("keyword", ""),
        session=target_raw.get("session", ""),
        seat=target_raw.get("seat", ""),
        ticket_holders=target_raw.get("ticket_holders", []),
    )

    return RuntimeConfig(login=login, app=app, device=device, target=target)


def validate_login_config(config: RuntimeConfig) -> bool:
    return bool(config.login.account and config.login.password)
