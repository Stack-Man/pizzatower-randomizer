from enum import Enum
from json_keys import *

class BranchType(Enum):
    NONE = 0
    START = 1
    END = 2
    ANY = 3
    MID = 4
    FORCED_ANY = 5
    FORCED_START = 6
    FORCED_END = 7
    EXTRA_ANY = 8
    EXTRA_START = 9
    EXTRA_END = 10
 
class PathTime(Enum):
    BOTH = "BOTH"
    PIZZATIME = "PIZZATIME"
    NOTPIZZATIME = "NOTPIZZATIME"
    
class DoorType(Enum):
    NONE = "N"
    HORIZONTAL = "H"
    VERTICAL = "V"
    DOOR = "D"
    BOX = "B"
    SECRET = "S"
    ROCKET = "R"
    TAXI = "T"
    LEVELDOOR = "L"
    ANY = "ANY"
    A = "A"
    B = "B"
    C = "C"
    D = "D"
    A2 = "A2"
    B2 = "B2"
    C2 = "C2"
    D2 = "D2"
    
class DoorDir(Enum):
    NONE = "N"
    UP = "U"
    DOWN = "D"
    LEFT = "L"
    RIGHT = "R"
    ANY = "A"

class AccessType(Enum):
    ANY = 0
    STARTONLY = 1
    EXITONLY = 2

class RoomType(Enum):
    ANY = 0
    NORMAL = 1
    BRANCH = 2
    ENTRANCE = 3
    JOHN = 4
    LOOP = 5
    WAR_START = 6
    WAR_EXIT = 7
    CTOP_START = 8
    CTOP_EXIT = 9

class StartExitType(Enum):
    START = "S"
    EXIT = "E"

class TraversalType(Enum):
    PIZZATIME = 0
    NOTPIZZATIME = 1
    OW = 2
    ANY = 3
    INVALID = 4

class ExceptionType(Enum):
    NONE = 0
    BADLANDS_5A_B = 1
    TRICKYTREAT_6_A = 2
    CHATEAU_5_C = 3

class PowerupType(Enum):
    NONE = "NONE"
    SATAN = "SATAN"
    GUSTAVO = "GUSTAVO"
    SHOTGUN = "SHOTGUN"
    ROCKET = "ROCKET"
    GHOSTKING = "GHOSTKING"
    GHOSTKING_BALL = "GHOSTKING BALL"
    BARREL = "BARREL"