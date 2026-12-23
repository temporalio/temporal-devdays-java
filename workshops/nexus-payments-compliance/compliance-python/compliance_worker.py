"""The Compliance team, rewritten in Python.

It serves the same Nexus Service, on the same Endpoint, as the Java
Compliance Worker. The Java Payments team changes nothing.
"""

import asyncio
import logging

import nexusrpc
from temporalio import nexus
from temporalio.client import Client
from temporalio.worker import Worker

from compliance import (ComplianceRequest, ComplianceResult,
                        ComplianceWorkflow, check_compliance)


# The contract: the same names the Java interface uses.
@nexusrpc.service(name="ComplianceNexusService")
class ComplianceNexusService:
    check_compliance: nexusrpc.Operation[
        ComplianceRequest, ComplianceResult
    ] = nexusrpc.Operation(name="checkCompliance")


# The handler: each call starts a ComplianceWorkflow.
@nexusrpc.handler.service_handler(service=ComplianceNexusService)
class ComplianceNexusHandler:
    @nexus.workflow_run_operation
    async def check_compliance(
        self,
        ctx: nexus.WorkflowRunOperationContext,
        request: ComplianceRequest,
    ) -> nexus.WorkflowHandle[ComplianceResult]:
        return await ctx.start_workflow(
            ComplianceWorkflow.run,
            request,
            id=f"compliance-{request.transactionId}"
               f"-{ctx.request_id}",
        )


async def main() -> None:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(message)s")
    client = await Client.connect(
        "localhost:7233", namespace="compliance-namespace")
    worker = Worker(
        client,
        task_queue="compliance-risk",
        identity="compliance-python",
        workflows=[ComplianceWorkflow],
        activities=[check_compliance],
        nexus_service_handlers=[ComplianceNexusHandler()],
    )
    logging.info("Python Compliance Worker polling "
                 "compliance-risk in compliance-namespace")
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
