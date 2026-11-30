#Author: Stack Man
#Date: 11/11/2026

#select rooms and paths to fill the edges of the traversal

from json_objects import Path
from graph_objects import EdgeTraversal, PathEdge, TransitionEdge, PathList
from level_objects import RoomSelection, RoomPath
from enums import TraversalType, PathTime

import logging as log

from colors import CONTINUE, RESET

#select rooms from path list without removing them from the path list
#select rooms and track used room names to avoid reusing the same room
def select_rooms_non_empty(traversal: EdgeTraversal, traversal_type: TraversalType):
    #store matches by edge so that they
    #can be reconsructed afterwards even
    #if we do it out of order due to DB matching
    matching : dict[PathEdge, RoomPath] = {} 
    matching_DB = traversal.get_matching(traversal_type)
    has_DB_matching = len(matching_DB.keys()) != 0

    if (has_DB_matching):
        matching = select_rooms_from_matching(traversal, traversal_type, matching_DB)

    room_paths : list[RoomPath] = []
    used_rooms : list[str] = []


    for edge in traversal.edges:

        #no selection for transition edges
        if (type(edge) == TransitionEdge):
            continue

        elif (type(edge) == PathEdge):
            #skip DB edges that are already in the matchign
            if (has_DB_matching):
                if edge in matching:
                    used_rooms.append(matching[edge].room.name)
                    continue

            found = False

            for path in get_path_from_path_lists_non_empty(edge.get_path_lists(traversal_type)):

                if (path.room_name not in used_rooms):
                    #track used room names since
                    #we don't clean immediately
                    used_rooms.append(path.room_name)

                    #log.debug("Selected Path %s of room %s", path, path.room)

                    rp = RoomPath(path.room, path)

                    if (path.room.name == "street_3"):
                        log.debug("%sConsumed street_3 for edge %s%s", CONTINUE, edge, RESET)

                    #if matching, store edge, RP in matching
                    if (has_DB_matching):
                        log.debug("used room %s for edge %s", path.room.name, edge)
                        matching[edge] = rp
                    #use list directly if no DB matching
                    else: 
                        room_paths.append(rp)

                    #exit to next edge
                    found = True
                    break
                else:
                    log.debug("CANT use room %s for edge %s", path.room.name, edge)

            #failed to choose path for edge
            #should never happen if impossible bookings
            #are properly avoided (currently, NOT)
            if (not found):
                log.debug("Edge stats: %s", edge.stats(traversal_type))
                log.debug(f"Edge {edge} was not in matching despite having a DB matching!")

                log.debug("Edges: %s, Matching: %s", len(traversal), len(matching.keys()))

                for K, V in matching.items():
                    log.debug("%s: %s", K, V)

                has_matching = False

                raw_matching = traversal.get_matching(traversal_type)

                log.debug("Edges: %s, RAW Matching: %s", len(traversal), len(raw_matching.keys()))
                
                for K, V in raw_matching.items():
                    log.debug("%s: %s", K, V)

                log.debug("REDOING BG: %s", traversal_type)

                match traversal_type:
                    case TraversalType.ANY:
                        has_matching = traversal.bipartiteTW.check_for_valid_matching(debug = True)
                    case TraversalType.NOTPIZZATIME:
                        has_matching = traversal.bipartiteNPT.check_for_valid_matching(debug = True)
                    case TraversalType.PIZZATIME:
                        has_matching = traversal.bipartitePT.check_for_valid_matching(debug = True)

                debug_matching = traversal.get_matching(traversal_type)

                log.debug("Edges: %s, Matching: %s, has_matching: %s", len(traversal), len(debug_matching.keys()), has_matching)
                
                for K, V in debug_matching.items():
                    log.debug("%s: %s", K, V)

                

                raise LookupError("No non-used path for edge but selection should be possible")
        
        else:

            raise ValueError(f"Edge not of type Transition or Path but {str(type(edge))}")

    #reconstruct room paths list from matching dict
    if (has_DB_matching):
        for edge in traversal:
            if (type(edge) == PathEdge):
                room_paths.append(matching[edge])

    return RoomSelection(room_paths)

def select_rooms_from_matching(traversal: EdgeTraversal, traversal_type: TraversalType, string_matching: dict[PathEdge, str], debug: bool = False):

    result_matching : dict[PathEdge, RoomPath] = {} 

    for edge in string_matching.keys():

        #from edge, get the room name and path that matches the edeg and traversal type
        path_lists = edge.get_path_lists(traversal_type)
        target_room_name = string_matching[edge]

        found = False

        i = 0

        for PL in path_lists:

            i += 1

            log.debug("PL %s of %s", i, len(path_lists))
            
            for P in PL:

                #on target path found, braek out of loop
                if P.room_name == target_room_name and matches_traversal_type(P, traversal_type):
                    result_matching[edge] = RoomPath(P.room, P)
                    log.debug("Found room %s for edge %s, was looking for %s", P.room, edge, target_room_name)
                    found = True
                    break
                elif P.room_name == target_room_name:
                    log.debug("Found room %s for edge %s but didnt match traversal type?", P.room, edge)
                else:
                    log.debug("%s of %s was not match %s", P.room, edge, target_room_name)

            #path was found, stop
            if (found):
                break

        if (not found): 

            log.debug("Failed Matching of %s items:", len(string_matching.items()))

            for K, V in string_matching.items():
                log.debug("%s to %s", K, V)
            
            raise LookupError(f"Edge {edge} was in matching keys but has no match, was looking for {string_matching[edge]}!")

    return result_matching

def matches_traversal_type(path: Path, traversal_type: TraversalType):
    

    match traversal_type:
        case TraversalType.ANY:
            return not path.oneway and path.get_path_time() == PathTime.BOTH
        case TraversalType.NOTPIZZATIME:
            return path.get_path_time() in [PathTime.NOTPIZZATIME, PathTime.BOTH]
        case TraversalType.PIZZATIME:
            return path.get_path_time() in [PathTime.PIZZATIME, PathTime.BOTH]
        case TraversalType.OW:
            return path.get_path_time == path.get_path_time() == PathTime.BOTH
            
                    
        
    
def get_path_from_path_lists_non_empty(path_lists: list[PathList]):

    #TODO: biased towards NDB rooms

    i = 0

    for pl in path_lists:

        for p in pl.NDB:
            i += 1
            yield p

        for p in pl.DB:
            i += 1
            yield p

    if (i == 0):
        raise RuntimeError(f"get_path_from_path_lists called on lists with 0 paths amongst them")


           


        
            