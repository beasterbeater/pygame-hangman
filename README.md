# Interactive Word-Guessing Game

An event-driven desktop word puzzle game built with Python and Pygame. The game features a custom graphical interface, clickable keyboard input, timed guesses, weighted scoring, and file-based word bank support.

## Features

- Custom Pygame interface with rendered hangman state, clickable keyboard, score display, timer, and replay menu
- Timed guessing system that penalizes missed time windows and incorrect guesses
- Weighted scoring system based on letter frequency, response timing, correct word guesses, and wrong-letter penalties
- File-based word bank loading with input validation
- Randomized non-repeating word selection across rounds
- Performance summary tracking score, wrong letters, correct words, remaining time, and correct-letter distribution

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt

## Technologies

- Python
- Pygame

## Motivation

This project was developed to practice event-driven programming, graphical user interface design, file validation, and game-state management in Python.