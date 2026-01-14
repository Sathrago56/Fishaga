#!/usr/bin/env python3
"""Entry point for the Galaga Clone game."""
from src.game import Game


def main():
    """Run the game."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
