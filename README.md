# 🌟 Elemental Archers

A magical twist on Angry Birds-style physics! Fight with magical bows and arrows across multiple epic levels featuring elemental magic, skill progression, and boss battles.

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2.6.1-red.svg)](https://www.pygame.org/)
[![Game](https://img.shields.io/badge/Game-Completed-green.svg)](#)

## 🎮 Game Overview

Elemental Archers combines classic physics-based gameplay with RPG elements. As a master archer, you'll wield six powerful elemental weapons (Fire, Ice, Earth, Wind, Lightning, Poison) to battle enemies, destroy castles, and defeat boss-level wizards in a campaign of magical warfare.

### 🎯 Core Features

#### ✨ Elemental Magic System
- **🔥 Fire Arrows**: Ignite flammable objects, deal burn damage over time
- **❄️ Ice Arrows**: Freeze enemies, create temporary ice platforms on water
- **🌍 Earth Arrows**: Double damage to structures, create temporary barriers
- **💨 Wind Arrows**: Massive speed boost, enhanced trajectory control
- **⚡ Lightning Arrows**: Chain damage to nearby enemies
- **☠️ Poison Arrows**: Spreads poison clouds that damage multiple targets

#### 🏆 RPG Progression
- **Skill Tree**: 8 unlockable skills with level-up mechanics
  - Fire Damage Boost, Ice Duration Extension
  - Earth Barrier Enhancement, Wind Power Amplification
  - Lightning Chain Extension, Poison Spread Radius
  - Arrow Speed & Extra Arrows
- **Element Unlocking**: Master basics to unlock advanced magic
- **Persistent Progression**: Earn skill points by completing levels

#### 🎪 Dynamic Gameplay
- **Weather System**: Calm, Windy, Rainy, and Stormy conditions affect arrow physics
- **Material Destruction**: Wood, stone, metal, and earthen structures with different properties
- **Boss Battles**: Epic fights with projectile-attacking wizards
- **Multiple Enemy Types**: Knights, Wizards, Archers, Dragons with unique behaviors

## 🚀 Quick Start

### Requirements
- **Python 3.7+**
- **Pygame 2.6.1+**

### Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/elemental-archers.git
cd elemental-archers

# Install dependencies
pip install pygame

# Run the game
python elemental_archers.py
```

### 📊 System Requirements
- **OS**: Windows, macOS, Linux
- **RAM**: 512MB minimum
- **Storage**: 1MB (just the Python file!)
- **Input**: Mouse and keyboard required

## 🎯 How to Play

### Main Menu Controls
- **S** - Start Game (Level Select)
- **K** - Skill Tree
- **L** - Direct Level Select
- **ESC** - Back to previous menu

### Gameplay Controls
- **Mouse**: Click and drag bowstring to aim and launch arrows
- **LEFT/RIGHT Arrows**: Cycle through unlocked elements
- **SPACE**: Activate special elemental ability (when arrow is mid-flight)
- **R**: Restart current level
- **ESC**: Return to main menu

### Game Mechanics

#### 🏃 Level Progression
1. **Level 1**: Basic Fire/Ice archery training
2. **Level 2**: Introduction to water mechanics
3. **Level 3**: Earth/Wind elements + Dragon enemies
4. **Level 4**: Lightning/Poison + Epic Boss Battle

#### ⚔️ Combat System
- Each level provides 4 arrows (upgradeable to 7)
- Different elements interact uniquely with materials:
  - Fire burns wood structures
  - Ice freezes water enemies
  - Earth deals extra damage to all materials
  - Wind ignores most environmental drag
- Score points by destroying enemies and structures

#### 🧙 Boss Mechanics
- Boss enemies have health bars and projectile attacks
- Dodge purple projectiles while targeting with elemental arrows
- Lightning chaining and poison spreading are especially effective against bosses

### 🏆 Winning Strategy
- **Early Game**: Master Fire/Ice combinations for basic victories
- **Mid Game**: Utilize Earth barriers for protection, Wind for precision shots
- **Late Game**: Chain Lightning and spread Poison for area control
- **Skill Priority**: Upgrade fire damage and arrow speed first, then maximize your arrows

## 📖 Game Features

### Detailed Elemental Effects

| Element | Special Ability | Best Against | Weather Interaction |
|---------|----------------|--------------|-------------------|
| 🔥 Fire | Sustained burn damage | Wood structures | Increased flaming in storms |
| ❄️ Ice | Freeze + Platform creation | Water-based enemies | Extended freeze duration |
| 🌍 Earth | Barrier creation | All structures | Massive barriers in calm weather |
| 💨 Wind | Trajectory boost | Distant targets | Extreme speed in windy weather |
| ⚡ Lightning | Chain to 3 targets | Multiple enemies | Enhanced chaining |
| ☠️ Poison | Area damage over time | Boss enemies | Widened spread radius |

### Skill Tree Details

#### Combat Skills
- **Fire Damage**: +20% damage per level (Max 5 levels)
- **Ice Duration**: Extended freeze time (Max 5 levels)
- **Earth Barrier**: Larger temporary barriers (Max 3 levels)
- **Wind Power**: Increased boost strength (Max 5 levels)

#### Advanced Skills
- **Lightning Chain**: Hit more targets (Max 3 levels)
- **Poison Spread**: Wider poison clouds (Max 3 levels)
- **Arrow Speed**: Faster projectile velocity (Max 5 levels)
- **Extra Arrows**: +1 arrow per level completion (Max 3 levels)

### Weather System
- **Calm**: Standard physics, reliable trajectories
- **Windy**: Rightward wind push, challenging precision shots
- **Rainy**: Wet surfaces, enhanced water mechanics
- **Stormy**: Heavy winds + lightning visual effects

## 🛠️ Technical Details

- **Engine**: Pure Python with Pygame
- **Physics**: Custom ballistic trajectory with gravity and drag
- **Graphics**: 2D sprite-less with procedural effects
- **Sound**: Pygame mixer ready (sound effects can be added)
- **File Size**: ~50KB compressed
- **Performance**: 60 FPS smooth gameplay

### Code Architecture
- **ElementalArchersExpanded**: Main game class
- **SkillTree**: RPG progression system
- **Arrow**: Physics and effect management
- **Enemy/Boss**: AI and combat mechanics
- **Block/Water**: Destructible environment
- **GameStates**: Menu navigation system

## 🔧 Customization

The game is built for easy expansion:

```python
# Add new elements
class NewElement(Enum):
    MY_ELEMENT = 7

# Add new skills
skill_tree.skills["new_skill"] = {"level": 0, "max_level": 5, "cost": 200}
```

## 🎨 Screenshots

*(Add screenshots here when available)*

## 🤝 Contributing

Feel free to enhance the game:
- Add sound effects and background music
- Create sprite-based graphics
- Implement online leaderboards
- Add more enemy types and levels
- Create mod support system

## 📜 License

This project is open-source. Feel free to use, modify, and distribute!

## Credits

- **Design & Development**: AI-assisted codebase
- **Physics Engine**: Custom implementation
- **Game Balance**: Iteratively tested

---

**Ready to become the Elemental Master Archer? Launch the game and begin your magical journey!** 🏹✨🔥❄️🌍💨⚡☠️
