"""The composition model: the contract of a composition and its base class.

A composition builds the workflow of one pipeline from its movements. ``build`` makes
one workflow with all the movements; ``build_multi_dag`` makes one workflow for each
movement. ``play`` and ``multi_play`` are their other names. Each concrete composition
has an ``auto_play()`` that calls ``play`` with its own movement builder, and
``build_workflow`` calls ``auto_play()``.
"""

from collections.abc import Callable, Sequence
from typing import Protocol

import inject

from debussy.core.config.composition import ConfigComposition, MovementParametersType
from debussy.core.contracts.workflow import PWorkflowDag, PWorkflowService
from debussy.core.model.movement import PMovement


class PComposition(Protocol):
    """What a composition offers: building the workflow of a pipeline.

    ``config`` is the composition's configuration and ``workflow_service`` the
    orchestrator's.
    """

    config: ConfigComposition
    workflow_service: PWorkflowService

    def play(self, *args, **kwargs) -> PWorkflowDag:
        """Build the workflow of the pipeline: the same as ``build``.

        The two names do the same. ``play`` is what a composition's ``auto_play()``
        calls.
        """
        pass

    def multi_play(self, *args, **kwargs) -> Sequence[PWorkflowDag]:
        """Build one workflow for each movement: the same as ``build_multi_dag``.

        The two names do the same. No pipeline of Debussy uses it yet: their
        ``auto_play()`` calls ``play``.
        """
        pass

    def build_multi_dag(
        self, movement_builder: Callable[[MovementParametersType], PMovement]
    ) -> Sequence[PWorkflowDag]:
        """Build one workflow for each entry of ``config.movements_parameters``.

        The alternative to ``build``, which builds a single workflow with all the
        movements.
        """
        pass

    def build(
        self, movement_builder: Callable[[MovementParametersType], PMovement]
    ) -> PWorkflowDag:
        """Build the workflow of the pipeline, with all its movements.

        One workflow for the whole pipeline. See ``build_multi_dag`` for one for each
        movement.
        """
        pass


class CompositionBase(PComposition):
    """Base class of every composition.

    It builds the workflow of ``config.pipeline`` from the movements that
    ``movement_builder`` makes for the entries of ``config.movements_parameters``.
    ``config`` and ``workflow_service`` are injected.
    """

    @inject.params(config=ConfigComposition, workflow_service=PWorkflowService)
    def __init__(
        self, *, config: ConfigComposition, workflow_service: PWorkflowService
    ):
        """Keep the injected ``config`` and ``workflow_service``."""
        self.config = config
        self.workflow_service = workflow_service

    def play(self, *args, **kwargs):
        """Alias of ``build``.

        The two names do the same; ``build`` has the code. ``play`` is what
        ``auto_play()`` calls.
        """
        return self.build(*args, **kwargs)

    def multi_play(self, *args, **kwargs):
        """Alias of ``build_multi_dag``.

        The two names do the same; ``build_multi_dag`` has the code.
        """
        return self.build_multi_dag(*args, **kwargs)

    def build_multi_dag(
        self, movement_builder: Callable[[MovementParametersType], PMovement]
    ) -> list[PWorkflowDag]:
        """Build one workflow for each entry of ``config.movements_parameters``.

        Each workflow has one movement and its id is ``<pipeline id>.<movement name>``,
        so a pipeline with three movements gives three workflows (three DAGs on
        Airflow). ``movement_builder`` makes the movement of each entry. Returns the
        workflows. ``build`` is the alternative that puts every movement in one
        workflow.
        """
        dags = []
        for movement_parameter in self.config.movements_parameters:
            pipeline = self.config.pipeline
            workflow_dag = self.workflow_service.workflow_dag(
                dag_id=pipeline.id + "." + movement_parameter.name, pipeline=pipeline
            )
            movement_builder(movement_parameter).play(workflow_dag=workflow_dag)
            dags.append(workflow_dag)
        return dags

    def build(
        self, movement_builder: Callable[[MovementParametersType], PMovement]
    ) -> PWorkflowDag:
        """Build the workflow of the pipeline, with all its movements.

        There is one workflow for the whole pipeline, with the pipeline's id, and every
        movement is built in it. ``movement_builder`` makes the movement of each entry
        of ``config.movements_parameters``. Returns the workflow. ``build_multi_dag`` is
        the alternative that makes one workflow for each movement.
        """
        pipeline = self.config.pipeline
        workflow_dag = self.workflow_service.workflow_dag(
            dag_id=pipeline.id, pipeline=pipeline
        )

        for movement_parameter in self.config.movements_parameters:
            movement = movement_builder(movement_parameter)
            movement.build(workflow_dag=workflow_dag)
        return workflow_dag
