#Author: Stack Man
#Date: 11/11/2026

#select rooms and paths to fill the edges of the traversal

from json_objects import Path
from graph_objects import EdgeTraversal, PathEdge, TransitionEdge, PathList
from level_objects import RoomSelection, RoomPath
from enums import TraversalType, PathTime

import logging as log

from colors import CONTINUE, RESET

debug_edge = "(, B N S, D N S, R N S, T N S)--(, B N E, D N E, R N E, T N E)"

#select rooms from path list without removing them from the path list
#select rooms and track used room names to avoid reusing the same room
def select_rooms_non_empty(traversal: EdgeTraversal, traversal_type: TraversalType):
    #store matches by edge so that they
    #can be reconsructed afterwards even
    #if we do it out of order due to DB matching
    matching : dict[PathEdge, RoomPath] = {} 

    matching = select_rooms_from_matching(traversal, traversal_type)

    room_paths : list[RoomPath] = []
    used_rooms : list[str] = []

    #edges in matching may be after
    #edges not in matching, so we need
    #to fill list first
    for E, R in matching.items():
        used_rooms.append(R.room.name)

    for edge in traversal.edges:

        #no selection for transition edges
        if (type(edge) == TransitionEdge):
            continue

        elif (type(edge) == PathEdge):
            #skip DB edges that are already in the matching
            if edge in matching:
                continue

            found = False

            for path in get_path_from_path_lists_non_empty(edge.get_path_lists(traversal_type)):

                if (path.room_name not in used_rooms):
                    
                    
                    #track used room names since
                    #we don't clean immediately
                    used_rooms.append(path.room_name)

                    matching[edge] = RoomPath(path.room, path)

                    if (path.room_name == "medieval_6"):
                        log.debug("==============SELECTED MEDIEVAL_6 NOT FROM MATCHING")
  
                    #exit to next edge
                    found = True
                    break

            #failed to choose path for edge
            #should never happen if impossible bookings
            #are properly avoided (currently, NOT)
            if (not found):
                raise LookupError("No non-used path for edge but selection should be possible")
        
        else:

            raise ValueError(f"Edge not of type Transition or Path but {str(type(edge))}")

    #reconstruct room paths list from matching dict
    for edge in traversal:
        if (type(edge) == PathEdge):
            room_paths.append(matching[edge])

    return RoomSelection(room_paths)

def select_rooms_from_matching(traversal: EdgeTraversal, traversal_type: TraversalType):

    string_matching = traversal.get_matching(traversal_type)

    result_matching : dict[PathEdge, RoomPath] = {} 
    used_rooms : set[str] = set()

    for edge in string_matching.keys():

        #from edge, get the room name and path that matches the edeg and traversal type
        path_lists = edge.get_path_lists(traversal_type)
        target_room_name = string_matching[edge]

        found = False

        i = 0

        for PL in path_lists:

            i += 1

            for P in PL:

                #on target path found, braek out of loop
                if P.room_name == target_room_name and matches_traversal_type(P, traversal_type):
                    result_matching[edge] = RoomPath(P.room, P)
                    found = True

                    if (P.room_name in used_rooms):
                        raise NotImplementedError(f"{P.room_name} was already used in this selection from matching for {traversal} of type {traversal_type}")
                    
                    used_rooms.add(P.room_name)

                    if (P.room_name == "medieval_6"):
                        log.debug("==============SELECTED MEDIEVAL_6 FROM MATCHING")

                    break

            #path was found, stop
            if (found):
                break

        if (not found): 

            log.debug("Couldn't find match %s for %s of type %s", target_room_name, edge, traversal_type)
            log.debug("of Traversal %s", traversal)
            log.debug("Edge: %s", edge)

            for PL in path_lists:
                log.debug("     PL %s:", id(PL))
                for P in PL:
                    log.debug("         %s %s", P.room_name, P)


            log.debug("Edge: %s", edge)
            all_lists = [edge.PT, edge.NPT, edge.OW, edge.TW]
            
            for PL in all_lists:
                log.debug("     PL %s:", id(PL))
                for P in PL:
                    log.debug("         %s %s", P.room_name, P)
            
            raise LookupError(f"Couldn't find match {target_room_name} for {edge}")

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


           


        
            