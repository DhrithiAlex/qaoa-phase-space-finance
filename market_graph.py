"""Hypothetical weighted six-node graph. Labels and scores are illustrative; no real market measurements or routing interpretation."""

from __future__ import annotations


# ─────────────────────────────────────────────────────────────────────────
# Node metadata
# ─────────────────────────────────────────────────────────────────────────
VENUES = {
    0: {"label": "CME",    "hub": True,  "description": "Illustrative node; not venue data"},
    1: {"label": "LME",    "hub": True,  "description": "Illustrative node; not venue data"},
    2: {"label": "COMEX",  "hub": False, "description": "Illustrative node; not venue data"},
    3: {"label": "SGX",    "hub": False, "description": "Illustrative node; not venue data"},
    4: {"label": "TOCOM",  "hub": False, "description": "Illustrative node; not venue data"},
    5: {"label": "SHFE",   "hub": False, "description": "Illustrative node; not venue data"},
}

# ─────────────────────────────────────────────────────────────────────────
# Edge cost scores
# Each weight encodes: slippage × latency_penalty × liquidity_risk
# Higher weight = more expensive path = better to include in the cut
# ─────────────────────────────────────────────────────────────────────────
EDGES = [
    # (node_i, node_j, cost_weight)
    (0, 1, 1.2),
    (0, 2, 0.8),
    (0, 3, 2.5),
    (1, 2, 1.8),
    (1, 3, 1.4),
    (1, 5, 2.1),
    (2, 4, 3.0),
    (3, 4, 1.0),
    (3, 5, 1.6),
    (4, 5, 2.8),
]


def build_silver_futures_graph() -> nx.Graph:
    """
    Construct the hypothetical weighted graph.

    Returns
    -------
    G : nx.Graph
        Weighted undirected graph with node metadata.
    """
    import networkx as nx
    G = nx.Graph()

    for node_id, attrs in VENUES.items():
        G.add_node(node_id, **attrs)

    for u, v, w in EDGES:
        G.add_edge(u, v, weight=w)

    return G


def print_graph_summary(G: nx.Graph) -> None:
    """Print a human-readable summary of the graph."""
    print(f"  Nodes (venues)  : {G.number_of_nodes()}")
    print(f"  Edges (pathways): {G.number_of_edges()}")
    total_w = sum(d['weight'] for _, _, d in G.edges(data=True))
    print(f"  Total cost score: {total_w:.2f}")
    print(f"  Venues:")
    for n in G.nodes():
        hub = "★ hub" if G.nodes[n].get('hub') else "  node"
        print(f"    [{n}] {hub}  {G.nodes[n]['label']:6s} — {G.nodes[n]['description']}")
    print(f"  Edges (u, v, cost):")
    for u, v, d in sorted(G.edges(data=True), key=lambda x: -x[2]['weight']):
        lu = G.nodes[u]['label']
        lv = G.nodes[v]['label']
        print(f"    {lu:6s} ↔ {lv:6s}  cost={d['weight']:.1f}")
