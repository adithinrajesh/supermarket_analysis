import pandas as pd
import pytest

from market_basket.market_basket_graph import (
    bfs_related_items,
    build_graph,
    format_bundled_results,
    format_individual_results,
    load_transactions,
    most_common_with,
    top_product_bundles,
    visualize_item_network_subgraph,
)

TRANSACTIONS = [
    ['bread', 'milk'],
    ['bread', 'eggs'],
    ['milk', 'bread'],
    ['eggs', 'bread', 'milk'],
]


def test_load_transactions_groups_by_member_and_date(tmp_path):
    csv_path = tmp_path / 'transactions.csv'
    pd.DataFrame(
        {
            'Member_number': [1, 1, 1, 2],
            'Date': ['01-01-2015', '01-01-2015', '02-01-2015', '01-01-2015'],
            'itemDescription': ['bread', 'milk', 'eggs', 'bread'],
        }
    ).to_csv(csv_path, index=False)

    transactions = load_transactions(csv_path)

    assert sorted(map(sorted, transactions)) == [['bread'], ['bread', 'milk'], ['eggs']]


def test_build_graph_is_symmetric_with_co_purchase_counts():
    graph = build_graph(TRANSACTIONS)

    assert graph['bread']['milk'] == 3
    assert graph['milk']['bread'] == 3
    assert graph['bread']['eggs'] == 2
    assert graph['eggs']['milk'] == 1


def test_most_common_with_ranks_by_frequency():
    graph = build_graph(TRANSACTIONS)

    result = most_common_with('bread', graph)

    assert result[0] == ('milk', 3)
    assert result[1] == ('eggs', 2)


def test_most_common_with_respects_top_n_and_unknown_items():
    graph = build_graph(TRANSACTIONS)

    assert len(most_common_with('bread', graph, top_n=1)) == 1
    assert most_common_with('caviar', graph) == []


def test_most_common_with_excludes_the_item_itself():
    graph = build_graph([['milk', 'milk', 'bread']])

    assert most_common_with('milk', graph) == [('bread', 2)]


def test_bfs_related_items_respects_depth():
    graph = build_graph([['a', 'b'], ['b', 'c'], ['c', 'd']])

    assert bfs_related_items('a', graph, max_depth=1) == {'b'}
    assert bfs_related_items('a', graph, max_depth=2) == {'b', 'c'}


def test_top_product_bundles_counts_unique_items_per_transaction():
    bundles = top_product_bundles(TRANSACTIONS + [['milk', 'milk']], top_n=2)

    assert bundles[0] == (('bread', 'milk'), 3)
    assert bundles[1] == (('bread', 'eggs'), 2)


def test_top_product_bundles_supports_larger_bundles():
    bundles = top_product_bundles(TRANSACTIONS, top_n=5, bundle_size=3)

    assert bundles == [(('bread', 'eggs', 'milk'), 1)]


def test_format_individual_results():
    assert format_individual_results([('milk', 3)]) == ['Milk — 3 times']


@pytest.mark.parametrize(
    'bundle, expected',
    [
        (('bread', 'milk'), 'Bread and Milk were bought together 4 times.'),
        (('bread', 'eggs', 'milk'), 'Bread, Eggs and Milk were bought together 4 times.'),
    ],
)
def test_format_bundled_results(bundle, expected):
    assert format_bundled_results([(bundle, 4)]) == [expected]


def test_visualize_item_network_subgraph_writes_png(tmp_path):
    graph = build_graph(TRANSACTIONS)
    output = tmp_path / 'graph.png'

    result = visualize_item_network_subgraph(graph, ['bread', 'milk', 'eggs'], filename=output)

    assert result == output
    assert output.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n'


def test_visualize_item_network_subgraph_returns_none_without_strong_edges(tmp_path):
    graph = build_graph([['a', 'b']])

    assert visualize_item_network_subgraph(graph, ['a', 'b'], filename=tmp_path / 'g.png') is None
