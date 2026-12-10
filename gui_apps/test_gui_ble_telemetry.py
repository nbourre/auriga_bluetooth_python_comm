import os
import unittest
from unittest.mock import MagicMock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from ble_connection import DiscoveredDevice
from gui_ble_telemetry import UI_DEVICE_MAX, VBoxWithTitle
from gui_ble_telemetry_a26 import A26App


class DeviceListTests(unittest.TestCase):
    def setUp(self):
        self.conn = MagicMock()
        self.conn.is_connected = False
        self.conn_patch = patch("gui_ble_telemetry.BleConnection", return_value=self.conn)
        self.drive_patch = patch("gui_ble_telemetry.DriveController")
        self.history_patch = patch("gui_ble_telemetry.MessageHistory.per_user")
        self.conn_patch.start()
        self.drive_patch.start()
        self.history_patch.start()
        self.addCleanup(self.conn_patch.stop)
        self.addCleanup(self.drive_patch.stop)
        self.addCleanup(self.history_patch.stop)
        self.addCleanup(pygame.quit)
        self.app = A26App()

    def device_panel(self):
        panels = []
        original_add = VBoxWithTitle.add

        def capture_add(box, element, width=None, height=None):
            if box.title.startswith("Available Devices"):
                panels.append((box.title, element))
            return original_add(box, element, width, height)

        with patch.object(VBoxWithTitle, "add", capture_add):
            self.app.draw_header()
        return panels

    def press(self, key):
        self.app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def test_scrolling_keeps_selection_visible_and_connects_it(self):
        devices = [DiscoveredDevice(f"Device {i}", f"address-{i}") for i in range(25)]
        self.app.devices._on_devices_found(devices)

        panel = self.device_panel()
        self.assertEqual(len(panel), UI_DEVICE_MAX)
        self.assertIn("1/25", panel[0][0])
        self.assertIn("►  Device 0", panel[0][1])

        for _ in range(24):
            self.press(pygame.K_DOWN)
            panel = self.device_panel()
            self.assertEqual(len(panel), UI_DEVICE_MAX)
            self.assertTrue(any(f"►  Device {self.app.devices.selected_index}" == row
                                for _, row in panel))
        self.assertIn("25/25", panel[0][0])
        self.assertIn("►  Device 24", panel[-1][1])
        self.press(pygame.K_RETURN)
        self.conn.connect.assert_called_once_with("Device 24", "address-24")

        for _ in range(24):
            self.press(pygame.K_UP)
            panel = self.device_panel()
            self.assertTrue(any(f"►  Device {self.app.devices.selected_index}" == row
                                for _, row in panel))
        self.assertIn("►  Device 0", panel[0][1])

    def test_new_scan_resets_visible_window(self):
        devices = [DiscoveredDevice(f"Device {i}", f"address-{i}") for i in range(20)]
        self.app.devices._on_devices_found(devices)
        for _ in range(19):
            self.press(pygame.K_DOWN)
            self.device_panel()

        self.app.devices._on_devices_found(devices[:2])
        panel = self.device_panel()
        self.assertEqual(len(panel), 2)
        self.assertIn("1/2", panel[0][0])
        self.assertIn("►  Device 0", panel[0][1])

        self.app.devices._on_devices_found([])
        self.assertEqual(self.device_panel()[0][1], self.app.SCAN_HINT)


if __name__ == "__main__":
    unittest.main()
