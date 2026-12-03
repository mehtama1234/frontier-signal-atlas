from fastapi import APIRouter

from ..services.fabric_router import guard, roofline, speculative_simulate

router = APIRouter(prefix="/fabric")
router.add_api_route("/roofline/simulate", roofline, methods=["POST"])
router.add_api_route("/rl/kl-guard", guard, methods=["POST"])
router.add_api_route("/speculative/simulate", speculative_simulate, methods=["POST"])
