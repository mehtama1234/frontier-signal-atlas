from fastapi import APIRouter, Depends

from ..db.session import session
from ..schemas.fabric import PlanReviewContractRequest
from ..services.fabric_router import (
    build_plan_review_contract,
    guard,
    plan_cluster,
    roofline,
    speculative_simulate,
)

router = APIRouter(prefix="/fabric")
router.add_api_route("/roofline/simulate", roofline, methods=["POST"])
router.add_api_route("/rl/kl-guard", guard, methods=["POST"])
router.add_api_route("/speculative/simulate", speculative_simulate, methods=["POST"])
router.add_api_route("/plan", plan_cluster, methods=["POST"])


@router.post("/plan-review-contract")
def plan_review_contract(req: PlanReviewContractRequest, db=Depends(session)):
    return build_plan_review_contract(req, db)
