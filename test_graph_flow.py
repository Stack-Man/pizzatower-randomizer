from json_parse import parse_json_to_rooms_all, FILENAMES
from graph_create import rooms_to_graph, FlowGraphHandler
from graph_flow import flow
from graph_objects import DoorNode, EdgeTraversal, StartExitType, Edge, Node, PathEdge,CombinedDoorNode
import networkx as nx
from colors import WARNING, CAUTION, RESET, CONTINUE
from enums import DoorType, DoorDir
from settings import TraversalMode

from perf_counter import print_perf
from json_parse import FILENAMES

from level_generate import get_SD_FG

import logging as log 

def test_flow():

    SD, FG = get_SD_FG(fn = FILENAMES, traversal_mode= TraversalMode.ARBITRARY_NO_RESTRICTIONS)
    #print_steps(graph, print_traversals=False)

    count_destinations_for_each_node(FG)

def count_destinations_for_each_node(FG: FlowGraphHandler):

    for N in FG.nodes():
        N : DoorNode | CombinedDoorNode

        log.debug("%s with %s destinations", N, len(N.steps.keys()))

        for D, Ts in N.steps.items():

            log.debug("%s to %s with %s traversals", N, D, len(Ts))

        

def count_all_traversals(FG: FlowGraphHandler):
    all = 0
    
    for N in FG.nodes():
        N: DoorNode | CombinedDoorNode

        for_N = 0

        

        for D, traversals in N.steps.items():
            if (for_N == 0):
                print(f"{WARNING}{N}:{RESET}")
            
            print(f"    {CONTINUE}{D}: {len(traversals)}{RESET}")
            
            for_N += len(traversals)

            for T in traversals:
               print(f"        {T}")

        if (for_N != 0):
            print(f"    TOTAL: {for_N} traversals")

        all += for_N

    print(f"Total: {all}")

def test_complete_graph():

    nodes = [

        DoorNode(DoorType.DOOR, DoorDir.NONE, StartExitType.START),
        DoorNode(DoorType.DOOR, DoorDir.NONE, StartExitType.EXIT),
        DoorNode(DoorType.BOX, DoorDir.UP, StartExitType.START),
        DoorNode(DoorType.BOX, DoorDir.UP, StartExitType.EXIT),
        DoorNode(DoorType.BOX, DoorDir.DOWN, StartExitType.START),
        DoorNode(DoorType.BOX, DoorDir.DOWN, StartExitType.EXIT)
    ]

    G = nx.DiGraph()

    G.add_nodes_from(nodes)

    for a in nodes:
        for b in nodes:
            if (a is not b):
                G.add_edge(a, b, object = Edge(a, b))

    return G


def print_steps(G: FlowGraphHandler, print_traversals: bool):

    print(f"STEPS of G:")

    for N in G.nodes():
        N : Node

        print(f"    {N}:")

        for destination, traversals in N.steps.items():
            print(f"        {N} > {destination}: {len(traversals)}")

    if (not print_traversals):
        return
    
    print(f"")

    for N in G.nodes():
            N : Node
    
            for destination, traversals in N.steps.items():
                print(f"{N} > {destination}: {len(traversals)}")

                for traversal in traversals:

                    print(f"    {traversal}")
    

from profiler import profile_test

profile_test(test_flow, logging=True)