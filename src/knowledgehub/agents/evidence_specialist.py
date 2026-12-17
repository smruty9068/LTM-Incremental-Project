"""Evidence specialist worker."""

from typing import Any

from knowledgehub.tools.claims import get_claim_details_fn
from knowledgehub.tools.estimates import calculate_repair_estimate_fn
from knowledgehub.tools.knowledge import search_knowledge_fn


class EvidenceSpecialist:
    name = "evidence_specialist"

    def run(
        self,
        claim_id: str,
        deductible: float = 2000.0,
        role: str = "adjuster"
    ) -> dict[str, Any]:

        res = get_claim_details_fn(claim_id=claim_id)

        if not res.get("found"):
            return {
                "specialist": self.name,
                "found": False,
                "error": res.get("error")
            }

        claim = res["claim"]

        dmg = float(
            claim.get("estimated_damage_amount", 0.0)
        )

        dtype = str(
            claim.get("damage_type", "body")
        )

        est = calculate_repair_estimate_fn(
            labor_hours=max(
                1.0,
                round(dmg * 0.4 / 95.0, 2)
            ),
            labor_type=(
                "glass"
                if "windscreen" in dtype or "glass" in dtype
                else "body"
            ),
            parts_cost=round(dmg * 0.5, 2),
            deductible=deductible,
        )

        sops = search_knowledge_fn(
            query=f"{dtype} {claim_id} SOP",
            doc_type="sop",
            role=role,
            top_k=2
        )

        return {
            "specialist": self.name,
            "found": True,
            "claim": claim,
            "estimate": est,
            "sop_citations": [
                f"{r['source']} (p.{r['page']})"
                for r in sops.get("results", [])
            ]
        }