"""Tests for the root ADK 2.0 Workflow composition."""

from google.adk import Workflow


class TestRootAgentExport:
    def should_exist_and_be_importable(self):
        from app.components.agents.root.agent import root_agent

        assert root_agent is not None

    def should_be_a_workflow_instance(self):
        from app.components.agents.root.agent import root_agent

        assert isinstance(root_agent, Workflow)

    def should_have_configured_name(self):
        from app.components.agents.root.agent import root_agent
        from app.config.settings import settings

        assert root_agent.name == settings.AGENT_NAME

    def should_have_edges(self):
        from app.components.agents.root.agent import root_agent

        assert hasattr(root_agent, "edges")
        assert len(root_agent.edges) > 0


class TestRootAgentWiring:
    """Verify every node we expect is referenced in the workflow edges."""

    def _flatten_edge_references(self, edges):
        """Collect every node-like object referenced anywhere in an edges list."""
        refs = []
        for edge in edges:
            for part in edge:
                if isinstance(part, dict):
                    refs.extend(part.values())
                elif isinstance(part, str):
                    continue  # "START" sentinel
                else:
                    refs.append(part)
        return refs

    def should_reference_classifier(self):
        from app.components.agents.root.agent import root_agent
        from app.components.agents.root.subagents import classifier

        assert classifier in self._flatten_edge_references(root_agent.edges)

    def should_reference_calculator_agent(self):
        from app.components.agents.root.agent import root_agent
        from app.components.agents.root.subagents import calculator_agent

        assert calculator_agent in self._flatten_edge_references(root_agent.edges)

    def should_reference_time_agent(self):
        from app.components.agents.root.agent import root_agent
        from app.components.agents.root.subagents import time_agent

        assert time_agent in self._flatten_edge_references(root_agent.edges)

    def should_reference_dispatcher(self):
        from app.components.agents.root.agent import root_agent
        from app.components.nodes import dispatcher

        assert dispatcher in self._flatten_edge_references(root_agent.edges)

    def should_reference_formatter(self):
        from app.components.agents.root.agent import root_agent
        from app.components.nodes import formatter

        assert formatter in self._flatten_edge_references(root_agent.edges)

    def should_reference_apology_node(self):
        from app.components.agents.root.agent import root_agent
        from app.components.nodes import apology_node

        assert apology_node in self._flatten_edge_references(root_agent.edges)

    def should_start_from_start_sentinel(self):
        from app.components.agents.root.agent import root_agent

        first_edge = root_agent.edges[0]
        assert first_edge[0] == "START"
