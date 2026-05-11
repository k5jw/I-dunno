# I-dunno

A Brotato-esque top-down roguelike shooter game built with Pygame!

## Features

- **Wave-based Survival**: Survive increasingly difficult waves of enemies
- **Weapon System**: Multiple weapon types with different fire rates and spread patterns
  - Pistol: Fast, accurate
  - Rifle: Very fast, slight spread
  - Shotgun: Slow, high damage, wide spread
  - Rocket: Slow, massive damage
- **Progression System**: Gain experience, level up, and increase your stats
- **Dynamic Difficulty**: Enemy strength scales with wave number
- **Score Tracking**: Accumulate points by defeating enemies

## How to Play

### Controls
- **W/↑** - Move Up
- **S/↓** - Move Down
- **A/←** - Move Left
- **D/→** - Move Right
- **ESC** - Quit

### Gameplay
1. Survive waves of enemies for 30 seconds
2. Defeat enemies to gain experience and increase your score
3. Level up to gain health and unlock new weapons
4. Survive as many waves as possible!

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Game

```bash
python game.py
```

## Game Mechanics

- **Health**: You start with 100 HP. Get hit by enemies to lose health
- **Experience**: Defeating enemies grants experience points
- **Leveling**: Accumulate 100 * level XP to level up (gain 10 max HP)
- **Enemies**: Stronger enemies appear in higher waves
- **Auto-aim**: Your weapons automatically target the nearest enemy

## Future Features

- Multiple character classes
- Passive upgrades between waves
- Power-ups and special items
- Sound effects and music
- Particle effects
- Boss enemies

Enjoy the game!
