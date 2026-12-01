#Author: Stack Man
#Date: 11/1/2026
#Interface for reading JSON from filenames and returning as Room objects

import json
from json_to_rooms import json_to_rooms
from settings import *
from colors import ERROR, RESET, CAUTION, WARNING

from perf_counter import start_perf, end_perf, PerfType

import logging as log

FILENAMES = ["johngutter", "ancientcheese", "bloodsauce", "pizzascape",
            "fastfoodsaloon", "wasteyard", "funfarm", "oreganodesert", 
            "crustcove", "deepdish9", "gnomeforest", "golf",
            "ohshit", "freezer", "peppibotfactory", "thepigcity",
            "dontmakeasound", "pizzascare", "war", 
            "crumblingtowerofpizza", "trickytreat", "tutorial", "tutorial_noise"]

def parse_json_to_rooms_all(filenames):
    start_perf(PerfType.JSON)
    if not JSON_ROOMS_ALLOW_BRANCH_ROOMS:
        log.debug("%sWARNING: IGNORING BRANCH ROOMS IN PARSE!%s", WARNING, RESET)
    if not JSON_DOORS_ALLOW_TAXI_OR_ROCKET_DOORS:
        log.debug("%sWARNING: IGNORING TAXI AND ROCKET DOORS IN PARSE!%s", WARNING, RESET)
    if not JSON_DOORS_ALLOW_LOOP_DOORS:
        log.debug("%sWARNING: IGNORING LOOP DOORS IN PARSE%s", WARNING, RESET)
    if not JSON_ROOMS_ALLOW_NO_TRANSITION_ROOMS:
        log.debug("%sCAUTION: IGNORING NO TRANSITION ROOMS IN PARSE%s", CAUTION, RESET)
    if not JSON_ROOMS_ALLOW_LOOP_ROOMS:
        log.debug("%sCAUTION: IGNORING LOOP ROOMS IN PARSE%s", CAUTION, RESET)
    
    all_rooms = []
    
    for f in filenames: 
        filename = "json/" + f + ".json"
        new_rooms = parse_json_to_rooms(filename)
        all_rooms.extend(new_rooms)

    end_perf(PerfType.JSON)
    return all_rooms

def parse_json_to_rooms(filename):
    with open(filename, "r") as f:
        file = json.load(f)
        
        rooms = json_to_rooms(file)

        return rooms
    
    log.error(f"{ERROR}ERROR: failed to open file {filename}{RESET}")
    
    return []