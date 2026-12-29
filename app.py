import difflib
import os
import time

from flask import Flask, render_template, request, url_for

# Import market basket analysis utilities
# These functions handle data loading, graph construction, recommendation logic, formatting, and visualisation
from market_basket.market_basket_graph import (
    load_transactions,
    build_graph,
    most_common_with,
    top_product_bundles,
    visualize_item_network_subgraph,
    format_individual_results,
    format_bundled_results
)

from logging_setup import setup_logging

# Initialize logger
logger = setup_logging()


# Create Flask application instance
app = Flask(__name__)

# Resolve paths relative to this file so the app runs from any working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'supermarket_dataset.csv')
GRAPH_PATH = os.path.join(BASE_DIR, 'static', 'images', 'graph.png')

# --------------------------------
# Data Loading and Preprocessing 
# --------------------------------
transactions = load_transactions(DATA_PATH)
adjacency_list = build_graph(transactions)
known_items = sorted(adjacency_list.keys())


def parse_int(value, default, minimum, maximum):
    """Parse a form value as an int, falling back to a default and clamping to a range."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(maximum, number))

# --------------------------
# Main Application Route
# --------------------------
@app.route('/', methods=['GET', 'POST'])
def index():
    """
    Main route handling both page rendering and recommendation queries.
    Supports two modes:
    - Individual item recommendations
    - Bundled product recommendations
    """

    # Retrieve selected mode (individual or bundled)
    mode = request.form.get('mode')

    # Retrieve item entered by the user (if any)
    # Dataset items are lower-case, so normalise the query to match
    query_item = request.form.get('item', '').strip().lower()

    # Number of results to display (used in both modes)
    limit = parse_int(request.form.get('limit'), default=6, minimum=1, maximum=12)

    # Bundle size for bundled recommendations
    bundle_size = parse_int(request.form.get('bundle_size'), default=2, minimum=2, maximum=5)

    # Containers for results and graph image path
    results = []
    suggestions = []
    graph_file = None

    # ---------------------------------
    # Individual Recommendation Mode
    # ---------------------------------
    logger.info(f"Request received. Mode: {mode}, Item: '{query_item}', Limit: {limit}, Bundle size: {bundle_size}")

    if mode == 'individual' and query_item and query_item not in adjacency_list:
        # Unknown item: offer close matches from the dataset instead
        suggestions = difflib.get_close_matches(query_item, known_items, n=5, cutoff=0.5)
        if not suggestions:
            suggestions = [item for item in known_items if query_item in item][:5]
        results = [f"No purchases found for '{query_item}'."]

    elif mode == 'individual' and query_item:
        # Find items most frequently bought with the selected item
        top_items = most_common_with(query_item, adjacency_list, top_n=limit)

        # Format results into user-friendly sentences
        results = format_individual_results(top_items)

        # Prepare nodes for visualisation:
        # main queried item + its top related items
        nodes = [query_item] + [item for item, _ in top_items]

        # Generate and save the co-purchase network graph
        graph_file = visualize_item_network_subgraph(adjacency_list, nodes, filename=GRAPH_PATH)

    # -----------------------------
    # Bundled Recommendation Mode
    # -----------------------------
    elif mode == 'bundled' and transactions:
        # Identify top frequent product bundles of selected size
        top_bundles = top_product_bundles(
            transactions,
            top_n=limit,
            bundle_size=bundle_size
        )

        # Format bundle results for display
        results = format_bundled_results(top_bundles)

        # Collect all unique items from top bundles for graph visualisation
        nodes = set()
        for bundle, _ in top_bundles:
            nodes.update(bundle)

        # Generate network graph if there are items to display
        if nodes:
            graph_file = visualize_item_network_subgraph(
                adjacency_list,
                list(nodes),
                filename=GRAPH_PATH
            )

    # Serve the graph via Flask's static route; the timestamp stops browsers caching an old image
    graph_url = None
    if graph_file:
        graph_url = url_for('static', filename='images/graph.png', v=int(time.time()))

    # ----------------------
    # Render HTML Template
    # ----------------------
    return render_template(
        'index.html',
        mode=mode,
        query_item=query_item,
        limit=limit,
        bundle_size=bundle_size,
        results=results,
        suggestions=suggestions,
        graph_file=graph_url
    )

# --------------------------
# Application Entry Point
# --------------------------
if __name__ == '__main__':
    # Run Flask app in debug mode (development only)
    app.run(debug=True)