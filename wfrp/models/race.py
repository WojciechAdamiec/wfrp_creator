from enum import Enum


NUMBER_OF_RACE_STATS = 10


class Size(Enum):
    TINY = f"TINY"
    LITTLE = f"LITTLE"
    SMALL = f"[red]SMALL[/red]"
    AVERAGE = f"[cyan]AVERAGE[/cyan]"
    LARGE = f"[green]LARGE[/green]"
    ENORMOUS = f"ENORMOUS"
    MONSTROUS = f"MONSTROUS"


class Wounds(Enum):
    SMALL = "(2x[red]TB[/red])+[deep_sky_blue1]WPB[/deep_sky_blue1]"
    REGULAR = "[green]SB[/green]+(2x[red]TB[/red])+[deep_sky_blue1]WPB[/deep_sky_blue1]"
    BIG = "2x([green]SB[/green]+(2x[red]TB[/red])+[deep_sky_blue1]WPB[/deep_sky_blue1])"
    

class Race:
    def __init__(
        self,
        name: str,
        size: Size,
        weapon_skill: int,
        ballistic_skill: int,
        strength: int,
        toughness: int,
        initiative: int,
        agility: int,
        dexterity: int,
        intelligence: int,
        willpower: int,
        fellowship: int,
        fate: int,
        resilience: int,
        extra_points: int,
        movement: int,
        wounds: Wounds,
    ):
        self._name = name
        self._size = size

        self._weapon_skill = weapon_skill
        self._ballistic_skill = ballistic_skill
        self._strength = strength
        self._toughness = toughness
        self._initiative = initiative
        self._agility = agility
        self._dexterity = dexterity
        self._intelligence = intelligence
        self._willpower = willpower
        self._fellowship = fellowship

        self._fate = fate
        self._resilience = resilience
        self._extra_points = extra_points
        self._movement = movement
        self._wounds = wounds
    
    @property
    def NAME(self) -> str:
        return self._name
    
    @property
    def SIZE(self) -> str:
        return self._size.value
    
    @property
    def WS(self) -> int:
        return self._weapon_skill

    @property
    def BS(self) -> int:
        return self._ballistic_skill
    
    @property
    def S(self) -> int:
        return self._strength
    
    @property
    def T(self) -> int:
        return self._toughness
    
    @property
    def I(self) -> int:
        return self._initiative
    
    @property
    def AG(self) -> int:
        return self._agility
    
    @property
    def DEX(self) -> int:
        return self._dexterity
    
    @property
    def INT(self) -> int:
        return self._intelligence
    
    @property
    def WP(self) -> int:
        return self._willpower
    
    @property
    def FEL(self) -> int:
        return self._fellowship
    
    @property
    def FATE(self) -> int:
        return self._fate
    
    @property
    def RESILIENCE(self) -> int:
        return self._resilience
    
    @property
    def EXTRA_POINTS(self) -> int:
        return self._extra_points
    
    @property
    def MOVEMENT(self) -> int:
        return self._movement
    
    @property
    def WOUNDS(self) -> str:
        return self._wounds.value
