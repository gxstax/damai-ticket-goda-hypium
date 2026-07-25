#!/usr/bin/env python3
"""
Damai Ticket Grabber - Entry Point
HarmonyOS automation script for Damai ticket purchasing.
"""
import asyncio
import logging
import sys

from src.core.login_manager import LoginManager
from src.utils.config import load_config, validate_login_config
from src.utils.device import DeviceManager
from src.utils.logger import setup_logger

logger = setup_logger()


async def main() -> int:
    logger.info("=== Damai Ticket Grabber Starting ===")

    # Load configuration
    try:
        config = load_config()
    except FileNotFoundError as e:
        logger.error("Configuration error: %s", e)
        logger.error("Please create config.json based on config.json.template")
        return 1

    # Initialize device connection
    device = DeviceManager(config)
    try:
        device.connect()
        logger.info("Device connected: sn=%s", config.device.sn or "default")
    except Exception as e:
        logger.error("Device connection failed: %s", e)
        return 1

    # Start the Damai app
    try:
        device.start_app()
    except Exception as e:
        logger.error("Failed to start app: %s", e)
        return 1

    # Login flow
    login_mgr = LoginManager(device.driver, config)
    login_ok = await login_mgr.ensure_logged_in()

    if login_ok:
        logger.info("=== Login flow completed successfully ===")
        # TODO: proceed to ticket grabbing flow
        return 0
    else:
        logger.error("=== Login flow failed ===")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
