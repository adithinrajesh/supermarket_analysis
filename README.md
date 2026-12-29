# Supermarket Basket Recommendation System

[![CI](https://github.com/adithinrajesh/supermarket_analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/adithinrajesh/supermarket_analysis/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)

A Flask web application that analyses ~38,000 supermarket transactions and recommends products based on co-purchase patterns. Item relationships are modelled as a weighted graph, which supports both "frequently bought with" recommendations for a single item and the most common product bundles.

![Recommendations and co-purchase network for "whole milk"](docs/app_screenshot.png)

## Features

- **Individual recommendations:** the items most often bought with a chosen product (for example, "items frequently bought with whole milk")
- **Bundled recommendations:** the most frequent itemsets of size 2 to 5
- **Co-purchase network:** an interactive query generates a NetworkX graph of the related items, with edge weights showing how often each pair was bought together
- **Typo-tolerant search:** case-insensitive input, with "Did you mean…" suggestions for unknown items
- **Logging:** requests are logged to the console and to `app_logs.log`

## How it works

| Step | Approach |
|---|---|
| Transactions | Rows are grouped by `Member_number` and `Date` into baskets (14,963 baskets, 167 unique items) |
| Data structure | Weighted undirected graph stored as an adjacency list; nodes are items, edge weights are co-purchase counts |
| Recommendations | Neighbours of an item sorted by edge weight |
| Bundles | Frequent itemset enumeration with `itertools.combinations` over the unique items in each basket |
| Exploration | Breadth-first search to find related items up to a given depth |
| Visualisation | Subgraph extraction, filtered to edges with weight ≥ 2, drawn with NetworkX and Matplotlib |

Self-loops in the graph show items bought more than once in the same basket. They appear in the visualisation but are never recommended.

## Getting started

Requires Python 3.9 or later.

```bash
git clone https://github.com/adithinrajesh/supermarket_analysis.git
cd supermarket_analysis
```

```bash
pip install -r requirements.txt
```

```bash
python app.py
```

Then open http://127.0.0.1:5000/ in your browser.

## Running tests

```bash
pytest -v
```

The suite covers data loading, graph construction, recommendations, bundles, BFS, formatting, graph rendering and the Flask routes.

## Project structure

```text
app.py                          Flask app and request handling
market_basket/
└── market_basket_graph.py      Graph construction, recommendation logic and visualisation
logging_setup.py                Console and file logging
templates/index.html            Web interface
data/supermarket_dataset.csv    Transaction data
tests/                          pytest suite
docs/                           Screenshots
```

## Dataset

A CSV of supermarket transactions with the columns `Member_number`, `Date` and `itemDescription`. Each row is one item purchased by a member on a given date.

## Tech stack

Python · Flask · pandas · NetworkX · Matplotlib · pytest
