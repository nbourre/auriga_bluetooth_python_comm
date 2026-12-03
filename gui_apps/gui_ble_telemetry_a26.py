"""Pygame BLE controller configured for the vA26 robot project."""
import os

import pygame

from gui_ble_telemetry import App


STATE_NAMES = {
    0: "Attente",
    1: "Calibration",
    2: "Demarrage",
    3: "Recherche de ligne",
    4: "Suivi de ligne",
    5: "Virage",
    6: "Approche du colis",
    7: "Demi-tour",
    8: "Attentif",
    9: "Verification",
    10: "Stationnement",
    11: "Manuel",
    12: "Termine",
}


class A26App(App):
    """Apply the command framing, actions, and state labels from the vA26 brief."""

    WINDOW_TITLE = "Robot - Projet de session vA26"
    SCREEN_TITLE = "Telemetrie du robot - Projet vA26"
    CONTROLS_TEXT = (
        "F2=Scan | ENTER=Connecter | UP/DOWN=Choisir | "
        "1/2/3=Vitesse | G=GO | X=STOP | M=Manuel | "
        "WASD=Deplacement | T=Texte | ESC=Quitter"
    )
    TEXT_INPUT_HINT = "Texte : appuyez sur T pour saisir | Entree pour envoyer | ESC pour annuler"
    SCAN_HINT = "Aucun appareil (F2 pour scanner)"
    ACTIONS_FILE = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "actions_a26.json")
    )
    INITIAL_LINE_ENDING = "NL"
    USE_HEADER_BY_DEFAULT = False
    HEADER_TOGGLE_ENABLED = False
    LINE_ENDING_TOGGLE_ENABLED = False
    SCAN_KEY = pygame.K_F2
    SHOW_GYRO_DIAL = False

    def _state_display(self) -> str:
        state = self.telemetry.etat
        return f"{state} - {STATE_NAMES.get(state, 'Inconnu')}"


if __name__ == "__main__":
    A26App().run()
