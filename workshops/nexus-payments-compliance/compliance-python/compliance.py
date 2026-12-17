"""Compliance's Workflow, Activity and rules, in Python.

The same Workflow as the Java Compliance team's: one Activity, retried in
Compliance's own Namespace. Field names are camelCase because they are the
JSON the Java Payments team already sends and expects back.
"""

import json
import logging
import os
import random
from dataclasses import dataclass
from datetime import timedelta

from temporalio import activity, workflow
from temporalio.common import RetryPolicy

log = logging.getLogger("compliance")
SANCTIONED = {"North Korea", "Iran", "Cuba", "Syria"}


@dataclass
class ComplianceRequest:
    transactionId: str
    amount: float
    fromCountry: str
    toCountry: str


@dataclass
class ComplianceResult:
    transactionId: str
    approved: bool
    riskLevel: str
    explanation: str


def check(request: ComplianceRequest) -> ComplianceResult:
    """Compliance's business rules. Plain Python: no Temporal here."""
    countries = {request.fromCountry, request.toCountry}
    if countries & SANCTIONED:
        return ComplianceResult(request.transactionId, False, "HIGH",
                                "A sanctioned country is involved. Blocked.")
    if request.amount > 50_000:
        return ComplianceResult(request.transactionId, False, "HIGH",
                                "Over the $50,000 limit. Needs enhanced due diligence.")
    return ComplianceResult(request.transactionId, True, "LOW", "No concerns.")


def maybe_fail(condition: str) -> None:
    """Lab plumbing, not Temporal code: the Control Panel's failure-rate slider."""
    path = os.path.join(os.environ.get("LAB_PANEL_DIR", "/root/workshop/.panel"),
                        "conditions.json")
    try:
        with open(path) as f:
            percent = min(100, int(json.load(f).get(condition, 0)))
    except (OSError, ValueError):
        percent = 0
    if percent > 0 and random.randrange(100) < percent:
        raise RuntimeError(f"Simulated outage: the Control Panel's {condition} "
                           f"failure rate is {percent}%")


# Same Activity name as the Java team's, so either Worker can run it.
@activity.defn(name="CheckCompliance")
async def check_compliance(request: ComplianceRequest) -> ComplianceResult:
    maybe_fail("compliance")
    result = check(request)
    log.info("Compliance checked %s in Python: %s risk, %s",
             request.transactionId, result.riskLevel,
             "approved" if result.approved else "declined")
    return result


@workflow.defn(name="ComplianceWorkflow")
class ComplianceWorkflow:
    @workflow.run
    async def run(self, request: ComplianceRequest) -> ComplianceResult:
        return await workflow.execute_activity(
            check_compliance, request,
            start_to_close_timeout=timedelta(seconds=10),
            retry_policy=RetryPolicy(initial_interval=timedelta(seconds=1),
                                     maximum_interval=timedelta(seconds=5)))
