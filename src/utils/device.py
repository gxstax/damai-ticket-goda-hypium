import logging
from typing import Optional

import uiautomator2 as u2

from src.utils.config import RuntimeConfig

logger = logging.getLogger("damai.device")


class DeviceManager:
    """Manage Android device connection and lifecycle via uiautomator2."""

    def __init__(self, config: RuntimeConfig) -> None:
        self._config = config
        self._device: Optional[u2.Device] = None

    @property
    def driver(self) -> u2.Device:
        if self._device is None:
            raise RuntimeError("Device not connected. Call connect() first.")
        return self._device

    def connect(self) -> u2.Device:
        """Connect to the Android device via ADB / uiautomator2."""
        sn = self._config.device.sn
        logger.info("Connecting to device: sn=%s", sn or "default")
        self._device = u2.connect(sn) if sn else u2.connect()
        logger.info("Device connected successfully: %s", self._device.info)
        return self._device

    def disconnect(self) -> None:
        """Disconnect from device."""
        if self._device is not None:
            logger.info("Disconnecting from device")
            self._device = None

    def start_app(self) -> None:
        """Launch the target app on the device and wait for it to load."""
        import time
        package = self._config.app.package_name
        activity = self._config.app.activity_name
        logger.info("Starting app: %s/%s", package, activity)
        self.driver.app_start(package, activity)
        # Wait for the app to finish launching (splash screen, etc.)
        time.sleep(5)
        logger.info("App started")

    def stop_app(self) -> None:
        """Stop the target app."""
        package = self._config.app.package_name
        logger.info("Stopping app: %s", package)
        self.driver.app_stop(package)

    def restart_app(self) -> None:
        """Restart the target app."""
        self.stop_app()
        self.start_app()
