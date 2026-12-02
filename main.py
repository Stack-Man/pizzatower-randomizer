#Author: Stack Man
#Date: 11/9/2026

VERSION = "1.0"

#Run the program

#TODO:  sections of badland_5 and industrial_2 are separate rooms, forest_G5, kidsparty_floor4_3
#badland_5 already split into badland_5 badland_5_2 and badland_5_3 
#industrial 2 split into industrial_2 and industrial_2_2
#forest_G5 and forest_G5_2
#kidsparty_floor4_3 and kidsparty_floor4_3_2

#handle this during game logic

#TODO: special handling for using taxi rooms as branches

#TODO: 

#TODO: self loop for freezer_9, forest_G1, need special handling for specifically identifying the one specific TW path that can work

#TODO: Self key loop for ruins_1, crust cove, medieval_6, fast food saloon

#TODO: saloon_5 has a separate path for PT from the same room and a loop door for a topping

#TODO: collect data on most commonly failed path connections during generation
#to get an idea of what type of edges are most valuable and we should avoid using

import argparse
from settings import TraversalMode, GrowthMode
import logging as log
import log_config
import random
from json_parse import FILENAMES
from level_generate import generate_levels
from json_output import output_levels

tmode_desc = "How rooms connect to each other."
tmode_PERFECT = "      PERFECT: Exact match only. (Least successful)."
tmode_DIRECTIONAL = "      DIRECTIONAL: Directions must match."
tmode_DIRECTIONAL_OR_DOORS = "      DIRECTIONAL_OR_DOORS: Directions must match or be a door."
tmode_NO_TURNAROUNDS = "      NO_TURNAROUNDS: Directions cannot flip you around. (Default)"
tmode_NO_RESTRICTIONS = "      NO_RESTRICTIONS: No restrictions. (Most successful)."

tmode_help = tmode_desc + "\n" + tmode_PERFECT + "\n" + tmode_DIRECTIONAL + "\n" + tmode_DIRECTIONAL_OR_DOORS + "\n" + tmode_NO_TURNAROUNDS + "\n" + tmode_NO_RESTRICTIONS

gmode_desc = "How level growth is priotizied."
gmode_EQUAL_GROWTH = "      EQUAL_GROWTH: Every level/segment is grown once before repeating."
gmode_EQUAL_LENGTH = "      EQUAL_LENGTH: Shortest level/segment is grown first. (Default)"

gmode_help = gmode_desc + "\n" + gmode_EQUAL_GROWTH + "\n" + gmode_EQUAL_LENGTH

desc = "Generate a randomizer seed." + " V " + VERSION + " " + "Created By Stack Man."


def init_parser():
    parser = argparse.ArgumentParser(description=desc, formatter_class=argparse.RawTextHelpFormatter)

    parser.add_argument("-s", "--seed", type = int, help="Randomization Seed. Blank is random seed.")
    parser.add_argument("-t", "--traverse_mode",  type = str, default = "NO_TURNAROUNDS", help=tmode_help)
    parser.add_argument( "-g", "--growth_mode", type = str, default= "EQUAL_LENGTH", help=gmode_help)
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output")

    return parser

def main():

    try:
        parser = init_parser()
        args = parser.parse_args()

        if (args.verbose): #restrict console to just INFO if not verbose
            log_config.handler.setLevel(log.DEBUG)
        else:
            log_config.handler.setLevel(log.INFO)

        t_mode = get_t_mode(args.traverse_mode)
        g_mode = get_g_mode(args.growth_mode)
        seed = get_seed(args.seed)

        log.info("Generating Levels. %s, %s, %s", t_mode, g_mode, seed)

        levels = generate_levels(FILENAMES, t_mode, g_mode, seed)

        print_levels(levels)

        output_levels(levels, t_mode, g_mode, seed, VERSION)

    except Exception as e:
        log.exception(e)
        log.exception("An error occurred! Dumping debug logs to file.")
        

def clean(arg: str):
    return "".join(arg.split()).lower()

def get_t_mode(arg: str):

    match clean(arg):
        case "perfect":
            return TraversalMode.PERFECT
        case "directional":
            return TraversalMode.DIRECTIONAL
        case "directional_or_doors" | "directionalordoors":
            return TraversalMode.DIRECTIONAL_OR_DOORS
        case "no_turnarounds" | "noturnarounds":
            return TraversalMode.NO_TURNAROUNDS
        case "no_restrictions" | "norestrictions":
            return TraversalMode.NO_RESTRICTIONS
        case _:
            log.warning("Traversal Mode %s is invalid! Defaulting to NO_TURNAROUNDS", arg)
            return TraversalMode.NO_TURNAROUNDS

def get_g_mode(arg: str):

    match clean(arg):
        case "equal_growth" | "equalgrowth" :
            return GrowthMode.EQUAL_GROWTH
        case "equal_length" | "equallength" :
            return GrowthMode.EQUAL_LENGTH
        case _:
            log.warning("Growth Mode %s is invalid! Defaulting to EQUAL_LENGTH", arg)
            return GrowthMode.EQUAL_LENGTH

def get_seed(seed):

    if (seed is None):
        random.seed()
        return random.randint(0, 1000000)
    else:
        return seed

def print_levels(levels):

    log.info("Generated %s levels", len(levels))

    for L in levels:
        log.debug(L)

main()