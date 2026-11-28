#Author: Stack Man
#Date: 11/4/2026

#Combine nodes and edges in the flow graph to reduce node and edge count and improve flow performance.
#START nodes with the same set of parents should combine.
#EXIT nodes with the same set of children should combine.
#PathEdges should continue to connect their original node, or the new combined node if it was replaced.
#Edges should combine if their start and end nodes are the same after combination

#Steps:
#1. For every pair of start nodes, combine those that have the same list of parents
#1b. repeat until no more new nodes are created

#2. For every pair of exit nodes, combine those that have the same list of children
#2b. repeat until no more new nodes are created

#3. For every edge in the graph, replace its original start and end node with the
#new combined nodes that contain their original node, if it was created

#4. For every edge taht shares the same start and end nodes, keep one and combine their lists of paths

#Pseduocode:
# For a, b in G.nodes
#   if a != b and a & b not in modified_nodes
#       if a & b == START
#           if a.parents == b.parents
#               ab = a + b
#               new_nodes += ab
#       else if a & b == EXIT
#           if a.children ==b.children
#               ab = a + b
#               new_nodes += ab
#
# new_G = new_nodes + unchanged_nodes
# if new_G.nodes < G.nodes
#   collapse(new_G)
#
# for edge in G
#   edge.a = G.node.contains_a
#   edge.b = G.node.contains_b
#
# for U, V in G.edges
#   if U.start == V.start and U.end == V.end
#       UV = U + V

import networkx as nx
from graph_objects import DoorNode, CombinedDoorNode, PathEdge, TransitionEdge
from graph_create import graph_from_nodes_and_edges, FlowGraphHandler
from enums import StartExitType
from colors import ERROR, RESET

import logging as log

from pairs import pairs

def collapse_all_nodes_and_edges(FG: FlowGraphHandler):
    old_nodes = list(FG.nodes())
    old_edges = get_edges(FG)
    old_count = len(old_nodes)
    
    #Store list of parents/children in each node for easy access 
    #without reconstructing the graph each loop
    for n in old_nodes:
        n: DoorNode | CombinedDoorNode

        if (n.se_type == StartExitType.START):
            for p in FG.predecessors(n):
                n.parents.append(p)

        elif (n.se_type == StartExitType.EXIT):
            for c in FG.successors(n):
                n.children.append(c)

    new_nodes = collapse_nodes_repeat(old_nodes, FG)

    
    old_edge_count = len(old_edges)
    #updated_edges = update_edge_nodes(old_edges, new_nodes)
    #new_edges = collapse_edges_repeat(updated_edges)
    node_mapping = get_mapping(old_nodes, new_nodes)
    new_edges = collapse_edges_single_pass(old_edges, node_mapping)
    update_path_references(new_edges)

    new_G = graph_from_nodes_and_edges(new_nodes, new_edges)

    

    print(f"G {old_count} nodes and {old_edge_count} edges collapse to {len(new_nodes)} nodes and {len(new_edges)} edges")

    FG.G = new_G

    return FG

def get_mapping(old_nodes: list[DoorNode], new_nodes: list[DoorNode | CombinedDoorNode]):

    node_mapping : dict[DoorNode, DoorNode | CombinedDoorNode] = {}

    for ON in old_nodes:

        NN = node_containing_node(ON, new_nodes)
        node_mapping[ON] = NN

    return node_mapping

def collapse_nodes_repeat(old_nodes: list[DoorNode|CombinedDoorNode], FG: FlowGraphHandler):
    new_nodes = old_nodes

    while (True):
        last_nodes = new_nodes
        new_nodes = collapse_nodes(new_nodes, FG)

        print(f"collapsed {len(last_nodes)} nodes to {len(new_nodes)}", flush = True)

        #repeat until new_nodes stops shrinking
        if (len(new_nodes) >= len(last_nodes)):
            break

    return new_nodes

def collapse_nodes(nodes: list[DoorNode|CombinedDoorNode], FG: FlowGraphHandler):
    new_nodes = []

    for n in nodes:
        n.combined = False

    #combine every pair of nodes with the same parents/children that hasnt already been combined
    for a, b in pairs(nodes):

        if not a.combined and not b.combined:
            #same se_type and either start with same parents or exit with same children

            #must be same type
            if (a.se_type != b.se_type):
                #print(f"    {a} and {b} are not the same se_type {a.se_type} vs {b.se_type}")
                continue

            #lists of parents or children are the same
            if ((a.se_type == StartExitType.START and same_lists(a.parents, b.parents)) or
                (a.se_type == StartExitType.EXIT and same_lists(a.children, b.children))):
                #print(f"    {a} and {b} are collapsed")
                new_node = create_combined_node(a, b, FG)
                new_nodes.append(new_node)
                a.combined = True
                b.combined = True
            #else:
                #print(f"    {a} and {b} do not have the same lists of parents {a.parents} vs {b.parents}")
                #print(f"    OR {a} and {b} do not have the same lists of children {a.children} vs {b.children}")

                
    #add every node that wasn't combined
    #nodes that weren't combined this round may be combined
    #next round with a combined node,
    #so we should re-check every round
    for n in nodes:
        if not n.combined:
            new_nodes.append(n)

    return new_nodes

def create_combined_node(a: DoorNode | CombinedDoorNode, b: DoorNode | CombinedDoorNode, FG: FlowGraphHandler):

    all_nodes = []

    if (type(a) == CombinedDoorNode):
        all_nodes.extend(a.nodes)
    else:
        all_nodes.append(a)

    if (type(b) == CombinedDoorNode):
        all_nodes.extend(b.nodes)
    else:
        all_nodes.append(b)

    new_node = CombinedDoorNode(all_nodes, a.se_type)

    #update index for all nodes in combined node 
    #to be the created combined node
    for N in all_nodes:
        FG.node_index[N] = new_node

    #only the parents or the children are shared
    if (new_node.se_type == StartExitType.START):
        new_node.parents = a.parents
    elif (new_node.se_type == StartExitType.EXIT):
        new_node.children = a.children

    return new_node

def same_lists(list_a: list[DoorNode|CombinedDoorNode], list_b: list[DoorNode|CombinedDoorNode]):

    #all a is in b
    for a in list_a:
        if a not in list_b:
            return False

    #all a is in b but b has more than a
    if len(list_a) < len(list_b):
        return False

    return True

def get_edges(FG: FlowGraphHandler):
    edges = []

    for U, V in FG.edges():

        obj = FG.get_edge_data(U, V)["object"]
        edges.append(obj)

        #log.debug("Got Edge from %s to %s of type %s", U, V, type(obj))

    return edges


def update_edge_nodes(old_edges: list[PathEdge|TransitionEdge], new_nodes: list[DoorNode | CombinedDoorNode]):

    updated_edges = []

    for edge in old_edges:

        new_start = node_containing_node(edge.start_node, new_nodes)
        new_end = node_containing_node(edge.end_node, new_nodes)

        edge.start_node = new_start
        edge.end_node = new_end

        updated_edges.append(edge)

    return updated_edges

def node_containing_node(node: DoorNode | CombinedDoorNode, nodes: list[DoorNode | CombinedDoorNode]):

    for candidate in nodes:
        if node in candidate:
            return candidate

    print(f"{ERROR}ERROR: could not find node containing {node} in node_containing_node in graph_collapse.py{RESET}")

    return node

def collapse_edges_single_pass(old_edges: list[PathEdge | TransitionEdge], node_mapping : dict[DoorNode, DoorNode | CombinedDoorNode]):

    edge_groups = {}

    #for edge in old_edges:
    
        #log.debug("Old edge: %s to %s", edge.start_node, edge.end_node)

    for edge in old_edges:
        if (type(edge.start_node) != DoorNode or type(edge.end_node) != DoorNode):
            raise NotImplementedError("Tried to collapse edge that already used CombineDoorNode!")

        #get combined nodes of edge
        start = node_mapping[edge.start_node]
        end = node_mapping[edge.end_node]


        key = (start, end)

        if key not in edge_groups:
            edge_groups[key] = edge

            # Create a new edge with the reassigned endpoints
            if type(edge) == PathEdge:
                #log.debug("added PathEdge %s to %s", start, end)
                new_edge = PathEdge(start, end)
                new_edge.set_paths(
                    list(edge.TW),
                    list(edge.OW),
                    list(edge.PT),
                    list(edge.NPT)
                )
            else:
                #log.debug("added TransitionEdge %s to %s", start, end)
                new_edge = TransitionEdge(start, end)

            edge_groups[key] = new_edge

        else:
            # Combine the edge data
            if type(edge) == PathEdge:
                #log.debug("Combined PathEdge %s to %s", start, end)
                existing = edge_groups[key]

                existing.TW.extend(edge.TW)
                existing.OW.extend(edge.OW)
                existing.PT.extend(edge.PT)
                existing.NPT.extend(edge.NPT)

    return list(edge_groups.values())

def update_path_references(new_edges: list[PathEdge | TransitionEdge]):

    for edge in new_edges:

        if (type(edge) == PathEdge):

            PLs = [edge.TW, edge.OW, edge.NPT, edge.PT]

            for PL in PLs:

                for P in PL:

                    P.edge = edge