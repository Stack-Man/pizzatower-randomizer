#This file contains settings parameters related to level generation

from enum import Enum

#JSON

#a "loop" door is any transition that loops to itself in the standard loop, such as Gerome doors
JSON_DOORS_ALLOW_LOOP_DOORS = True 

JSON_DOORS_ALLOW_TAXI_OR_ROCKET_DOORS = True

#ignore rooms that have only one transition (and aren't Pillar John or Entrance rooms)
JSON_ROOMS_ALLOW_LOOP_ROOMS = False

#ignore rooms that have no transitions (secrets)
JSON_ROOMS_ALLOW_NO_TRANSITION_ROOMS = False

#ignore rooms that are branches
JSON_ROOMS_ALLOW_BRANCH_ROOMS = True

#rooms that are not normally branch rooms can be used as such
JSON_USE_EXTRA_BRANCHES = True

#Disallow non extra branches while allowing extra ones for testing
JSON_DISALLOW_NON_EXTRA_BRANCHES = False

#How transitions between rooms can connect
class TraversalMode(Enum):
    NONE = 0
    PERFECT = 1 #Match transitions with the same type and consistent directions
    DIRECTIONAL = 2 #Match transitions that have consistent directions, but possibly different types
    DIRECTIONAL_OR_DOORS = 5 #Match transitions that have consistent directions, but possibly different types, or to a door
    NO_TURNAROUNDS = 3 #Match transitions in any way, but don't allow left/left, right/right, up/up, or down/down
    NO_RESTRICTIONS = 4 #Match transitions in any way


GRAPH_TRAVERSAL_MODE = TraversalMode.PERFECT

#Priority for how levels are grown
class GrowthMode(Enum):
    EQUAL_GROWTH = 0 #to each level/segment once before repeat
    EQUAL_LENGTH = 1 #to shortest level/segment next

LEVEL_GROWTH_MODE = GrowthMode.EQUAL_LENGTH
    