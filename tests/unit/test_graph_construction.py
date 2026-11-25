import pytest

from src.graph.graph import create_workflow


@pytest.mark.unit
def test_graph_compiles_with_fake_dependencies(fake_retriever, fake_scanner_nodes):
    graph = create_workflow(fake_retriever, nodes=fake_scanner_nodes)

    assert graph.get_graph().nodes
